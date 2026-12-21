#!/usr/bin/env python3
"""Read-only checker for a contractor RFI log and a submittal log.

    python3 -I rfi_submittal_log.py [--rfi RFI-LOG.csv] [--submittals SUBMITTAL-LOG.csv] --today YYYY-MM-DD
                                    [--rfi-days N] [--submittal-days N] [--working-days]
                                    [--holiday YYYY-MM-DD ...] [--day-first|--month-first] [--json]

Checks turnaround deadlines, missing specification and drawing cross-references, status that has
drifted from the recorded dates, and entries that may hide a change in scope, cost or time
(docs/records/construction.md). The review periods are inputs taken from the contract or the agreed
submittal schedule; the defaults are only a starting point. It writes nothing. Exit 0: no errors in
what was checked; 1: errors; 2: the input could not be checked.
"""
import argparse
import importlib.util
import re
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location('as_ca_common', Path(__file__).with_name('ca_common.py'))
ca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ca)

RFI_ALIASES = {
    'id': ['rfi', 'rfi no', 'rfi number', 'no', 'number', '#'],
    'subject': ['title', 'description', 'question'],
    'spec_section': ['spec', 'specification', 'specification section', 'section'],
    'drawing_ref': ['drawing', 'drawings', 'drawing reference', 'sheet', 'detail', 'drawing no'],
    'from': ['originator', 'submitted by', 'contractor', 'raised by'],
    'received': ['date received', 'received date', 'date submitted', 'submitted', 'date raised'],
    'due': ['required', 'date required', 'response due', 'due date', 'response required by'],
    'responded': ['date responded', 'response date', 'answered', 'date answered', 'returned'],
    'status': ['state'],
    'ball_in_court': ['ball in court', 'with', 'action by', 'assigned to'],
    'cost_impact': ['cost', 'cost impact'],
    'time_impact': ['time', 'time impact', 'schedule impact'],
    'change_ref': ['change', 'change id', 'pco', 'change order', 'change ref'],
}
SUBMITTAL_ALIASES = {
    'id': ['submittal', 'submittal no', 'submittal number', 'no', 'number', '#'],
    'revision': ['rev', 'resubmission', 'cycle'],
    'title': ['description', 'subject', 'item'],
    'spec_section': ['spec', 'specification', 'specification section', 'section'],
    'type': ['submittal type', 'kind'],
    'from': ['subcontractor', 'submitted by', 'contractor', 'supplier'],
    'received': ['date received', 'received date', 'date submitted', 'submitted'],
    'due': ['required', 'required return', 'date required', 'return due', 'due date'],
    'returned': ['date returned', 'return date', 'responded', 'reviewed'],
    'action': ['review action', 'result', 'stamp', 'disposition'],
    'status': ['state'],
    'ball_in_court': ['ball in court', 'with', 'action by', 'assigned to'],
    'deviation': ['deviations', 'substitution', 'deviation from contract documents'],
    'change_ref': ['change', 'change id', 'pco', 'change order', 'change ref'],
}
RFI_STATUS = {'open': 'open', 'pending': 'open', 'inreview': 'open', 'underreview': 'open',
              'answered': 'answered', 'responded': 'answered', 'closed': 'closed', 'void': 'void',
              'withdrawn': 'void', 'cancelled': 'void', 'canceled': 'void'}
SUBMITTAL_STATUS = {'open': 'open', 'pending': 'open', 'inreview': 'open', 'underreview': 'open',
                    'returned': 'returned', 'closed': 'closed', 'void': 'void', 'withdrawn': 'void',
                    'cancelled': 'void', 'canceled': 'void'}
ACTION = {'noexceptiontaken': 'accepted', 'noexceptionstaken': 'accepted', 'approved': 'accepted', 'reviewed': 'accepted',
          'approvedasnoted': 'accepted-noted', 'exceptionsnoted': 'accepted-noted', 'exceptionsasnoted': 'accepted-noted',
          'makecorrectionsnoted': 'accepted-noted', 'reviewedasnoted': 'accepted-noted', 'furnishascorrected': 'accepted-noted',
          'reviseandresubmit': 'resubmit', 'resubmit': 'resubmit', 'amendandresubmit': 'resubmit',
          'rejected': 'rejected', 'notapproved': 'rejected',
          'forrecord': 'record', 'forrecordonly': 'record', 'informationonly': 'record', 'receiptacknowledged': 'record',
          'notreviewed': 'record'}
CHANGE_WORDS = re.compile(
    r'\b(additional cost|extra cost|added cost|extra work|additional work|added scope|not in (the )?contract|'
    r'not (shown|included|in scope)|change order|variation|time extension|extension of time|delay|'
    r'out of scope|price increase|cost impact|schedule impact|claim)\b', re.I)
SUBSTITUTION_WORDS = re.compile(r'\b(substitut\w+|or equal|alternate (product|manufacturer|material)|in lieu of|equivalent product)\b', re.I)
IMPACT_NO = ('', 'no', 'n', 'none', 'nil', '0', 'na', 'false')


class Log:
    def __init__(self, path, aliases, noun, report, opts):
        header, rows = ca.read_csv(path)
        self.cols = ca.Columns(header, aliases, str(path))
        self.rows, self.noun, self.report, self.opts, self.path = rows, noun, report, opts, path
        if not self.cols.has('id'):
            raise ca.InputError('%s has no column identifying each %s' % (path, noun))

    def get(self, row, field):
        return self.cols.get(row, field)

    def date(self, row, field, ref):
        try:
            return ca.parse_date(self.get(row, field), self.opts.day_first)
        except ValueError as error:
            self.report.add(ca.ERROR, 'unreadable-date', '%s: %s.' % (field, error), ref=ref)
            return None

    def need(self, fields, check):
        missing = [f for f in fields if not self.cols.has(f)]
        if missing:
            self.report.skipped('%s log: %s' % (self.noun, check), 'the log has no column for ' + ', '.join(missing))
            return False
        self.report.ran('%s log: %s' % (self.noun, check))
        return True

    def deadline(self, row, received, days, ref):
        """The recorded due date, or received + the review period when none is recorded."""
        due = self.date(row, 'due', ref)
        if due is None and received is not None:
            due = ca.add_days(received, days, self.opts.working_days, self.opts.holiday)
        return due


def check_rfis(path, report, opts):
    log = Log(path, RFI_ALIASES, 'RFI', report, opts)
    timing = log.need(['received', 'status'], 'turnaround deadlines')
    refs = log.need(['spec_section', 'drawing_ref'], 'specification and drawing cross-references')
    drift = log.need(['status', 'responded'], 'status against recorded dates')
    report.ran('RFI log: possible scope, cost or time change')
    seen, overdue, counts = set(), [], {'open': 0, 'answered': 0, 'closed': 0, 'void': 0}
    for row in log.rows:
        ref = log.get(row, 'id')
        if not ref:
            report.add(ca.ERROR, 'missing-id', 'Line %d of the RFI log has no number.' % row['__line__'], ref='line %d' % row['__line__'])
            continue
        if ref.lower() in seen:
            report.add(ca.ERROR, 'duplicate-id', 'RFI number is used on more than one row.', ref=ref)
        seen.add(ref.lower())
        status = RFI_STATUS.get(ca.norm(log.get(row, 'status')))
        if log.cols.has('status') and status is None:
            report.add(ca.ERROR, 'unknown-status', 'Status %r is not one of open, answered, closed, void.' % log.get(row, 'status'), ref=ref)
        if status:
            counts[status] += 1
        if status == 'void':
            continue
        received, responded = log.date(row, 'received', ref), log.date(row, 'responded', ref)
        if timing:
            if received is None:
                report.add(ca.ERROR, 'received-date-missing', 'The RFI has no date received, so its deadline is unknown.', ref=ref)
            due = log.deadline(row, received, opts.rfi_days, ref)
            if received and received > opts.today:
                report.add(ca.ERROR, 'date-in-future', 'Date received %s is after the review date %s.' % (received, opts.today), ref=ref)
            if due and responded is None and status in ('open', None) and opts.today > due:
                days = (opts.today - due).days
                overdue.append((days, ref))
                report.add(ca.ERROR, 'rfi-overdue', 'No response is recorded and the response was due %s, %d day(s) ago%s.'
                           % (due, days, '; it is with ' + log.get(row, 'ball_in_court') if log.get(row, 'ball_in_court') else ''),
                           ref=ref, days_overdue=days)
            elif due and responded and responded > due:
                report.add(ca.WARNING, 'rfi-answered-late', 'Answered %s, %d day(s) after the due date %s.'
                           % (responded, (responded - due).days, due), ref=ref)
            if received and responded and responded < received:
                report.add(ca.ERROR, 'response-before-receipt', 'Response date %s is before the date received %s.' % (responded, received), ref=ref)
        if drift:
            if status in ('answered', 'closed') and responded is None and not log.get(row, 'responded'):
                report.add(ca.ERROR, 'status-drift', 'Status is %s but no response date is recorded.' % status, ref=ref)
            elif status == 'open' and responded is not None:
                report.add(ca.ERROR, 'status-drift', 'A response is recorded on %s but the status is still open.' % responded, ref=ref)
            if status == 'open' and log.cols.has('ball_in_court') and not log.get(row, 'ball_in_court'):
                report.add(ca.WARNING, 'ball-in-court-missing', 'The RFI is open and the log does not say who holds it.', ref=ref)
        if refs and not log.get(row, 'spec_section') and not log.get(row, 'drawing_ref'):
            report.add(ca.WARNING, 'cross-reference-missing',
                       'The RFI cites no specification section and no drawing, so the answer cannot be tied to the Contract Documents.', ref=ref)
        _possible_change(log, row, ref, 'RFI', log.get(row, 'subject'))
    report.figures['rfis'] = dict(counts, overdue=len(overdue), longest_overdue_days=max((d for d, _ in overdue), default=0))


def _possible_change(log, row, ref, noun, text):
    if log.get(row, 'change_ref'):
        return
    impacts = [f.replace('_', ' ') for f in ('cost_impact', 'time_impact')
               if log.cols.has(f) and ca.norm(log.get(row, f)) not in IMPACT_NO]
    words = CHANGE_WORDS.search(text or '')
    if impacts or words:
        why = ('the log records a ' + ' and '.join(impacts)) if impacts else 'its text mentions "%s"' % words.group(0)
        log.report.add(ca.ERROR, 'possible-change', 'This %s may hide a change in scope, cost or time: %s, and no change reference '
                       'is recorded. An answer does not change the contract; route it to the change-order register.' % (noun, why),
                       ref=ref, hard_flag=True)


def revision_rank(text):
    """Order of a revision label: blank and 0 are the first cycle, then 1, 2 or A, B. None when unreadable."""
    text = (text or '').strip()
    if not text:
        return ('n', 0)
    match = re.fullmatch(r'(?:rev(?:ision)?\.?\s*|r)?(\d+)', text, re.I)
    if match:
        return ('n', int(match.group(1)))
    if re.fullmatch(r'(?:rev(?:ision)?\.?\s*)?[A-Za-z]', text, re.I):
        return ('a', ord(text[-1].upper()))
    return None


def latest_cycle(group):
    """Return (latest row, '', decided by label) for one submittal's rows, or (None, reason, False)
    when the log cannot say.

    The revision label decides. When labels are missing, repeated, unreadable or of mixed kinds, the
    date received decides; rows that share the latest date received are ordered by the date returned,
    and only those rows, so an older cycle that was returned late never counts as the latest. When no
    row records a date received, the date returned decides. The position of a row in the file never
    decides, so a newest-first export gives the same answer as an oldest-first one.
    """
    if len(group) == 1:
        return group[0], '', False
    ranks = [revision_rank(e['revision']) for e in group]
    if None not in ranks and len({r[0] for r in ranks}) == 1 and len(set(ranks)) == len(ranks):
        return group[ranks.index(max(ranks))], '', True
    reason = ('a revision label is not a number or a letter' if None in ranks else
              'revisions mix numbers and letters' if len({r[0] for r in ranks}) > 1 else 'a revision is logged twice')
    received = [e['received'] for e in group]
    if None not in received:
        cohort = [e for e in group if e['received'] == max(received)]
    elif any(received):
        cohort = []          # some cycles have no date received: they cannot be placed among the others
    else:
        cohort = list(group)
    if len(cohort) == 1:
        return cohort[0], '', False
    returned = [e['returned'] for e in cohort]
    if cohort and None not in returned and returned.count(max(returned)) == 1:
        return cohort[returned.index(max(returned))], '', False
    return None, reason + ', and the dates received and returned do not single out one row', False


def check_submittals(path, report, opts):
    log = Log(path, SUBMITTAL_ALIASES, 'submittal', report, opts)
    timing = log.need(['received'], 'turnaround deadlines')
    refs = log.need(['spec_section'], 'specification cross-references')
    drift = log.need(['returned', 'action'], 'status and review action against recorded dates')
    report.ran('submittal log: possible substitution or change')
    seen, overdue = set(), []
    counts = {'in_review': 0, 'returned': 0, 'resubmittal_outstanding': 0}
    entries = []
    for row in log.rows:
        number = log.get(row, 'id')
        if not number:
            report.add(ca.ERROR, 'missing-id', 'Line %d of the submittal log has no number.' % row['__line__'], ref='line %d' % row['__line__'])
            continue
        revision = log.get(row, 'revision') or '0'
        ref = number if revision == '0' else '%s rev %s' % (number, revision)
        if (number.lower(), revision.lower()) in seen:
            report.add(ca.ERROR, 'duplicate-id', 'Submittal number and revision are used on more than one row.', ref=ref)
        seen.add((number.lower(), revision.lower()))
        status = SUBMITTAL_STATUS.get(ca.norm(log.get(row, 'status')))
        if log.cols.has('status') and log.get(row, 'status') and status is None:
            report.add(ca.ERROR, 'unknown-status', 'Status %r is not one of open, returned, closed, void.' % log.get(row, 'status'), ref=ref)
        if status == 'void':
            continue
        raw_action = log.get(row, 'action')
        action = ACTION.get(ca.norm(raw_action))
        if raw_action and action is None:
            report.add(ca.ERROR, 'unknown-action', 'Review action %r is not a recognized action.' % raw_action, ref=ref)
        received, returned = log.date(row, 'received', ref), log.date(row, 'returned', ref)
        entries.append({'number': number, 'revision': log.get(row, 'revision'), 'ref': ref, 'action': action,
                        'received': received, 'returned': returned, 'line': row['__line__']})
        if timing:
            if received is None:
                report.add(ca.ERROR, 'received-date-missing', 'The submittal has no date received, so its deadline is unknown.', ref=ref)
            due = log.deadline(row, received, opts.submittal_days, ref)
            if received and received > opts.today:
                report.add(ca.ERROR, 'date-in-future', 'Date received %s is after the review date %s.' % (received, opts.today), ref=ref)
            if due and returned is None and not raw_action and opts.today > due:
                days = (opts.today - due).days
                overdue.append((days, ref))
                report.add(ca.ERROR, 'submittal-overdue', 'Not returned and the review was due %s, %d day(s) ago%s.'
                           % (due, days, '; it is with ' + log.get(row, 'ball_in_court') if log.get(row, 'ball_in_court') else ''),
                           ref=ref, days_overdue=days)
            elif due and returned and returned > due:
                report.add(ca.WARNING, 'submittal-returned-late', 'Returned %s, %d day(s) after the due date %s.'
                           % (returned, (returned - due).days, due), ref=ref)
            if received and returned and returned < received:
                report.add(ca.ERROR, 'response-before-receipt', 'Return date %s is before the date received %s.' % (returned, received), ref=ref)
        if drift:
            if returned is not None and not raw_action:
                report.add(ca.ERROR, 'status-drift', 'Returned on %s but no review action is recorded.' % returned, ref=ref)
            if raw_action and returned is None and not log.get(row, 'returned'):
                report.add(ca.ERROR, 'status-drift', 'Review action %r is recorded but there is no return date.' % raw_action, ref=ref)
            if status == 'open' and returned is not None and raw_action:
                report.add(ca.ERROR, 'status-drift', 'Returned on %s but the status is still open.' % returned, ref=ref)
            if status in ('returned', 'closed') and returned is None and not raw_action:
                report.add(ca.ERROR, 'status-drift', 'Status is %s but no return date and no review action are recorded.' % status, ref=ref)
            counts['returned' if returned is not None else 'in_review'] += 1
        if refs and not log.get(row, 'spec_section'):
            report.add(ca.WARNING, 'cross-reference-missing',
                       'The submittal names no specification section, so it cannot be checked against what the Contract Documents require.', ref=ref)
        text = ' '.join((log.get(row, 'title'), log.get(row, 'type')))
        deviation = log.cols.has('deviation') and ca.norm(log.get(row, 'deviation')) not in IMPACT_NO
        if not log.get(row, 'change_ref') and (deviation or SUBSTITUTION_WORDS.search(text)):
            report.add(ca.ERROR, 'possible-change',
                       'This submittal %s and no change reference is recorded. Reviewing a submittal does not approve a '
                       'substitution or a deviation from the Contract Documents; route it to the change-order register.'
                       % ('declares a deviation' if deviation else 'reads as a substitution request'), ref=ref, hard_flag=True)
        else:
            _possible_change(log, row, ref, 'submittal', text)
    if drift:
        cycles = {}
        for entry in entries:
            cycles.setdefault(entry['number'].lower(), []).append(entry)
        for group in cycles.values():
            last, problem, by_label = latest_cycle(group)
            if problem:
                names = ', '.join(sorted(e['ref'] for e in group))
                unresolved = sorted(e['ref'] for e in group if e['action'] in ('resubmit', 'rejected'))
                report.add(ca.WARNING, 'revision-order-ambiguous',
                           'The log does not show which cycle of this submittal is the latest (%s): %s.%s Row order in the '
                           'file is not used as evidence.'
                           % (names, problem, ' If %s is the latest, a resubmittal is outstanding.' % ' or '.join(unresolved)
                              if unresolved else ''), ref=group[0]['number'])
                continue
            later = sorted((e for e in group if e is not last and e['received'] and last['received']
                            and e['received'] > last['received']), key=lambda e: (e['received'], e['ref']), reverse=True)
            if by_label and later:
                report.add(ca.WARNING, 'revision-order-conflicts-with-dates',
                           'By its revision label %s is the latest cycle, but %s was received later (%s against %s). '
                           'The revision label was used; check the log.'
                           % (last['ref'], later[0]['ref'], later[0]['received'], last['received']), ref=last['ref'])
            if last['action'] in ('resubmit', 'rejected'):
                counts['resubmittal_outstanding'] += 1
                report.add(ca.WARNING, 'resubmittal-outstanding',
                           'The latest review action is "%s"%s and no later revision is logged. The item is still unresolved.'
                           % ('revise and resubmit' if last['action'] == 'resubmit' else 'rejected',
                              ' (%s)' % last['returned'] if last['returned'] else ''), ref=last['ref'])
        report.ran('submittal log: latest revision by revision number and dates')
    report.figures['submittals'] = dict(counts, overdue=len(overdue), longest_overdue_days=max((d for d, _ in overdue), default=0))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--rfi', help='RFI log CSV')
    parser.add_argument('--submittals', help='submittal log CSV')
    parser.add_argument('--today', required=True, help='date of the review, YYYY-MM-DD')
    parser.add_argument('--rfi-days', type=int, default=10, help='review period for an RFI with no due date (default 10)')
    parser.add_argument('--submittal-days', type=int, default=14, help='review period for a submittal with no due date (default 14)')
    parser.add_argument('--working-days', action='store_true', help='count the review period in working days, Monday to Friday')
    parser.add_argument('--holiday', action='append', default=[], help='non-working date, YYYY-MM-DD; repeatable')
    order = parser.add_mutually_exclusive_group()
    order.add_argument('--day-first', dest='day_first', action='store_const', const=True, default=None)
    order.add_argument('--month-first', dest='day_first', action='store_const', const=False)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    if not args.rfi and not args.submittals:
        parser.error('give --rfi, --submittals or both')
    try:
        args.today = ca.parse_date(args.today)
        args.holiday = {ca.parse_date(h) for h in args.holiday}
    except ValueError as error:
        raise ca.InputError(str(error))
    if args.today is None or args.rfi_days < 0 or args.submittal_days < 0:
        raise ca.InputError('--today is required and the review periods cannot be negative')
    report = ca.Report('rfi_submittal_log')
    report.figures['review'] = {'checked_on': str(args.today), 'rfi_days': args.rfi_days, 'submittal_days': args.submittal_days,
                                'day_basis': 'working' if args.working_days else 'calendar'}
    if args.rfi:
        check_rfis(args.rfi, report, args)
    else:
        report.skipped('RFI log', 'no RFI log was supplied')
    if args.submittals:
        check_submittals(args.submittals, report, args)
    else:
        report.skipped('submittal log', 'no submittal log was supplied')
    return report.emit(args.json)


if __name__ == '__main__':
    sys.exit(ca.run(main))
