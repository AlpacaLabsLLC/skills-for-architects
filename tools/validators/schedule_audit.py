#!/usr/bin/env python3
"""Read-only audit of a contractor construction schedule against its baseline.

    python3 -I schedule_audit.py --update UPDATE [--baseline BASELINE] [--data-date YYYY-MM-DD]
                                 [--milestone ID ...] [--slip-days N] [--critical-float DAYS]
                                 [--work-week 5|6|7] [--holiday YYYY-MM-DD ...] [--hours-per-day H]
                                 [--day-first|--month-first] [--json]

Reads schedule tables exported as CSV (comma, semicolon or tab), XLSX (first sheet), Microsoft Project
XML, or Primavera XER. Checks milestone slip against the baseline, critical-path changes, open ends,
date constraints that can hide float, negative float, calendar and date anomalies, and out-of-sequence
progress, and turns each finding into a plain question for the owner-architect-contractor meeting.
It does not recalculate the schedule and writes nothing. Exit 0: no errors in what was checked;
1: errors; 2: the input could not be checked.
"""
import argparse
import datetime
import importlib.util
import re
import sys
import zipfile
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree

_spec = importlib.util.spec_from_file_location('as_ca_common', Path(__file__).with_name('ca_common.py'))
ca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ca)

ALIASES = {
    'id': ['activity id', 'task id', 'unique id', 'uid', 'task code', 'act id', 'activity'],
    'name': ['activity name', 'task name', 'description', 'activity description', 'task'],
    'start': ['start date', 'early start', 'current start', 'forecast start'],
    'finish': ['finish date', 'early finish', 'end', 'end date', 'current finish', 'forecast finish'],
    'baseline_start': ['baseline start', 'bl start', 'bl project start', 'bl1 start', 'planned start'],
    'baseline_finish': ['baseline finish', 'bl finish', 'bl project finish', 'bl1 finish', 'planned finish'],
    'actual_start': ['actual start', 'act start'],
    'actual_finish': ['actual finish', 'act finish', 'actual end'],
    'duration': ['original duration', 'od', 'planned duration', 'at completion duration'],
    'total_float': ['total float', 'total slack', 'float', 'tf', 'slack'],
    'percent': ['% complete', 'percent complete', 'physical % complete', 'activity % complete',
                'duration % complete', 'pct complete', '%'],
    'constraint_type': ['constraint type', 'primary constraint', 'constraint'],
    'constraint_date': ['constraint date', 'primary constraint date'],
    'predecessors': ['predecessor', 'preds', 'predecessor details'],
    'successors': ['successor', 'succs', 'successor details'],
    'milestone': ['is milestone'],
    'type': ['activity type', 'task type'],
    'critical': ['is critical', 'crit'],
    'summary': ['is summary', 'wbs summary'],
}
HARD = {'muststarton', 'mustfinishon', 'mandatorystart', 'mandatoryfinish', 'starton', 'finishon',
        'startnolaterthan', 'finishnolaterthan', 'startonorbefore', 'finishonorbefore', 'snlt', 'fnlt', 'mso', 'mfo',
        'csmandstart', 'csmandfin', 'csmso', 'csmeo', 'csmsob', 'csmeob'}
SOFT = {'startnoearlierthan', 'finishnoearlierthan', 'startonorafter', 'finishonorafter', 'snet', 'fnet',
        'aslateaspossible', 'alap', 'csmsoa', 'csmeoa', 'csalap'}
MSPDI_CONSTRAINT = {'0': '', '1': 'As Late As Possible', '2': 'Must Start On', '3': 'Must Finish On',
                    '4': 'Start No Earlier Than', '5': 'Start No Later Than', '6': 'Finish No Earlier Than',
                    '7': 'Finish No Later Than'}
XER_CONSTRAINT = {'CS_MSO': 'Start On', 'CS_MSOB': 'Start On or Before', 'CS_MSOA': 'Start On or After',
                  'CS_MEO': 'Finish On', 'CS_MEOB': 'Finish On or Before', 'CS_MEOA': 'Finish On or After',
                  'CS_MANDSTART': 'Mandatory Start', 'CS_MANDFIN': 'Mandatory Finish', 'CS_ALAP': 'As Late As Possible'}
MSPDI_LINK = {'0': 'FF', '1': 'FS', '2': 'SF', '3': 'SS'}
LINK = re.compile(r'^(?P<id>.+?)\s*:?\s*(?P<type>FS|SS|FF|SF)?\s*(?P<lag>[+-]\s*\d+(?:\.\d+)?\s*[a-z]*)?$', re.I)


def duration_days(text, hours_per_day):
    """Days from '5', '5d', '5 days', '40h', '2w'. None when blank or in a unit that is not understood."""
    if text is None:
        return None
    match = re.match(r'^\s*([+-]?\s*\d+(?:\.\d+)?)\s*([a-z]*)\??\s*$', str(text).replace(',', ''), re.I)
    if not match:
        return None
    value, unit = Decimal(match.group(1).replace(' ', '')), match.group(2).lower()
    if unit in ('', 'd', 'day', 'days', 'ed', 'eday', 'edays'):
        return value
    if unit in ('h', 'hr', 'hrs', 'hour', 'hours'):
        return value / hours_per_day
    if unit in ('w', 'wk', 'wks', 'week', 'weeks'):
        return value * 5
    return None


def iso_duration_hours(text):
    match = re.match(r'^(-)?PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?$', text or '')
    if not match:
        return None
    hours = Decimal(match.group(2) or 0) + Decimal(match.group(3) or 0) / 60 + Decimal(match.group(4) or 0) / 3600
    return -hours if match.group(1) else hours


# --- readers ------------------------------------------------------------------------------------

def read_xlsx(path):
    """First worksheet of an .xlsx as a table of text cells, with date-formatted cells as ISO dates."""
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
          'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
          'p': 'http://schemas.openxmlformats.org/package/2006/relationships'}
    try:
        with zipfile.ZipFile(path) as book:
            names = set(book.namelist())
            workbook = ElementTree.fromstring(book.read('xl/workbook.xml'))
            rels = ElementTree.fromstring(book.read('xl/_rels/workbook.xml.rels'))
            targets = {r.get('Id'): r.get('Target') for r in rels.findall('p:Relationship', ns)}
            sheet = workbook.find('m:sheets/m:sheet', ns)
            target = targets[sheet.get('{%s}id' % ns['r'])]
            sheet_path = target.lstrip('/') if target.startswith('/') else 'xl/' + target
            date1904 = (workbook.find('m:workbookPr', ns) is not None
                        and workbook.find('m:workbookPr', ns).get('date1904') in ('1', 'true'))
            shared = []
            if 'xl/sharedStrings.xml' in names:
                for item in ElementTree.fromstring(book.read('xl/sharedStrings.xml')).findall('m:si', ns):
                    shared.append(''.join(t.text or '' for t in item.iter('{%s}t' % ns['m'])))
            date_styles = set()
            if 'xl/styles.xml' in names:
                styles = ElementTree.fromstring(book.read('xl/styles.xml'))
                custom = {f.get('numFmtId'): f.get('formatCode', '') for f in styles.findall('m:numFmts/m:numFmt', ns)}
                for index, xf in enumerate(styles.findall('m:cellXfs/m:xf', ns)):
                    fmt = xf.get('numFmtId', '0')
                    code = re.sub(r'"[^"]*"|\[[^\]]*\]', '', custom.get(fmt, ''))
                    if fmt in {'14', '15', '16', '17', '22'} or re.search(r'[dy]', code, re.I):
                        date_styles.add(str(index))
            root = ElementTree.fromstring(book.read(sheet_path))
    except (OSError, KeyError, zipfile.BadZipFile, ElementTree.ParseError, AttributeError) as error:
        raise ca.InputError('cannot read %s as an .xlsx workbook: %s' % (path, error))
    epoch = datetime.date(1904, 1, 1) if date1904 else datetime.date(1899, 12, 30)
    table = []
    for row in root.iter('{%s}row' % ns['m']):
        cells = {}
        for cell in row.findall('m:c', ns):
            letters = re.match(r'[A-Z]+', cell.get('r', 'A')).group(0)
            column = 0
            for letter in letters:
                column = column * 26 + ord(letter) - 64
            kind, value = cell.get('t', 'n'), cell.find('m:v', ns)
            if kind == 'inlineStr':
                text = ''.join(t.text or '' for t in cell.iter('{%s}t' % ns['m']))
            elif value is None or value.text is None:
                text = ''
            elif kind == 's':
                text = shared[int(value.text)]
            elif kind == 'n' and cell.get('s') in date_styles:
                text = str(epoch + datetime.timedelta(days=int(Decimal(value.text))))
            else:
                text = value.text
            cells[column] = text
        if cells:
            table.append([cells.get(i, '') for i in range(1, max(cells) + 1)])
    if not table:
        raise ca.InputError('%s: the first sheet is empty' % path)
    return table


def from_table(header, rows, label, opts):
    cols = ca.Columns(header, ALIASES, label)
    for field in ('id', 'finish'):
        if not cols.has(field):
            raise ca.InputError('%s has no column for the activity %s' % (label, field))
    activities, percent_signs = [], False

    def date(row, field):
        try:
            return ca.parse_date(cols.get(row, field), opts.day_first)
        except ValueError as error:
            raise ca.InputError('%s line %d, %s: %s (use --day-first or --month-first)' % (label, row['__line__'], field, error))

    for row in rows:
        aid = cols.get(row, 'id')
        if not aid or ca.truthy(cols.get(row, 'summary')):
            continue
        kind = ca.norm(cols.get(row, 'type'))
        if kind in ('wbssummary', 'levelofeffort', 'summary', 'loe'):
            continue
        percent = None
        if cols.get(row, 'percent'):
            try:
                percent = ca.parse_decimal(cols.get(row, 'percent'))
            except ValueError:
                raise ca.InputError('%s line %d: percent complete is not a number' % (label, row['__line__']))
            if '%' in cols.get(row, 'percent'):
                percent_signs = True
        duration = duration_days(cols.get(row, 'duration'), opts.hours_per_day)
        milestone = ca.truthy(cols.get(row, 'milestone')) or 'milestone' in kind
        if not cols.has('milestone') and not cols.has('type') and duration is not None and duration == 0:
            milestone = True
        critical = None
        if cols.has('critical') and cols.get(row, 'critical'):
            critical = ca.truthy(cols.get(row, 'critical')) or ca.norm(cols.get(row, 'critical')) == 'critical'
        activities.append({
            'id': aid, 'name': cols.get(row, 'name'), 'start': date(row, 'start'), 'finish': date(row, 'finish'),
            'baseline_start': date(row, 'baseline_start'), 'baseline_finish': date(row, 'baseline_finish'),
            'actual_start': date(row, 'actual_start'), 'actual_finish': date(row, 'actual_finish'),
            'duration': duration, 'float': duration_days(cols.get(row, 'total_float'), opts.hours_per_day),
            'percent': percent, 'constraint': cols.get(row, 'constraint_type'),
            'constraint_date': date(row, 'constraint_date'), 'milestone': milestone, 'critical': critical,
            'preds_text': cols.get(row, 'predecessors'), 'succs_text': cols.get(row, 'successors'), 'preds': [],
        })
    stated = [a['percent'] for a in activities if a['percent'] is not None]
    if stated and not percent_signs and max(stated) <= 1 and any(p > 0 for p in stated):
        # A spreadsheet stores percentages as fractions: 0.45 for 45%, 1 for 100%.
        for a in activities:
            if a['percent'] is not None:
                a['percent'] *= 100
    schedule = {'activities': activities, 'has_logic': cols.has('predecessors') or cols.has('successors'),
                'has_float': cols.has('total_float'), 'has_critical': cols.has('critical'),
                'has_constraints': cols.has('constraint_type'),
                'has_progress': cols.has('actual_start') or cols.has('actual_finish') or cols.has('percent'),
                'data_date': None, 'label': label, 'hours_per_day': opts.hours_per_day}
    _link_text(schedule)
    return schedule


def _link_text(schedule):
    """Turn predecessor and successor cells such as '12FS+2d, A1040:SS' into links."""
    ids = {a['id'].lower(): a['id'] for a in schedule['activities']}

    def links(text):
        for token in re.split(r'[,;\n]+', text or ''):
            token = token.strip()
            if not token:
                continue
            if token.lower() in ids:
                yield ids[token.lower()], 'FS', Decimal(0)
                continue
            match = LINK.match(token)
            other = match.group('id').strip() if match else token
            lag = duration_days((match.group('lag') or '').replace(' ', ''), schedule['hours_per_day']) if match else None
            yield ids.get(other.lower(), other), (match.group('type') or 'FS').upper() if match else 'FS', lag or Decimal(0)

    by_id = {a['id']: a for a in schedule['activities']}
    for activity in schedule['activities']:
        for link in links(activity['preds_text']):
            activity['preds'].append(link)
        for other, kind, lag in links(activity['succs_text']):
            if other in by_id and (activity['id'], kind) not in [l[:2] for l in by_id[other]['preds']]:
                by_id[other]['preds'].append((activity['id'], kind, lag))
            elif other not in by_id:
                activity.setdefault('unknown_links', []).append(other)


def read_mspdi(path, opts):
    try:
        root = ElementTree.parse(path).getroot()
    except (OSError, ElementTree.ParseError) as error:
        raise ca.InputError('cannot read %s as XML: %s' % (path, error))
    if not root.tag.endswith('Project'):
        raise ca.InputError('%s is not a Microsoft Project XML file (root element %s)' % (path, root.tag))
    ns = root.tag[:root.tag.index('}') + 1] if root.tag.startswith('{') else ''

    def text(node, name):
        child = node.find(ns + name)
        return child.text.strip() if child is not None and child.text else ''

    def date(node, name):
        try:
            return ca.parse_date(text(node, name))
        except ValueError:
            return None

    minutes_per_day = Decimal(text(root, 'MinutesPerDay') or '480')
    hours_per_day = minutes_per_day / 60
    activities, uid_to_id = [], {}
    for task in root.findall(ns + 'Tasks/' + ns + 'Task'):
        if text(task, 'Summary') == '1' or text(task, 'IsNull') == '1' or not text(task, 'Finish'):
            continue
        uid = text(task, 'UID')
        aid = text(task, 'ID') or uid
        uid_to_id[uid] = aid
        slack = text(task, 'TotalSlack')
        hours = iso_duration_hours(text(task, 'Duration'))
        baseline = next((b for b in task.findall(ns + 'Baseline') if text(b, 'Number') in ('0', '')), None)
        activities.append({
            'id': aid, 'name': text(task, 'Name'), 'start': date(task, 'Start'), 'finish': date(task, 'Finish'),
            'baseline_start': date(baseline, 'Start') if baseline is not None else None,
            'baseline_finish': date(baseline, 'Finish') if baseline is not None else None,
            'actual_start': date(task, 'ActualStart'), 'actual_finish': date(task, 'ActualFinish'),
            'duration': hours / hours_per_day if hours is not None else None,
            'float': Decimal(slack) / 10 / minutes_per_day if re.fullmatch(r'-?\d+(\.\d+)?', slack) else None,
            'percent': Decimal(text(task, 'PercentComplete')) if text(task, 'PercentComplete').isdigit() else None,
            'constraint': MSPDI_CONSTRAINT.get(text(task, 'ConstraintType'), text(task, 'ConstraintType')),
            'constraint_date': date(task, 'ConstraintDate'), 'milestone': text(task, 'Milestone') == '1',
            'critical': text(task, 'Critical') == '1' if text(task, 'Critical') else None,
            # LinkLag is in tenths of a minute.
            'preds': [(text(link, 'PredecessorUID'), MSPDI_LINK.get(text(link, 'Type'), 'FS'),
                       Decimal(text(link, 'LinkLag')) / 10 / minutes_per_day
                       if re.fullmatch(r'-?\d+(\.\d+)?', text(link, 'LinkLag')) else Decimal(0))
                      for link in task.findall(ns + 'PredecessorLink')],
        })
    for activity in activities:
        activity['preds'] = [(uid_to_id.get(uid, 'UID ' + uid), kind, lag) for uid, kind, lag in activity['preds']]
    return {'activities': activities, 'has_logic': True, 'has_float': True, 'has_critical': True,
            'has_constraints': True, 'has_progress': True, 'data_date': date(root, 'StatusDate'), 'label': str(path)}


def read_xer(path, opts):
    tables, name, fields = {}, None, []
    for line in ca.read_text(path).splitlines():
        parts = line.split('\t')
        if parts[0] == '%T' and len(parts) > 1:
            name, fields = parts[1].strip(), []
            tables[name] = []
        elif parts[0] == '%F':
            fields = [p.strip() for p in parts[1:]]
        elif parts[0] == '%R' and name:
            tables[name].append(dict(zip(fields, (p.strip() for p in parts[1:]))))
    if 'TASK' not in tables:
        raise ca.InputError('%s has no TASK table; it is not a Primavera XER export' % path)
    hours = {c.get('clndr_id'): Decimal(c['day_hr_cnt']) for c in tables.get('CALENDAR', [])
             if re.fullmatch(r'\d+(\.\d+)?', c.get('day_hr_cnt', '')) and Decimal(c['day_hr_cnt']) > 0}

    def date(value):
        try:
            return ca.parse_date(value)
        except ValueError:
            return None

    def number(value):
        return Decimal(value) if re.fullmatch(r'-?\d+(\.\d+)?', value or '') else None

    activities, code = [], {}
    for task in tables['TASK']:
        if task.get('task_type') in ('TT_LOE', 'TT_WBS'):
            continue
        per_day = hours.get(task.get('clndr_id'), opts.hours_per_day)
        aid = task.get('task_code') or task.get('task_id')
        code[task.get('task_id')] = aid
        float_hours, duration_hours = number(task.get('total_float_hr_cnt')), number(task.get('target_drtn_hr_cnt'))
        status = task.get('status_code')
        activities.append({
            'id': aid, 'name': task.get('task_name', ''),
            'start': date(task.get('act_start_date')) or date(task.get('early_start_date')) or date(task.get('target_start_date')),
            'finish': date(task.get('act_end_date')) or date(task.get('early_end_date')) or date(task.get('target_end_date')),
            'baseline_start': None, 'baseline_finish': None,
            'actual_start': date(task.get('act_start_date')), 'actual_finish': date(task.get('act_end_date')),
            'duration': duration_hours / per_day if duration_hours is not None else None,
            'float': float_hours / per_day if float_hours is not None else None,
            'percent': Decimal(100) if status == 'TK_Complete' else number(task.get('phys_complete_pct')),
            'constraint': XER_CONSTRAINT.get(task.get('cstr_type', ''), task.get('cstr_type', '')),
            'constraint_date': date(task.get('cstr_date')),
            'milestone': task.get('task_type') in ('TT_Mile', 'TT_FinMile'), 'critical': None, 'preds': [],
            'calendar': task.get('clndr_id'),
        })
    by_id = {a['id']: a for a in activities}
    for link in tables.get('TASKPRED', []):
        target, source = code.get(link.get('task_id')), code.get(link.get('pred_task_id'))
        if target in by_id:
            by_id[target]['preds'].append((source or 'task ' + str(link.get('pred_task_id')),
                                           (link.get('pred_type') or 'PR_FS').replace('PR_', ''),
                                           (number(link.get('lag_hr_cnt')) or Decimal(0)) / hours.get(
                                               by_id[target].get('calendar'), opts.hours_per_day)))
    data_date = next((date(p.get('last_recalc_date')) for p in tables.get('PROJECT', []) if p.get('last_recalc_date')), None)
    return {'activities': activities, 'has_logic': 'TASKPRED' in tables, 'has_float': True, 'has_critical': False,
            'has_constraints': True, 'has_progress': True, 'data_date': data_date, 'label': str(path)}


def read_schedule(path, opts):
    suffix = Path(path).suffix.lower()
    if suffix == '.xer':
        schedule = read_xer(path, opts)
    elif suffix == '.xml':
        schedule = read_mspdi(path, opts)
    elif suffix in ('.xlsx', '.xlsm'):
        header, rows = ca.table_rows(read_xlsx(path), str(path))
        schedule = from_table(header, rows, str(path), opts)
    elif suffix in ('.csv', '.txt', '.tsv'):
        header, rows = ca.read_csv(path)
        schedule = from_table(header, rows, str(path), opts)
    else:
        raise ca.InputError('%s: unsupported schedule format %r. Export the schedule table as CSV, XLSX, '
                            'Microsoft Project XML or Primavera XER' % (path, suffix or 'no extension'))
    if not schedule['activities']:
        raise ca.InputError('%s has no activities' % path)
    seen = set()
    for activity in schedule['activities']:
        if activity['id'].lower() in seen:
            raise ca.InputError('%s: activity ID %s is used twice' % (path, activity['id']))
        seen.add(activity['id'].lower())
    return schedule


# --- checks -------------------------------------------------------------------------------------

def complete(a):
    return a['actual_finish'] is not None or (a['percent'] is not None and a['percent'] >= 100)


def started(a):
    return a['actual_start'] is not None or complete(a) or (a['percent'] is not None and a['percent'] > 0)


def label(a):
    return '%s %s' % (a['id'], a['name']) if a['name'] else a['id']


def listing(items, limit=10):
    items = list(items)
    more = len(items) - limit
    return '; '.join(items[:limit]) + ('; and %d more' % more if more > 0 else '')


def shift(day, lag, opts):
    """The date ``lag`` working days after ``day`` (before it for a lead), on the audit's working week.

    A fraction of a day is dropped, so the test errs toward not reporting a violation.
    """
    rest = {5: (5, 6), 6: (6,), 7: ()}[opts.work_week]
    left, step = int(abs(lag)), datetime.timedelta(days=1 if lag >= 0 else -1)
    while left > 0:
        day += step
        if day.weekday() not in rest and day not in opts.holiday:
            left -= 1
    return day


def out_of_sequence(a, p, kind, lag, opts):
    """Why activity ``a`` progressed ahead of predecessor ``p``, or '' when the link was respected.

    Recorded actual dates decide when both exist, so a violation is still found after the predecessor
    has finished. Without them the current state decides: started or finished against not yet.
    """
    mine, theirs, mine_word, theirs_word = {
        'FS': (a['actual_start'], p['actual_finish'], 'started', 'finished'),
        'SS': (a['actual_start'], p['actual_start'], 'started', 'started'),
        'FF': (a['actual_finish'], p['actual_finish'], 'finished', 'finished'),
        'SF': (a['actual_finish'], p['actual_start'], 'finished', 'started'),
    }.get(kind, (None, None, '', ''))
    if not mine_word:
        return ''
    if mine and theirs:
        allowed = shift(theirs, lag, opts)
        if mine < allowed:
            wait = ' plus %s day(s)' % format(lag.normalize(), 'f') if lag > 0 else ''
            return '%s %s, before the predecessor %s %s%s' % (mine_word, mine, theirs_word, theirs, wait)
        return ''
    my_state = started(a) if mine_word == 'started' else complete(a)
    their_state = started(p) if theirs_word == 'started' else complete(p)
    if my_state and not their_state:
        return '%s while the predecessor has not %s' % (mine_word, theirs_word)
    return ''


def is_critical(a, schedule, threshold):
    if a['critical'] is not None:
        return a['critical']
    if a['float'] is not None:
        return a['float'] <= threshold
    return None


def audit(update, baseline, opts):
    report = ca.Report('schedule_audit')
    acts = update['activities']
    by_id = {a['id'].lower(): a for a in acts}
    open_acts = [a for a in acts if not complete(a)]
    data_date = opts.data_date or update['data_date']
    report.figures['schedule'] = {'activities': len(acts), 'complete': len(acts) - len(open_acts),
                                  'data_date': str(data_date) if data_date else None}

    # 1. Milestone and completion slip against the baseline.
    base = {a['id'].lower(): a for a in baseline['activities']} if baseline else {}
    wanted = {m.lower() for m in opts.milestone}
    unknown = wanted - set(by_id)
    for mid in sorted(unknown):
        report.add(ca.ERROR, 'milestone-not-found', 'Milestone %s is not in the update schedule.' % mid, ref=mid)

    def baseline_finish(a):
        if base:
            match = base.get(a['id'].lower())
            return match['finish'] if match else None
        return a['baseline_finish']

    have_baseline = bool(base) or any(a['baseline_finish'] for a in acts)
    if not have_baseline:
        report.skipped('milestone slip against the baseline', 'no baseline schedule and no baseline dates were supplied')
        report.skipped('critical-path changes since the baseline', 'no baseline schedule was supplied')
    else:
        if base:
            matched = sum(1 for a in acts if a['id'].lower() in base)
            if matched * 2 < min(len(acts), len(base)):
                report.add(ca.ERROR, 'baseline-ids-do-not-match',
                           'Only %d of %d activity IDs in the update exist in the baseline. The files may be different '
                           'schedules or the IDs were renumbered.' % (matched, len(acts)),
                           question='Were activity IDs renumbered since the baseline, or is this a different schedule?')
            added = [a for a in acts if a['id'].lower() not in base]
            removed = [b for key, b in base.items() if key not in by_id]
            if added or removed:
                report.add(ca.WARNING, 'activities-added-or-removed',
                           '%d activit%s added since the baseline%s; %d removed%s.'
                           % (len(added), 'y' if len(added) == 1 else 'ies', ': ' + listing(map(label, added), 5) if added else '',
                              len(removed), ': ' + listing(map(label, removed), 5) if removed else ''),
                           activities=[a['id'] for a in added + removed],
                           question='Which added or removed activities change the scope or the sequence the baseline showed?')
            for b in removed:
                if b['milestone'] or b['id'].lower() in wanted:
                    report.add(ca.ERROR, 'milestone-removed',
                               'Baseline milestone %s (%s) is missing from the update.' % (label(b), b['finish']), ref=b['id'],
                               question='Why was the milestone "%s" removed from the schedule?' % (b['name'] or b['id']))
        finishes = [(a['finish'], baseline_finish(a)) for a in acts if a['finish']]
        project_now = max(f for f, _ in finishes) if finishes else None
        project_then = max((b['finish'] for b in base.values() if b['finish']), default=None) if base else \
            max((bf for _, bf in finishes if bf), default=None)
        slips = []
        if project_now and project_then:
            slips.append(('Project completion', '', project_then, project_now))
        for a in acts:
            then = baseline_finish(a)
            if (a['milestone'] or a['id'].lower() in wanted) and a['finish'] and then:
                slips.append((a['name'] or a['id'], a['id'], then, a['finish']))
        worst = {}
        for name, ref, then, now in slips:
            days = (now - then).days
            worst[ref or 'project'] = days
            if days >= opts.slip_days:
                report.add(ca.ERROR, 'milestone-slip',
                           '%s is now %s, %d calendar day(s) later than the baseline date %s.' % (name, now, days, then), ref=ref,
                           days=days,
                           question='%s has moved %d day(s) later, from %s to %s. What caused it, and is the contractor asking '
                                    'for more time or proposing how to recover it?' % (name, days, then, now))
            elif days < 0:
                report.add(ca.INFO, 'milestone-earlier', '%s is now %s, %d calendar day(s) earlier than the baseline date %s.'
                           % (name, now, -days, then), ref=ref, days=days)
        report.figures['slip_days'] = worst
        report.ran('milestone and completion slip against the baseline')

        # 2. Critical-path changes.
        threshold = opts.critical_float
        if base and all(is_critical(a, s, threshold) is None for s in (update, baseline) for a in s['activities']):
            report.skipped('critical-path changes since the baseline', 'neither file has total float or a critical flag')
        elif base:
            joined, left = [], []
            for a in open_acts:
                b = base.get(a['id'].lower())
                now, then = is_critical(a, update, threshold), is_critical(b, baseline, threshold) if b else None
                if now and then is False:
                    joined.append(a)
                elif now is False and then:
                    left.append(a)
            if joined or left:
                report.add(ca.WARNING, 'critical-path-changed',
                           '%d activit%s became critical since the baseline%s; %d that were critical no longer are%s.'
                           % (len(joined), 'y' if len(joined) == 1 else 'ies', ': ' + listing(map(label, joined)) if joined else '',
                              len(left), ': ' + listing(map(label, left)) if left else ''),
                           activities=[a['id'] for a in joined + left],
                           question='The work that controls the completion date has changed%s. What changed in the sequence, and '
                                    'does the owner or the design team now have a decision or delivery on that path?'
                                    % (' (now including ' + listing((a['name'] or a['id'] for a in joined), 3) + ')' if joined else ''))
            report.figures['critical_activities'] = {
                'baseline': sum(1 for b in baseline['activities'] if is_critical(b, baseline, threshold)),
                'update': sum(1 for a in open_acts if is_critical(a, update, threshold))}
            report.ran('critical-path changes since the baseline')
        else:
            report.skipped('critical-path changes since the baseline',
                           'baseline dates came from columns of the update file, which carry no baseline float')

    # 3. Open ends and broken logic.
    if not update['has_logic']:
        report.skipped('open ends (missing predecessor or successor)', 'the schedule export has no predecessor or successor data')
        report.skipped('out-of-sequence progress', 'the schedule export has no predecessor or successor data')
    else:
        has_successor = set()
        for a in acts:
            for other, _, _ in a['preds']:
                if other.lower() in by_id:
                    has_successor.add(other.lower())
                else:
                    report.add(ca.ERROR, 'unknown-predecessor', 'Activity %s names predecessor %s, which is not in the schedule.'
                               % (label(a), other), ref=a['id'])
            for other in a.get('unknown_links', []):
                report.add(ca.ERROR, 'unknown-successor', 'Activity %s names successor %s, which is not in the schedule.'
                           % (label(a), other), ref=a['id'])
        no_pred = [a for a in acts if not a['preds']]
        no_succ = [a for a in acts if a['id'].lower() not in has_successor]
        # One activity may open the schedule and one may close it.
        first = min(no_pred, key=lambda a: (a['start'] or a['finish'] or datetime.date.max), default=None)
        last = max(no_succ, key=lambda a: (a['finish'] or datetime.date.min), default=None)
        no_pred = [a for a in no_pred if a is not first and not complete(a)]
        no_succ = [a for a in no_succ if a is not last and not complete(a)]
        if no_pred:
            report.add(ca.WARNING, 'open-start', '%d unfinished activit%s no predecessor: %s.'
                       % (len(no_pred), 'y has' if len(no_pred) == 1 else 'ies have', listing(map(label, no_pred))),
                       activities=[a['id'] for a in no_pred],
                       question='Nothing in the schedule says what must happen before %s. What does this work wait for?'
                                % listing((a['name'] or a['id'] for a in no_pred), 3))
        if no_succ:
            report.add(ca.WARNING, 'open-finish', '%d unfinished activit%s no successor: %s.'
                       % (len(no_succ), 'y has' if len(no_succ) == 1 else 'ies have', listing(map(label, no_succ))),
                       activities=[a['id'] for a in no_succ],
                       question='Nothing depends on %s in the schedule, so a delay there would not show in the completion date. '
                                'What follows this work?' % listing((a['name'] or a['id'] for a in no_succ), 3))
        report.ran('open ends (missing predecessor or successor)')

        # 7. Out-of-sequence progress.
        if not update['has_progress']:
            report.skipped('out-of-sequence progress', 'the schedule export has no actual dates or percent complete')
        else:
            pairs = []
            for a in acts:
                for other, kind, lag in a['preds']:
                    p = by_id.get(other.lower())
                    if p is not None:
                        why = out_of_sequence(a, p, kind, lag, opts)
                        if why:
                            pairs.append((a, p, kind, why))
            if pairs:
                first, before = pairs[0][0], pairs[0][1]
                report.add(ca.ERROR, 'out-of-sequence-progress',
                           '%d activit%s progress before the work it depends on: %s.'
                           % (len(pairs), 'y shows' if len(pairs) == 1 else 'ies show',
                              listing('%s before %s (%s: %s)' % (label(a), label(p), kind, why) for a, p, kind, why in pairs)),
                           activities=sorted({a['id'] for a, _, _, _ in pairs}),
                           question='%s %s. Is the planned sequence still right, and should the schedule logic be corrected so '
                                    'the remaining dates can be trusted?'
                                    % (first['name'] or first['id'],
                                       'is ahead of %s, which it was planned to follow' % (before['name'] or before['id'])
                                       if 'has not' in pairs[0][3] else
                                       'went ahead before %s allowed it, by the dates recorded' % (before['name'] or before['id'])))
            report.ran('out-of-sequence progress')

    # 4. Date constraints that can hide float.
    if not update['has_constraints']:
        report.skipped('date constraints that can hide float', 'the schedule export has no constraint data')
    else:
        soft = 0
        for a in open_acts:
            key = ca.norm(a['constraint'])
            if key in HARD:
                on = ' on %s' % a['constraint_date'] if a['constraint_date'] else ''
                report.add(ca.WARNING, 'hard-constraint',
                           '%s is pinned by a "%s" constraint%s. A pinned date does not move when earlier work slips, so the '
                           'float shown can be wrong.' % (label(a), a['constraint'], on), ref=a['id'],
                           question='The date for %s is fixed by hand%s instead of following the work before it. What is the '
                                    'contractual or physical reason for that date?' % (a['name'] or a['id'], on))
            elif key in SOFT:
                soft += 1
            elif key and key not in ('assoonaspossible', 'asap', 'none', 'csasap', '0'):
                report.add(ca.WARNING, 'unknown-constraint', '%s has constraint %r, which this audit does not classify.'
                           % (label(a), a['constraint']), ref=a['id'])
        if open_acts and soft * 20 > len(open_acts):
            report.add(ca.WARNING, 'many-date-constraints',
                       '%d of %d unfinished activities carry a "no earlier than" or "as late as possible" constraint.' % (soft, len(open_acts)),
                       question='Many dates are held by constraints rather than by the sequence of work. Which of them reflect a '
                                'real restriction such as access, permits or deliveries?')
        report.ran('date constraints that can hide float')

    # 5. Negative float.
    if not update['has_float']:
        report.skipped('negative float', 'the schedule export has no total float')
    else:
        negative = sorted((a for a in open_acts if a['float'] is not None and a['float'] < 0), key=lambda a: a['float'])
        if negative:
            worst = negative[0]['float'].quantize(Decimal('0.1')).normalize()
            report.add(ca.ERROR, 'negative-float',
                       '%d unfinished activit%s negative float, the worst %s day(s): %s.'
                       % (len(negative), 'y has' if len(negative) == 1 else 'ies have', format(worst, 'f'),
                          listing('%s (%s d)' % (label(a), format(a['float'].quantize(Decimal('0.1')).normalize(), 'f')) for a in negative)),
                       activities=[a['id'] for a in negative], worst_days=format(worst, 'f'),
                       question='The schedule shows the contractor about %s working day(s) behind a required date (starting with %s). '
                                'What is the recovery plan, and which required date is at risk?'
                                % (format(-worst, 'f'), negative[0]['name'] or negative[0]['id']))
        report.ran('negative float')

    # 6. Calendar and date anomalies.
    rest = {5: (5, 6), 6: (6,), 7: ()}[opts.work_week]
    off = []
    for a in open_acts:
        days = [(what, d) for what, d in (('start', a['start']), ('finish', a['finish']))
                if d and (d.weekday() in rest or d in opts.holiday)]
        if days:
            off.append('%s (%s)' % (label(a), ', '.join('%s %s %s' % (what, d.strftime('%a'), d) for what, d in days)))
    if off:
        report.add(ca.WARNING, 'non-working-day', '%d unfinished activit%s on a weekend or holiday: %s.'
                   % (len(off), 'y starts or finishes' if len(off) == 1 else 'ies start or finish', listing(off)),
                   question='Some work is scheduled on weekends or holidays. Is overtime or weekend work planned and permitted, '
                            'or is the calendar in the schedule wrong?')
    for a in acts:
        if a['start'] and a['finish'] and a['finish'] < a['start']:
            report.add(ca.ERROR, 'finish-before-start', '%s finishes %s, before it starts %s.' % (label(a), a['finish'], a['start']), ref=a['id'])
        if a['actual_start'] and a['actual_finish'] and a['actual_finish'] < a['actual_start']:
            report.add(ca.ERROR, 'finish-before-start', '%s has an actual finish %s before its actual start %s.'
                       % (label(a), a['actual_finish'], a['actual_start']), ref=a['id'])
    report.ran('weekend, holiday and impossible dates')
    if data_date is None:
        report.skipped('dates against the data date', 'no data date was supplied or found in the file')
    else:
        future = [a for a in acts if (a['actual_start'] and a['actual_start'] > data_date) or (a['actual_finish'] and a['actual_finish'] > data_date)]
        if future:
            report.add(ca.ERROR, 'actual-date-after-data-date', '%d activit%s an actual date after the data date %s: %s.'
                       % (len(future), 'y has' if len(future) == 1 else 'ies have', data_date, listing(map(label, future))),
                       activities=[a['id'] for a in future],
                       question='The update reports work as done on dates after the update itself. Which dates are correct?')
        stale = [a for a in open_acts if a['finish'] and a['finish'] < data_date]
        late = [a for a in open_acts if a not in stale and not started(a) and a['start'] and a['start'] < data_date]
        if stale or late:
            report.add(ca.WARNING, 'dates-behind-data-date',
                       '%d unfinished activit%s a finish date before the data date %s%s; %d not started show a start date before it%s.'
                       % (len(stale), 'y has' if len(stale) == 1 else 'ies have', data_date, ': ' + listing(map(label, stale), 5) if stale else '',
                          len(late), ': ' + listing(map(label, late), 5) if late else ''),
                       activities=[a['id'] for a in stale + late],
                       question='Some unfinished work still shows dates that have already passed. Was the schedule recalculated '
                                'for this update, and what are the real remaining dates?')
        report.ran('dates against the data date')
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--update', required=True, help='current schedule: .csv, .xlsx, Microsoft Project .xml or Primavera .xer')
    parser.add_argument('--baseline', help='baseline schedule in any of the same formats')
    parser.add_argument('--data-date', help='date the update reports progress to, YYYY-MM-DD')
    parser.add_argument('--milestone', action='append', default=[], help='activity ID to treat as a milestone; repeatable')
    parser.add_argument('--slip-days', type=int, default=1, help='calendar days of slip that count as a finding (default 1)')
    parser.add_argument('--critical-float', default='0', help='total float in days at or below which work is critical (default 0)')
    parser.add_argument('--work-week', type=int, choices=(5, 6, 7), default=5, help='working days per week (default 5, Monday to Friday)')
    parser.add_argument('--holiday', action='append', default=[], help='non-working date, YYYY-MM-DD; repeatable')
    parser.add_argument('--hours-per-day', default='8', help='hours in a working day for float and durations in hours (default 8)')
    order = parser.add_mutually_exclusive_group()
    order.add_argument('--day-first', dest='day_first', action='store_const', const=True, default=None)
    order.add_argument('--month-first', dest='day_first', action='store_const', const=False)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    try:
        args.critical_float = Decimal(args.critical_float)
        args.hours_per_day = Decimal(args.hours_per_day)
        args.data_date = ca.parse_date(args.data_date)
        args.holiday = {ca.parse_date(h) for h in args.holiday}
    except (ValueError, ArithmeticError) as error:
        raise ca.InputError(str(error))
    if args.hours_per_day <= 0 or args.slip_days < 1:
        raise ca.InputError('--hours-per-day and --slip-days must be positive')
    update = read_schedule(args.update, args)
    baseline = read_schedule(args.baseline, args) if args.baseline else None
    return audit(update, baseline, args).emit(args.json)


if __name__ == '__main__':
    sys.exit(ca.run(main))
