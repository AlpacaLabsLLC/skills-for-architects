#!/usr/bin/env python3
"""Shared parsing and reporting for the Construction Administration checkers.

Standard library only. Loaded by path from the sibling checkers, so they keep working under
``python3 -I``. Money and quantities are ``decimal.Decimal`` from the text of the source cell;
binary floating point is never used.
"""
import csv
import datetime
import io
import json
import re
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

ERROR, WARNING, INFO = 'error', 'warning', 'info'
MAX_UNEVEN_ROWS_SHOWN = 20


class InputError(Exception):
    """The input cannot be read or understood; nothing was checked."""


class Report:
    """Findings, the checks that ran and the checks that could not run.

    A check that did not run is listed under ``not_checked`` and is never reported as a pass.
    """

    def __init__(self, tool):
        self.tool = tool
        self.findings = []
        self.checked = []
        self.not_checked = []
        self.figures = {}

    def add(self, severity, code, message, ref='', hard_flag=False, **extra):
        finding = {'severity': severity, 'code': code, 'ref': str(ref), 'message': message}
        if hard_flag:
            finding['hard_flag'] = True
        finding.update(extra)
        self.findings.append(finding)

    def ran(self, name):
        if name not in self.checked:
            self.checked.append(name)

    def skipped(self, name, reason):
        self.not_checked.append({'check': name, 'reason': reason})

    def errors(self):
        return [f for f in self.findings if f['severity'] == ERROR]

    def as_dict(self):
        return {
            'tool': self.tool,
            'result': 'errors' if self.errors() else 'no-errors-in-checked-scope',
            'hard_flags': sum(1 for f in self.findings if f.get('hard_flag')),
            'errors': len(self.errors()),
            'warnings': sum(1 for f in self.findings if f['severity'] == WARNING),
            'checked': self.checked,
            'not_checked': self.not_checked,
            'figures': self.figures,
            'findings': self.findings,
        }

    def text(self):
        lines = []
        for f in self.findings:
            mark = 'HARD FLAG' if f.get('hard_flag') else f['severity'].upper()
            ref = ' [' + f['ref'] + ']' if f['ref'] else ''
            lines.append(mark + ' ' + f['code'] + ref + ': ' + f['message'])
            if f.get('question'):
                lines.append('  Ask: ' + f['question'])
        for key, value in self.figures.items():
            lines.append('FIGURE ' + key + ': ' + json.dumps(value, ensure_ascii=False))
        lines.append('CHECKED: ' + (', '.join(self.checked) or 'nothing'))
        for item in self.not_checked:
            lines.append('NOT CHECKED ' + item['check'] + ': ' + item['reason'])
        data = self.as_dict()
        lines.append('RESULT: %d error(s), %d warning(s), %d hard flag(s), %d check(s) not run. '
                     'A check that did not run is not a pass.'
                     % (data['errors'], data['warnings'], data['hard_flags'], len(self.not_checked)))
        return '\n'.join(lines)

    def emit(self, as_json):
        """Print the report and return the process exit code: 0 no errors, 1 errors."""
        out = json.dumps(self.as_dict(), ensure_ascii=False, indent=2) if as_json else self.text()
        sys.stdout.write(out + '\n')
        return 1 if self.errors() else 0


def configure_output():
    """Pin UTF-8 output so the same bytes come out on macOS, Linux and Windows."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8', newline='\n')
        except (AttributeError, ValueError):
            pass


def norm(name):
    """Column-name key: case, spaces, hyphens, underscores and punctuation do not matter."""
    return re.sub(r'[^a-z0-9%#]+', '', str(name).lower())


def read_text(path):
    try:
        with open(path, 'rb') as handle:
            raw = handle.read()
    except OSError as error:
        raise InputError('cannot read %s: %s' % (path, error.strerror or error))
    for encoding in ('utf-8-sig', 'utf-16', 'cp1252'):
        try:
            return raw.decode(encoding)
        except UnicodeError:
            continue
    raise InputError('cannot decode %s as text' % path)


def read_csv(path):
    """Return (header, rows) for a delimited text file; rows are dicts keyed by the file's header.

    Every row must have exactly as many fields as the header. A row with more or fewer cannot be
    assigned to columns (the usual cause is an unquoted delimiter inside a value such as 1,250.00),
    so the file is refused with the line number and field count of each such row. A row is never
    padded with blanks and extra fields are never dropped. Wholly blank lines are skipped.
    """
    text = read_text(path)
    if not text.strip():
        raise InputError('%s is empty' % path)
    first = text.splitlines()[0]
    delimiter = max(',;\t|', key=first.count) if any(first.count(d) for d in ',;\t|') else ','
    reader = csv.reader(io.StringIO(text, newline=''), delimiter=delimiter)
    table, numbers = [], []
    for row in reader:
        if any(cell.strip() for cell in row):
            table.append(row)
            numbers.append(reader.line_num)
    if not table:
        raise InputError('%s has no rows' % path)
    expected = len(table[0])
    uneven = ['line %d has %d field(s) (%d %s)' % (number, len(row), abs(len(row) - expected),
                                                  'extra' if len(row) > expected else 'missing')
              for number, row in zip(numbers[1:], table[1:]) if len(row) != expected]
    if uneven:
        shown = uneven[:MAX_UNEVEN_ROWS_SHOWN]
        more = len(uneven) - len(shown)
        raise InputError('%s: the header has %d column(s), but %s%s. A row that does not match the header cannot '
                         'be assigned to columns, so nothing was checked. Quote any value that contains the '
                         'delimiter, or export the file again.'
                         % (path, expected, '; '.join(shown), '; and %d more row(s)' % more if more else ''))
    return table_rows(table, path, numbers)


def table_rows(table, label, numbers=None):
    """Rows as dicts keyed by header. ``numbers`` gives each table row's line in the source file."""
    header = [str(cell).strip() for cell in table[0]]
    keys = [norm(h) for h in header if h]
    if len(keys) != len(set(keys)):
        raise InputError('%s: two columns have the same name once case and spacing are ignored' % label)
    rows = []
    for index, cells in enumerate(table[1:], start=1):
        row = {header[i]: str(cells[i]).strip() if i < len(cells) else '' for i in range(len(header)) if header[i]}
        row['__line__'] = numbers[index] if numbers else index + 1
        rows.append(row)
    return header, rows


def read_json(path):
    try:
        return json.loads(read_text(path), parse_float=lambda text: text, parse_int=lambda text: text)
    except ValueError as error:
        raise InputError('%s is not valid JSON: %s' % (path, error))


class Columns:
    """Map canonical field names to the columns a file actually has, by accepted aliases."""

    def __init__(self, header, aliases, label):
        self.found = {}
        by_key = {norm(h): h for h in header if h}
        for field, names in aliases.items():
            hits = [by_key[norm(n)] for n in [field] + list(names) if norm(n) in by_key]
            hits = list(dict.fromkeys(hits))
            if len(hits) > 1:
                raise InputError('%s: columns %s all match the field "%s"; the layout is ambiguous'
                                 % (label, ', '.join(hits), field))
            if hits:
                self.found[field] = hits[0]

    def has(self, field):
        return field in self.found

    def get(self, row, field):
        return row.get(self.found[field], '').strip() if field in self.found else ''


def parse_decimal(text, decimal_comma=False):
    """Parse a money or quantity cell. Return None for blank; raise ValueError when unreadable.

    Accepts thousands separators, a leading or trailing currency symbol or code, a trailing percent
    sign, and accounting parentheses or a trailing minus for negatives. Blank is unknown, never zero.
    """
    if text is None:
        return None
    value = str(text).strip()
    if value == '' or value in ('-', '—', '–'):
        return None
    negative = False
    if value.startswith('(') and value.endswith(')'):
        negative, value = True, value[1:-1]
    value = value.replace('\u2212', '-').replace('\u00a0', '').replace(' ', '').replace("'", '')
    for _ in range(2):  # a sign may sit before or after a currency symbol: -$5 or $-5
        if value[:1] in ('-', '+'):
            negative, value = negative != (value[0] == '-'), value[1:]
        value = re.sub(r'^[^\d.,+-]+', '', value)
    value = re.sub(r'[^\d.,-]+$', '', value)
    if value.endswith('-'):
        negative, value = not negative, value[:-1]
    group, point = ('.', ',') if decimal_comma else (',', '.')
    grouped = r'\d{1,3}(?:%s\d{3})+(?:%s\d+)?' % (re.escape(group), re.escape(point))
    if group in value and not re.fullmatch(grouped, value):
        # 1.234,56 read with the wrong convention would silently become 1.23456.
        raise ValueError('number %r does not fit the %s convention'
                         % (text, 'decimal-comma' if decimal_comma else 'decimal-point'))
    value = value.replace(group, '').replace(point, '.')
    if not re.fullmatch(r'\d+(\.\d+)?|\.\d+', value):
        raise ValueError('not a number: %r' % text)
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise ValueError('not a number: %r' % text)
    return -number if negative else number


def quantize(value, unit):
    return value.quantize(unit, rounding=ROUND_HALF_UP)


def money(value):
    """Plain decimal text without exponent, for messages and figures."""
    return format(value, 'f')


MONTHS = {m: i for i, m in enumerate(
    ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'], start=1)}


def parse_date(text, day_first=None):
    """Parse a calendar date. Return None for blank; raise ValueError when unreadable or ambiguous.

    Reads ISO dates (with or without a time), ``05-Jan-26`` / ``5 January 2026``, and slash or dot
    dates. A numeric date such as 03/04/2026 needs ``day_first`` True or False; it is never guessed.
    Weekday names and the ``A`` (actual) or ``*`` (constraint) marks of schedule exports are ignored.
    """
    if text is None:
        return None
    value = str(text).strip()
    if value == '' or value.upper() in ('NA', 'N/A', '-', 'NULL', 'NONE'):
        return None
    value = re.sub(r'^(mon|tue|wed|thu|fri|sat|sun)[a-z]*[,.]?\s+', '', value, flags=re.I)
    value = re.sub(r'\s*(\*|\bA)\s*$', '', value).strip()
    match = re.match(r'^(\d{4})-(\d{1,2})-(\d{1,2})(?:[T ].*)?$', value)
    if match:
        return _date(int(match.group(1)), int(match.group(2)), int(match.group(3)), text)
    match = re.match(r'^(\d{1,2})[-\s/.]([A-Za-z]{3,9})[-\s/.,]+(\d{2,4})(?:\s.*)?$', value)
    if match and match.group(2)[:3].lower() in MONTHS:
        return _date(_year(match.group(3)), MONTHS[match.group(2)[:3].lower()], int(match.group(1)), text)
    match = re.match(r'^([A-Za-z]{3,9})[\s.]+(\d{1,2}),?\s+(\d{4})(?:\s.*)?$', value)
    if match and match.group(1)[:3].lower() in MONTHS:
        return _date(int(match.group(3)), MONTHS[match.group(1)[:3].lower()], int(match.group(2)), text)
    match = re.match(r'^(\d{1,2})[/.](\d{1,2})[/.](\d{2,4})(?:\s.*)?$', value)
    if match:
        first, second, year = int(match.group(1)), int(match.group(2)), _year(match.group(3))
        if first > 12 and second <= 12:
            return _date(year, second, first, text)
        if second > 12 and first <= 12:
            return _date(year, first, second, text)
        if day_first is None:
            if first == second:
                return _date(year, first, second, text)
            raise ValueError('ambiguous date %r: say whether the day or the month comes first' % text)
        return _date(year, second, first, text) if day_first else _date(year, first, second, text)
    raise ValueError('not a date: %r' % text)


def _year(text):
    year = int(text)
    return year + 2000 if len(text) <= 2 else year


def _date(year, month, day, text):
    try:
        return datetime.date(year, month, day)
    except ValueError:
        raise ValueError('not a date: %r' % text)


def add_days(start, days, working=False, holidays=()):
    """The date ``days`` after ``start``. Working days skip Saturday, Sunday and listed holidays."""
    if not working:
        return start + datetime.timedelta(days=days)
    current, left = start, days
    while left > 0:
        current += datetime.timedelta(days=1)
        if current.weekday() < 5 and current not in holidays:
            left -= 1
    return current


def truthy(text):
    return norm(text) in ('y', 'yes', 'true', '1', 'x')


def run(main):
    """Run a checker's main(): exit 2 with one line when the input cannot be checked at all."""
    configure_output()
    try:
        return main()
    except InputError as error:
        sys.stderr.write('cannot check: %s\n' % error)
        return 2
