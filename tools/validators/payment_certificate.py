#!/usr/bin/env python3
"""Read-only checker for a contractor payment application or progress certificate.

    python3 -I payment_certificate.py --application application.json [--lines lines.csv] [--sov sov.csv]
                                      [--prior prior.json|prior.csv] [--changes CHANGES.csv]
                                      [--today YYYY-MM-DD] [--decimal-comma] [--day-first|--month-first]
                                      [--tolerance AMOUNT] [--percent-tolerance POINTS] [--json]

Recomputes the application from its own lines and compares it with the contract Schedule of Values,
the approved changes, and the prior certificate (docs/records/construction.md). Built for US practice:
AIA G702/G703 applications under an AIA A201 contract. The currency, the retainage rule and any tax
rate are inputs, not assumptions. It writes nothing and certifies nothing. Exit 0: no errors in what
was checked; 1: errors; 2: the input could not be checked.

Spreadsheet precision. A pay application kept in a spreadsheet shows amounts to the cent and
percentages to two decimals while the cells behind them hold unrounded values, so figures taken from
the cells and figures taken from the printed sheet differ by fractions of a cent. Two rules keep
that out of the arithmetic errors, and neither hides a real one:

- Amounts in the application's own arithmetic (line totals and balances, the sum of the lines,
  retainage, earned less retainage, payment due, balance to finish, tax). Up to half a rounding unit
  apart (the application's "rounding", 0.01 by default) two amounts are equal at the currency unit.
  Beyond that and below one whole unit the difference is accepted as display rounding and listed
  as an info finding. A unit or more is an error, unless --tolerance AMOUNT was given and the
  difference is no larger; each one accepted that way is listed as an info finding too.
- Percentages. A stated percent is compared at the precision it is written with, and never finer
  than two decimals: the recomputed and the stated percent may differ by --percent-tolerance
  (0.01 percentage points by default) or by one step of the written precision, whichever is larger.
  A stated percent that is not the recomputed one at that precision is listed as an info finding.

Nothing is accepted silently: every accepted difference is an info finding that names the
comparison, the difference and the allowance, and the nonzero differences of at most half a unit
are counted in one closing info finding.

Neither rule, and no tolerance, applies to overbilling or to a comparison with an authoritative
source: the contract sum, the contract Schedule of Values, the approved changes and the prior
certificate. There, two amounts more than half a rounding unit apart always differ.
"""
import argparse
import datetime
import importlib.util
import sys
from decimal import Decimal
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location('as_' + name, Path(__file__).with_name(name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ca = _load('ca_common')
change_orders = _load('change_orders')

LINE_ALIASES = {
    'id': ['item', 'item no', 'line', 'line no', 'no', 'cost code', '#'],
    'description': ['description of work', 'work', 'trade'],
    'scheduled_value': ['scheduled value', 'contract value', 'value', 'budget', 'contract amount'],
    'previous': ['from previous application', 'previous applications', 'previous application',
                 'previously certified', 'previous certificates', 'work completed previous', 'prior'],
    'this_period': ['this period', 'work completed this period', 'current', 'this application', 'this claim'],
    'stored': ['materials presently stored', 'stored materials', 'materials stored', 'materials on site'],
    'total': ['total completed and stored to date', 'total completed and stored', 'total to date',
              'to date', 'total completed', 'cumulative'],
    'percent': ['%', '% complete', 'percent complete', 'pct', '% g/c'],
    'balance': ['balance to finish', 'balance', 'remaining'],
    'retainage': ['retention', 'holdback', 'retainage amount'],
    'change_id': ['change', 'change order', 'co no', 'change no', 'variation'],
    'currency': ['ccy'],
}
STATED = ('total_completed_and_stored', 'retainage', 'earned_less_retainage', 'previous_certificates',
          'current_payment_due', 'balance_to_finish')


PERCENT_DISPLAY_DIGITS = 2                 # a spreadsheet shows percent complete to two decimals
DEFAULT_PERCENT_TOLERANCE = Decimal('0.01')  # percentage points


def rounding_unit(value):
    """The smallest currency unit, always written with a decimal point: 0.01, 1, 0.05."""
    try:
        unit = Decimal(str(value if value is not None else '0.01'))
    except ArithmeticError:
        raise ca.InputError('rounding %r is not a number' % value)
    if unit <= 0:
        raise ca.InputError('rounding must be positive')
    return unit


def tolerance(value, what):
    """An optional non-negative tolerance given on the command line, with a decimal point."""
    if value is None:
        return None
    try:
        amount = Decimal(str(value))
    except ArithmeticError:
        raise ca.InputError('%s %r is not a number' % (what, value))
    if not amount.is_finite() or amount < 0:
        raise ca.InputError('%s must be zero or more' % what)
    return amount


class Check:
    def __init__(self, args):
        self.args = args
        self.report = ca.Report('payment_certificate')
        self.app = ca.read_json(args.application)
        if not isinstance(self.app, dict):
            raise ca.InputError('%s must be a JSON object' % args.application)
        self.unit = rounding_unit(self.app.get('rounding'))
        self.tolerance = tolerance(args.tolerance, '--tolerance')
        percent_tolerance = tolerance(args.percent_tolerance, '--percent-tolerance')
        self.percent_tolerance = DEFAULT_PERCENT_TOLERANCE if percent_tolerance is None else percent_tolerance
        self.ref = 'certificate ' + str(self.app.get('certificate_no') or '?')
        self.currency = str(self.app.get('currency') or '').strip()
        self.other_currencies = set()   # currencies other sources state, by their own spelling
        self.mixed_lines = False
        self.sub_unit = []   # nonzero differences of at most half a rounding unit

    def number(self, value, what):
        try:
            return ca.parse_decimal(value, self.args.decimal_comma)
        except ValueError:
            raise ca.InputError('%s %r is not a number' % (what, value))

    def date(self, value, what):
        try:
            return ca.parse_date(value, self.args.day_first)
        except ValueError as error:
            raise ca.InputError('%s: %s' % (what, error))

    def exceeds(self, a, b, what, ref=None):
        """Strict comparison of two amounts: True when they are more than half a rounding unit apart.

        This is the only rule for overbilling and for every comparison with an authoritative source:
        the contract sum, the contract Schedule of Values, the approved changes and the prior
        certificate. --tolerance never reaches it.
        """
        gap = abs(a - b)
        if gap > self.unit / 2:
            return True
        self.note_equal_at_unit(gap, what, ref)
        return False

    def differs(self, a, b, what, ref=None):
        """Comparison of a stated figure with the application's own arithmetic, allowing display rounding.

        Up to half a rounding unit apart the two are the same amount at the currency unit. Beyond
        that and below one whole unit is spreadsheet display rounding; beyond that, a difference up
        to and including --tolerance is accepted when one was given. Each accepted difference above
        half a unit is listed as an info finding with its source, size and allowance.
        """
        gap = abs(a - b)
        if gap <= self.unit / 2:
            self.note_equal_at_unit(gap, what, ref)
            return False
        if gap < self.unit:
            allowance = 'less than one rounding unit (%s), the default allowance for display rounding' % ca.money(self.unit)
        elif self.tolerance is not None and gap <= self.tolerance:
            allowance = 'within the --tolerance of %s' % ca.money(self.tolerance)
        else:
            return True
        self.report.add(ca.INFO, 'rounding-difference-accepted',
                        '%s: recomputed %s, stated %s. The difference of %s is %s. Accepted as rounding, not verified as correct.'
                        % (what, ca.money(a), ca.money(b), ca.money(gap), allowance), ref=ref or self.ref)
        return False

    def note_equal_at_unit(self, gap, what, ref):
        """Remember a nonzero difference of at most half a rounding unit; summarized once at the end."""
        if gap:
            self.sub_unit.append((gap, what, str(ref or self.ref)))

    def summarize_sub_unit(self):
        if not self.sub_unit:
            return
        gap, what, ref = max(self.sub_unit, key=lambda item: item[0])
        self.report.add(ca.INFO, 'sub-unit-differences',
                        '%d comparison(s) differed by a nonzero amount of at most half a rounding unit (%s) and were '
                        'treated as equal at the currency unit. The largest is %s, in "%s" at %s.'
                        % (len(self.sub_unit), ca.money(self.unit / 2), ca.money(gap), what, ref), ref=self.ref)

    def at_unit(self, value):
        """A figure for the report: rounded to the currency unit only when it is finer than the unit."""
        rounded = ca.quantize(value, self.unit)
        return value if rounded == value else rounded

    def foreign(self, currency):
        """True when a source states a currency other than the application's. Amounts in two
        currencies are never compared as equal and never added together."""
        currency = (currency or '').strip()
        if not currency:
            return False
        if ca.norm(currency) != ca.norm(self.currency):
            self.other_currencies.add(currency)
        return bool(self.currency) and ca.norm(currency) != ca.norm(self.currency)

    def currency_coverage(self, lines, has_column, what):
        """Say whether a source's currency was checked; a source that states none was not."""
        name = 'currency of ' + what
        if not self.currency:
            self.report.skipped(name, 'the application states no currency')
        elif not has_column or any(not l['currency'] for l in lines):
            self.report.skipped(name, 'it does not state a currency on every line, so it was assumed to be %s' % self.currency)
        elif not any(self.foreign(l['currency']) for l in lines):
            self.report.ran(name)   # a line in another currency is already an error, never a pass

    def compare(self, code, what, computed, stated, ref=None, source=False):
        """Record an error when a stated figure differs from the recomputed one.

        ``source=True`` marks a comparison with an authoritative source, which is always strict.
        """
        if stated is None:
            self.report.skipped(what, 'the application states no such figure')
            return
        if (self.exceeds if source else self.differs)(computed, stated, what, ref):
            self.report.add(ca.ERROR, code, '%s: recomputed %s, application states %s (difference %s).'
                            % (what, ca.money(computed), ca.money(stated), ca.money(stated - computed)),
                            ref=ref or self.ref)
        self.report.ran(what)

    # --- lines -----------------------------------------------------------------------------------

    def read_lines(self, source, label):
        if isinstance(source, list):
            if not source:
                raise ca.InputError('%s has no lines' % label)
            header = list(dict.fromkeys(k for row in source for k in row))
            rows = [dict({k: str(v) if v is not None else '' for k, v in row.items()}, __line__=i)
                    for i, row in enumerate(source, start=1)]
        else:
            header, rows = ca.read_csv(source)
        cols = ca.Columns(header, LINE_ALIASES, label)
        if not cols.has('id'):
            raise ca.InputError('%s has no column identifying each line' % label)
        lines, seen = [], set()
        for row in rows:
            lid = cols.get(row, 'id')
            if not lid or ca.norm(lid) in ('total', 'totals', 'grandtotal', 'subtotal'):
                continue
            if lid.lower() in seen:
                raise ca.InputError('%s: line ID %s is used twice' % (label, lid))
            seen.add(lid.lower())
            line = {'id': lid, 'description': cols.get(row, 'description'), 'change_id': cols.get(row, 'change_id'),
                    'currency': cols.get(row, 'currency')}
            for field in ('scheduled_value', 'previous', 'this_period', 'stored', 'total', 'balance', 'retainage'):
                line[field] = self.number(cols.get(row, field), '%s line %s %s' % (label, lid, field))
            line['percent_text'] = cols.get(row, 'percent')
            lines.append(line)
        if not lines:
            raise ca.InputError('%s has no lines' % label)
        return lines, cols

    def check_lines(self):
        source = self.args.lines or self.app.get('lines')
        if source is None:
            raise ca.InputError('give the application lines in the JSON "lines" list or with --lines')
        self.lines, cols = self.read_lines(source, str(self.args.lines or self.args.application))
        if not cols.has('scheduled_value'):
            raise ca.InputError('the application lines have no scheduled value column')
        report = self.report
        for line in self.lines:
            lid, value = line['id'], line['scheduled_value']
            if self.foreign(line['currency']):
                self.mixed_lines = True
                report.add(ca.ERROR, 'currency-mismatch',
                           'The line is in %s but the application is in %s. Amounts in two currencies cannot be added.'
                           % (line['currency'], self.currency), ref=lid)
            if value is None:
                report.add(ca.ERROR, 'scheduled-value-missing', 'The line has no scheduled value.', ref=lid)
                continue
            parts = [line[k] for k in ('previous', 'this_period', 'stored')]
            if line['total'] is None:
                if parts[0] is None and parts[1] is None:
                    report.add(ca.ERROR, 'line-progress-missing', 'The line states no work completed and no total.', ref=lid)
                    continue
                line['total'] = sum((p or Decimal(0)) for p in parts)
            elif parts[0] is not None or parts[1] is not None:
                computed = sum((p or Decimal(0)) for p in parts)
                if self.differs(computed, line['total'], 'previous + this period + stored = total', lid):
                    report.add(ca.ERROR, 'line-total-arithmetic',
                               'Previous %s + this period %s + stored %s = %s, but the line states a total of %s.'
                               % (ca.money(parts[0] or Decimal(0)), ca.money(parts[1] or Decimal(0)),
                                  ca.money(parts[2] or Decimal(0)), ca.money(computed), ca.money(line['total'])), ref=lid)
            total = line['total']
            # A line is billed in the direction of its scheduled value: an addition from 0 up to the
            # value, a credit or deduct from 0 down to the (negative) value.
            wrong_sign = [(what, amount) for what, amount in (('total completed and stored', total),
                                                              ('previous', line['previous']), ('stored', line['stored']))
                          if amount is not None and amount != 0 and (amount > 0) != (value > 0)]
            if value != 0 and wrong_sign:
                credit = value < 0
                report.add(ca.ERROR, 'line-billed-wrong-sign',
                           '%s, but %s. %s' % (
                               'The scheduled value %s is a credit or deduct' % ca.money(value) if credit
                               else 'The scheduled value %s is an addition' % ca.money(value),
                               ' and '.join('%s is %s' % (what, ca.money(amount)) for what, amount in wrong_sign),
                               'The credit is being billed as an addition instead of reducing the amount due. Do not certify it.'
                               if credit else 'A negative amount on this line reduces the claim below zero. Ask why.'),
                           ref=lid, hard_flag=credit)
            over = total > value if value >= 0 else total < value
            if over and self.exceeds(total, value, 'total completed and stored within the scheduled value', lid) \
                    and not (value != 0 and wrong_sign):
                pct = ' (%s%%)' % ca.money(ca.quantize(total / value * 100, Decimal('0.01'))) if value else ''
                report.add(ca.ERROR, 'line-overbilled',
                           'Total completed and stored %s is more than the scheduled value %s%s.'
                           % (ca.money(total), ca.money(value), pct), ref=lid)
            if line['this_period'] is not None and line['this_period'] < 0 <= value:
                report.add(ca.WARNING, 'negative-progress',
                           'This period is %s: progress certified earlier is being taken back. Ask why.'
                           % ca.money(line['this_period']), ref=lid)
            if line['this_period'] is not None and line['this_period'] > 0 > value and not wrong_sign:
                report.add(ca.WARNING, 'credit-taken-back',
                           'This period is %s on a credit line: part of a credit applied earlier is being taken back. Ask why.'
                           % ca.money(line['this_period']), ref=lid)
            if line['balance'] is not None and self.differs(value - total, line['balance'],
                                                            'scheduled value − total = balance', lid):
                report.add(ca.ERROR, 'line-balance-arithmetic',
                           'Scheduled value %s − total %s = %s, but the line states a balance of %s.'
                           % (ca.money(value), ca.money(total), ca.money(value - total), ca.money(line['balance'])), ref=lid)
            if line['percent_text'] and value:
                stated = self.number(line['percent_text'], 'line %s percent' % lid)
                digits = len(line['percent_text'].strip().rstrip('%').strip().partition('.' if not self.args.decimal_comma else ',')[2])
                # Compare at the precision the percent is written with, but never finer than a
                # spreadsheet displays it: a cell exported unrounded (33.333333333333336) is the
                # same claim as the 33.33 printed on the sheet.
                step = Decimal(1).scaleb(-min(digits, PERCENT_DISPLAY_DIGITS))
                computed, stated = ca.quantize(total / value * 100, step), ca.quantize(stated, step)
                allowance = max(step, self.percent_tolerance)
                if abs(computed - stated) > allowance:
                    report.add(ca.ERROR, 'line-percent-arithmetic',
                               'Total %s ÷ scheduled value %s = %s%%, but the line states %s%%.'
                               % (ca.money(total), ca.money(value), ca.money(computed), ca.money(stated)), ref=lid)
                elif computed != stated:
                    report.add(ca.INFO, 'rounding-difference-accepted',
                               'percent complete: total %s ÷ scheduled value %s = %s%%, stated %s%%. The difference of %s '
                               'percentage point(s) is within the allowance of %s. Accepted as rounding, not verified as correct.'
                               % (ca.money(total), ca.money(value), ca.money(computed), ca.money(stated),
                                  ca.money(abs(computed - stated)), ca.money(allowance)), ref=lid)
        self.usable = [l for l in self.lines if l['scheduled_value'] is not None and l['total'] is not None]
        report.ran('line arithmetic: previous + this period + stored = total, percent and balance')
        report.ran('overbilling: no line above 100% of its scheduled value')
        report.ran('billing direction: additions billed as positive, credits and deducts as negative')
        if len(self.usable) != len(self.lines):
            report.skipped('application totals', 'one or more lines are incomplete, so sums would be wrong')

    # --- contract --------------------------------------------------------------------------------

    def check_contract(self):
        contract = self.app.get('contract') or {}
        original, changes, revised = (self.number(contract.get(k), 'contract ' + k)
                                      for k in ('original_sum', 'approved_changes', 'revised_sum'))
        self.revised = revised
        if original is not None and changes is not None:
            computed = original + changes
            if revised is None:
                self.revised = computed
            self.compare('contract-sum-arithmetic', 'original contract + approved changes = revised contract', computed, revised,
                         source=True)
        else:
            self.report.skipped('original contract + approved changes = revised contract',
                                'the application states no original sum or no approved changes')
        complete = len(self.usable) == len(self.lines)
        scheduled = sum(l['scheduled_value'] for l in self.usable)
        if complete and self.revised is not None:
            self.compare('scheduled-values-differ-from-contract', 'sum of scheduled values = revised contract', scheduled, self.revised,
                         source=True)
        change_lines = [l for l in self.usable if l['change_id']]
        if complete and change_lines and original is not None:
            self.compare('base-lines-differ-from-original-contract', 'sum of base scheduled values = original contract',
                         scheduled - sum(l['scheduled_value'] for l in change_lines), original, source=True)
            self.compare('change-lines-differ-from-approved-changes', 'sum of change lines = approved changes',
                         sum(l['scheduled_value'] for l in change_lines), changes, source=True)
        self.stated_changes = changes
        self.check_sov()
        self.check_changes()

    def check_sov(self):
        name = 'application lines against the contract Schedule of Values'
        if not self.args.sov:
            self.report.skipped(name, 'no Schedule of Values was supplied; a line that is not in the contract cannot be detected')
            return
        sov, sov_cols = self.read_lines(self.args.sov, str(self.args.sov))
        by_id = {l['id'].lower(): l for l in sov}
        foreign = {l['id'].lower() for l in sov if self.foreign(l['currency'])}
        for line in sov:
            if line['id'].lower() in foreign:
                self.report.add(ca.ERROR, 'sov-currency-differs',
                                'The contract Schedule of Values states this line in %s but the application is in %s. '
                                'The two amounts were not compared.' % (line['currency'], self.currency), ref=line['id'])
        self.currency_coverage(sov, sov_cols.has('currency'), 'the Schedule of Values')
        claimed = set()
        for line in self.lines:
            claimed.add(line['id'].lower())
            base = by_id.get(line['id'].lower())
            if base is None:
                if not line['change_id']:
                    self.report.add(ca.ERROR, 'line-not-in-contract',
                                    'The line is not in the contract Schedule of Values and names no approved change. '
                                    'It may be a change slipped into the claim. Do not certify it.',
                                    ref=line['id'], hard_flag=True)
                continue
            if line['id'].lower() in foreign:
                continue
            if (line['scheduled_value'] is not None and base['scheduled_value'] is not None
                    and self.exceeds(line['scheduled_value'], base['scheduled_value'],
                                     'scheduled value against the contract Schedule of Values', line['id'])):
                self.report.add(ca.ERROR, 'scheduled-value-changed',
                                'Scheduled value %s differs from the contract Schedule of Values (%s). A scheduled '
                                'value changes only through an approved change.'
                                % (ca.money(line['scheduled_value']), ca.money(base['scheduled_value'])), ref=line['id'])
        for lid, base in by_id.items():
            if lid not in claimed:
                self.report.add(ca.ERROR, 'contract-line-missing',
                                'The contract Schedule of Values line is missing from the application.', ref=base['id'])
        if foreign:
            self.report.skipped(name + ': %d line(s) in another currency' % len(foreign),
                                'amounts in two currencies cannot be compared')
        self.report.ran(name)

    def check_changes(self):
        name = 'changes in the claim against recorded approvals'
        change_lines = [l for l in self.lines if l['change_id']]
        self.pending = None
        if not self.args.changes:
            reason = 'no change register was supplied'
            if change_lines:
                reason += '; %d claimed change line(s) were not verified as approved' % len(change_lines)
            self.report.skipped(name, reason)
            self.report.skipped('approved changes against the change register', 'no change register was supplied')
            return
        register = change_orders.load_register(self.args.changes, self.report, self.args.decimal_comma, self.args.day_first)
        mine = [c for c in register.values() if not self.foreign(c['currency'])]
        if not self.currency:
            self.report.skipped('currency of the change register', 'the application states no currency')
        elif any(c['amount'] is not None and not c['currency'] for c in mine):
            self.report.skipped('currency of the change register',
                                'one or more changes state no currency, so they were assumed to be %s' % self.currency)
        else:
            self.report.ran('currency of the change register')
        approved = sum((c['amount'] for c in mine if change_orders.in_contract(c)), Decimal(0))
        self.pending = sum((c['amount'] for c in mine if c['amount'] is not None and c['kind'] != 'asi'
                            and not change_orders.in_contract(c) and c['status'] not in ('rejected', 'withdrawn')), Decimal(0))
        if self.stated_changes is not None:
            self.compare('approved-changes-differ-from-register', 'approved changes against the change register',
                         approved, self.stated_changes, source=True)
        for line in change_lines:
            change = register.get(line['change_id'].lower()) or next(
                (c for c in register.values() if c['contractor_ref'] and c['contractor_ref'].lower() == line['change_id'].lower()), None)
            if change is None:
                self.report.add(ca.ERROR, 'unapproved-change-in-claim',
                                'The line claims change %s, which has no row in the change register. Do not certify it.'
                                % line['change_id'], ref=line['id'], hard_flag=True)
            elif not change_orders.in_contract(change):
                self.report.add(ca.ERROR, 'unapproved-change-in-claim',
                                'The line claims change %s, whose status is %s%s. It has no recorded approval as a '
                                'Change Order. Do not certify it.'
                                % (change['id'], change['status'] or 'unknown',
                                   ' (%s)' % change['kind'] if change['kind'] not in ('co', None) else ''),
                                ref=line['id'], hard_flag=True)
            elif self.foreign(change['currency']):
                self.report.add(ca.ERROR, 'change-currency-differs',
                                'The line claims change %s, which was approved in %s, but the application is in %s. '
                                'The approved amount does not cover this line. Do not certify it.'
                                % (change['id'], change['currency'], self.currency), ref=line['id'], hard_flag=True)
            elif line['scheduled_value'] is not None and self.exceeds(
                    line['scheduled_value'], change['amount'], 'change line value against the approved amount', line['id']):
                self.report.add(ca.ERROR, 'change-line-value-differs',
                                'The line carries change %s at %s, but the approved amount is %s.'
                                % (change['id'], ca.money(line['scheduled_value']), ca.money(change['amount'])), ref=line['id'])
        self.report.ran(name)

    # --- prior certificate -----------------------------------------------------------------------

    def check_prior(self):
        name = 'previous amounts against the prior certificate'
        self.prior_certified = None
        self.prior_unusable = False
        if not self.args.prior:
            self.report.skipped(name, 'no prior certificate was supplied (correct only for the first application)')
            return
        prior_currency = ''
        if str(self.args.prior).lower().endswith('.json'):
            prior = ca.read_json(self.args.prior)
            if not isinstance(prior, dict):
                raise ca.InputError('%s must be a JSON object' % self.args.prior)
            prior_lines, prior_cols = self.read_lines(prior.get('lines') or [], str(self.args.prior))
            stated = prior.get('stated') or {}
            prior_currency = str(prior.get('currency') or '').strip()
            self.prior_certified = self.number(stated.get('earned_less_retainage'), 'prior earned less retainage')
        else:
            prior_lines, prior_cols = self.read_lines(self.args.prior, str(self.args.prior))
        stated_currencies = [prior_currency] + [l['currency'] for l in prior_lines]
        foreign = sorted({c for c in stated_currencies if self.foreign(c)})
        if foreign:
            self.report.add(ca.ERROR, 'prior-currency-differs',
                            'The prior certificate is in %s but this application is in %s. Previous amounts were not '
                            'compared with it.' % (', '.join(foreign), self.currency), ref=self.ref)
            self.report.skipped(name, 'the prior certificate is in another currency')
            self.prior_certified = None
            self.prior_unusable = True
            return
        if not self.currency:
            self.report.skipped('currency of the prior certificate', 'the application states no currency')
        elif prior_currency or (prior_cols.has('currency') and all(l['currency'] for l in prior_lines)):
            self.report.ran('currency of the prior certificate')
        else:
            self.report.skipped('currency of the prior certificate',
                                'the prior certificate states no currency, so it was assumed to be %s' % self.currency)
        before = {}
        for line in prior_lines:
            total = line['total']
            if total is None:
                total = sum((line[k] or Decimal(0)) for k in ('previous', 'this_period', 'stored'))
            before[line['id'].lower()] = (line, total)
        for line in self.lines:
            earlier = before.pop(line['id'].lower(), None)
            if line['previous'] is None:
                continue
            prior_total = earlier[1] if earlier else Decimal(0)
            # Materials stored at the prior certificate either stay in the stored column or move into
            # previous work once installed, so both carried-forward values are accepted.
            prior_work = prior_total - ((earlier[0]['stored'] or Decimal(0)) if earlier else Decimal(0))
            nearer = min(prior_total, prior_work, key=lambda amount: abs(line['previous'] - amount))
            if self.exceeds(line['previous'], nearer, 'previous amount against the prior certificate', line['id']):
                self.report.add(ca.ERROR, 'previous-differs-from-prior-certificate',
                                'The line states %s from previous applications, but the prior certificate shows %s '
                                'completed and stored to date.' % (ca.money(line['previous']), ca.money(prior_total)), ref=line['id'])
        for lid, (line, total) in before.items():
            if total:
                self.report.add(ca.ERROR, 'prior-line-dropped',
                                'The prior certificate shows %s on this line, which is missing from this application.'
                                % ca.money(total), ref=line['id'])
        self.report.ran(name)

    # --- totals ----------------------------------------------------------------------------------

    def check_totals(self):
        report, app = self.report, self.app
        if not self.currency and self.other_currencies:
            report.add(ca.ERROR, 'application-currency-missing',
                       'The application states no currency, but its sources state %s. Whether the amounts are in the '
                       'same currency was not checked.' % ', '.join(sorted(self.other_currencies)), ref=self.ref)
            if len({ca.norm(c) for c in self.other_currencies}) > 1:
                self.mixed_lines = True
        if len(self.usable) != len(self.lines):
            return
        if self.mixed_lines:
            report.skipped('application totals', 'the amounts are in more than one currency and cannot be added')
            return
        stated = {k: self.number((app.get('stated') or {}).get(k), 'stated ' + k) for k in STATED}
        total = sum(l['total'] for l in self.lines)
        stored = sum((l['stored'] or Decimal(0)) for l in self.lines)
        self.compare('total-completed-arithmetic', 'sum of line totals = total completed and stored', total, stated['total_completed_and_stored'])

        retainage_rule = app.get('retainage') or {}
        work_rate = self.number(retainage_rule.get('work_percent'), 'retainage work_percent')
        stored_rate = self.number(retainage_rule.get('stored_percent'), 'retainage stored_percent')
        released = self.number(retainage_rule.get('released'), 'retainage released') or Decimal(0)
        cap_amount = self.number(retainage_rule.get('cap_amount'), 'retainage cap_amount')
        cap_rate = self.number(retainage_rule.get('cap_percent_of_contract'), 'retainage cap_percent_of_contract')
        invalid = ['%s %s' % (what, ca.money(value)) for what, value, top in (
            ('work_percent', work_rate, 100), ('stored_percent', stored_rate, 100), ('released', released, None),
            ('cap_amount', cap_amount, None), ('cap_percent_of_contract', cap_rate, 100))
            if value is not None and (value < 0 or (top is not None and value > top))]
        if invalid:
            report.add(ca.ERROR, 'retainage-input-invalid',
                       'The retainage rule is not usable: %s. A rate is between 0 and 100 and an amount is not negative.'
                       % ', '.join(invalid), ref=self.ref)
            report.skipped('amount due', 'the retainage rule is not usable')
            return
        retainage = None
        if work_rate is not None:
            if stored_rate is None:
                stored_rate = work_rate
            retainage = (total - stored) * work_rate / 100 + stored * stored_rate / 100
            caps = []
            if cap_amount is not None:
                caps.append(cap_amount)
            if cap_rate is not None and self.revised is not None:
                caps.append(self.revised * cap_rate / 100)
            if caps:
                retainage = min([retainage] + caps)
            held = ca.quantize(retainage, self.unit)
            if released > held:
                report.add(ca.ERROR, 'retainage-release-exceeds-held',
                           'Retainage released %s is more than the retainage held %s under the stated rates. Releasing it '
                           'would pay the contractor %s more than has been earned. The amount due was not computed.'
                           % (ca.money(released), ca.money(held), ca.money(released - held)), ref=self.ref, hard_flag=True)
                report.skipped('amount due', 'the retainage release exceeds the retainage held')
                return
            retainage = ca.quantize(retainage - released, self.unit)
            self.compare('retainage-arithmetic', 'retainage from the stated rates', retainage, stated['retainage'])
        else:
            report.skipped('retainage from the stated rates', 'no retainage rate was supplied; the stated amount was used as given')
        if any(l['retainage'] is not None for l in self.lines) and stated['retainage'] is not None:
            self.compare('retainage-lines-arithmetic', 'sum of line retainage = stated retainage',
                         sum((l['retainage'] or Decimal(0)) for l in self.lines) - released, stated['retainage'])
        if retainage is None:
            retainage = stated['retainage']
        if retainage is None:
            report.skipped('amount due', 'retainage is neither stated nor computable')
            return
        if retainage < 0:
            report.add(ca.ERROR, 'retainage-negative',
                       'Retainage is stated as %s. Negative retainage pays out more than has been earned. The amount due '
                       'was not computed.' % ca.money(retainage), ref=self.ref, hard_flag=True)
            report.skipped('amount due', 'the stated retainage is negative')
            return
        earned = total - retainage
        self.compare('earned-less-retainage-arithmetic', 'total completed − retainage = total earned less retainage',
                     earned, stated['earned_less_retainage'])
        previous = stated['previous_certificates']
        if self.prior_certified is not None:
            if previous is None:
                previous = self.prior_certified
            self.compare('previous-certificates-differ-from-prior', 'previous certificates = prior certificate total',
                         self.prior_certified, stated['previous_certificates'], source=True)
        elif self.args.prior:
            report.skipped('previous certificates = prior certificate total',
                           'the prior certificate is in another currency' if self.prior_unusable else
                           'the prior certificate was given as lines only, without its certified total')
        deductions = Decimal(0)
        for item in app.get('other_deductions') or []:
            amount = self.number(item.get('amount'), 'other deduction')
            if amount is None:
                raise ca.InputError('other deduction %r has no amount' % item.get('label'))
            deductions += amount
        if previous is None:
            report.skipped('current payment due', 'the application states no previous certificates total and no prior certificate was supplied')
            due = None
        else:
            due = earned - previous - deductions
            self.compare('current-payment-due-arithmetic', 'earned less retainage − previous certificates = current payment due',
                         due, stated['current_payment_due'])
        if self.revised is not None:
            self.compare('balance-to-finish-arithmetic', 'revised contract − earned less retainage = balance to finish including retainage',
                         self.revised - earned, stated['balance_to_finish'])
        tax = app.get('tax') or {}
        tax_rate = self.number(tax.get('rate_percent'), 'tax rate')
        tax_amount = None
        if tax_rate is not None and due is not None:
            tax_amount = ca.quantize(due * tax_rate / 100, self.unit)
            self.compare('tax-arithmetic', 'tax on the current payment due', tax_amount, self.number(tax.get('amount'), 'tax amount'))
            self.compare('gross-due-arithmetic', 'current payment due + tax = gross amount due', due + tax_amount,
                         self.number(tax.get('gross_due'), 'gross due'))
        elif tax:
            report.skipped('tax on the current payment due', 'no tax rate was supplied or the amount due could not be computed')
        figures = {
            'currency': self.currency,
            'revised_contract_sum': self.revised, 'total_completed_and_stored': total, 'retainage_held': retainage,
            'earned_less_retainage': earned, 'previous_certificates': previous, 'other_deductions': deductions or None,
            'current_payment_due': due, 'tax': tax_amount,
            'gross_due': due + tax_amount if due is not None and tax_amount is not None else None,
            'balance_to_finish_including_retainage': self.revised - earned if self.revised is not None else None,
            'percent_complete': ca.quantize(total / self.revised * 100, Decimal('0.01')) if self.revised else None,
            'pending_and_directed_changes': self.pending,
            'forecast_final_contract_sum': self.revised + self.pending if self.revised is not None and self.pending is not None else None,
        }
        report.figures['certificate'] = {k: (ca.money(self.at_unit(v)) if isinstance(v, Decimal) else v)
                                         for k, v in figures.items() if v is not None}
        if self.pending is None:
            report.skipped('cost forecast', 'no change register was supplied, so pending changes are unknown')
        elif self.revised is None:
            report.skipped('cost forecast', 'the revised contract sum is unknown')
        else:
            report.ran('cost forecast: revised contract + pending and directed changes')

    def check_review_window(self):
        name = 'review period'
        received = self.date(self.app.get('received'), 'received date')
        if received is None:
            self.report.skipped(name, 'the application records no date of receipt')
            return
        days = self.number(self.app.get('review_days', '7'), 'review_days')
        if days is None or days != days.to_integral_value() or days < 0:
            raise ca.InputError('review_days must be a whole number of days')
        deadline = received + datetime.timedelta(days=int(days))
        today = self.date(self.args.today, '--today') or datetime.date.today()
        self.report.figures['review'] = {'received': str(received), 'review_days': int(days), 'respond_by': str(deadline),
                                         'checked_on': str(today)}
        if today > deadline:
            self.report.add(ca.WARNING, 'review-period-passed',
                            'The application was received on %s. The %d-day period to certify, or to notify the contractor '
                            'and owner of the reasons for withholding, ended on %s (%d day(s) ago).'
                            % (received, int(days), deadline, (today - deadline).days), ref=self.ref)
        self.report.ran(name)

    def run(self):
        self.check_lines()
        self.check_contract()
        self.check_prior()
        self.check_totals()
        self.check_review_window()
        self.summarize_sub_unit()
        return self.report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--application', required=True, help='JSON with the stated figures of the application')
    parser.add_argument('--lines', help='CSV of the application lines, when they are not in the JSON')
    parser.add_argument('--sov', help='CSV of the contract Schedule of Values')
    parser.add_argument('--prior', help='prior certificate: its application JSON, or a CSV of its lines')
    parser.add_argument('--changes', help='change register CSV (CHANGES.csv or an export of the project register)')
    parser.add_argument('--today', help='date of the review, YYYY-MM-DD; defaults to the current date')
    parser.add_argument('--decimal-comma', action='store_true', help='numbers are written 1.234,56')
    parser.add_argument('--tolerance', metavar='AMOUNT',
                        help='in the application\'s own arithmetic, also accept a difference up to AMOUNT (written 0.05) and list it; '
                             'by default only a difference smaller than one rounding unit is accepted')
    parser.add_argument('--percent-tolerance', metavar='POINTS',
                        help='accepted difference between a stated and a recomputed percent, in percentage points '
                             '(default 0.01)')
    order = parser.add_mutually_exclusive_group()
    order.add_argument('--day-first', dest='day_first', action='store_const', const=True, default=None)
    order.add_argument('--month-first', dest='day_first', action='store_const', const=False)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    return Check(args).run().emit(args.json)


if __name__ == '__main__':
    sys.exit(ca.run(main))
