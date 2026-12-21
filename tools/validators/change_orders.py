#!/usr/bin/env python3
"""Read-only checker for a construction change register and contractor change quotes.

    python3 -I change_orders.py --register CHANGES.csv [--quote quote.json ...]
                                [--billed billed.csv] [--decimal-comma] [--day-first|--month-first] [--json]

Checks the register lifecycle and approval evidence (docs/records/construction.md), the arithmetic of a
contractor quote (line items, markups, tax, credits, total), and whether a change that appears on a
contractor payment application has a recorded approval. It writes nothing. Exit 0: no errors in what
was checked; 1: errors; 2: the input could not be checked.
"""
import argparse
import importlib.util
import sys
from decimal import Decimal
from pathlib import Path

_spec = importlib.util.spec_from_file_location('as_ca_common', Path(__file__).with_name('ca_common.py'))
ca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ca)

HEADER = ['id', 'description', 'status', 'source', 'document_ids', 'date', 'notes', 'kind', 'contractor_ref',
          'currency', 'amount', 'time_days', 'approved_by', 'approved_date', 'approval_source',
          'certified_in', 'paid_date']
ALIASES = {
    'id': ['change id', 'no', 'number', 'ref', 'co no', 'pco no', 'change no', '#'],
    'description': ['title', 'subject', 'change description'],
    'status': ['state', 'lifecycle'],
    'source': ['origin', 'initiated by'],
    'document_ids': ['documents', 'document id'],
    'date': ['date raised', 'raised', 'date issued', 'issued'],
    'notes': ['remarks', 'comments'],
    'kind': ['type', 'instrument'],
    'contractor_ref': ['contractor reference', 'contractor no', 'cor no', 'quote ref'],
    'currency': ['ccy'],
    'amount': ['value', 'cost', 'net amount', 'change amount', 'add deduct'],
    'time_days': ['days', 'time', 'time impact', 'time extension days', 'extension days'],
    'approved_by': ['approver', 'authorized by', 'authorised by'],
    'approved_date': ['approval date', 'date approved', 'authorized date', 'authorised date'],
    'approval_source': ['approval document', 'approval evidence', 'authorization source', 'authorisation source'],
    'certified_in': ['certificate', 'certificate no', 'pay app', 'payment certificate'],
    'paid_date': ['date paid', 'paid'],
}
STATUS = {'proposed': 'proposed', 'underreview': 'under-review', 'inreview': 'under-review',
          'approved': 'approved', 'rejected': 'rejected', 'withdrawn': 'withdrawn',
          'certified': 'certified', 'paid': 'paid'}
KIND = {'pco': 'pco', 'proposedchangeorder': 'pco', 'cor': 'cor', 'changeorderrequest': 'cor',
        'co': 'co', 'changeorder': 'co', 'variation': 'co', 'variationorder': 'co', 'vo': 'co',
        'ccd': 'ccd', 'constructionchangedirective': 'ccd', 'asi': 'asi',
        'architectssupplementalinstructions': 'asi', 'architectssupplementalinstruction': 'asi',
        'supplementalinstruction': 'asi'}
APPROVED = ('approved', 'certified', 'paid')
OPEN = ('proposed', 'under-review')
QUOTE_BASES = ('subtotal', 'running')


def load_register(path, report, decimal_comma=False, day_first=None):
    """Return the register's readable changes keyed by id, adding findings for what is wrong."""
    header, rows = ca.read_csv(path)
    cols = ca.Columns(header, ALIASES, str(path))
    for field in ('id', 'status'):
        if not cols.has(field):
            raise ca.InputError('%s has no column for "%s"' % (path, field))
    missing = [f for f in HEADER if not cols.has(f)]
    if missing:
        report.skipped('register columns: ' + ', '.join(missing),
                       'the register has no such column; nothing about it was checked')
    changes, seen = {}, set()
    for row in rows:
        line = 'line %d' % row['__line__']
        cid = cols.get(row, 'id')
        if not cid:
            report.add(ca.ERROR, 'missing-id', line + ' has no change ID.', ref=line)
            continue
        if cid.lower() in seen:
            report.add(ca.ERROR, 'duplicate-id', 'Change ID is used on more than one row.', ref=cid)
            continue
        seen.add(cid.lower())
        change = {'id': cid, 'line': row['__line__'], 'status': None, 'kind': None, 'amount': None,
                  'time_days': None, 'currency': cols.get(row, 'currency'),
                  'contractor_ref': cols.get(row, 'contractor_ref'), 'certified_in': cols.get(row, 'certified_in')}
        changes[cid.lower()] = change
        raw_status = cols.get(row, 'status')
        change['status'] = STATUS.get(ca.norm(raw_status))
        if change['status'] is None:
            report.add(ca.ERROR, 'unknown-status',
                       'Status %r is not one of proposed, under-review, approved, rejected, withdrawn, '
                       'certified, paid. The change is treated as not approved.' % raw_status, ref=cid)
        if cols.has('kind'):
            raw_kind = cols.get(row, 'kind')
            change['kind'] = KIND.get(ca.norm(raw_kind))
            if change['kind'] is None:
                report.add(ca.ERROR, 'unknown-kind',
                           'Kind %r is not one of pco, cor, co, ccd, asi.' % raw_kind, ref=cid)
        for field in ('amount', 'time_days'):
            try:
                change[field] = ca.parse_decimal(cols.get(row, field), decimal_comma)
            except ValueError:
                report.add(ca.ERROR, 'unreadable-' + field.replace('_', '-'),
                           '%s %r is not a number.' % (field, cols.get(row, field)), ref=cid)
        dates = {}
        for field in ('date', 'approved_date', 'paid_date'):
            try:
                dates[field] = ca.parse_date(cols.get(row, field), day_first)
            except ValueError as error:
                dates[field] = None
                report.add(ca.ERROR, 'unreadable-date', '%s: %s.' % (field, error), ref=cid)
        change['dates'] = dates
        _lifecycle(change, cols, row, report)
    report.ran('register identity, status and kind vocabulary')
    report.ran('approval evidence for approved, certified and paid changes')
    report.ran('instrument rules for ASI, CCD and Change Order')
    _totals(changes, cols, report)
    return changes


def _lifecycle(change, cols, row, report):
    cid, status, kind = change['id'], change['status'], change['kind']
    amount, days = change['amount'], change['time_days']
    if kind == 'asi':
        if (amount is not None and amount != 0) or (days is not None and days != 0):
            report.add(ca.ERROR, 'asi-with-cost-or-time',
                       'An ASI records a minor change with no cost or time impact, but this row carries '
                       'amount %s and %s day(s). It needs a proposal and a Change Order or a Construction '
                       'Change Directive, not an ASI.'
                       % (ca.money(amount) if amount is not None else 'blank',
                          ca.money(days) if days is not None else 'blank'), ref=cid)
        if status in ('certified', 'paid') or change['certified_in']:
            report.add(ca.ERROR, 'asi-billed', 'An ASI has no cost and cannot be certified or paid.', ref=cid,
                       hard_flag=True)
    if status in APPROVED:
        missing = [f for f in ('approved_by', 'approved_date', 'approval_source') if not cols.get(row, f)]
        if missing:
            report.add(ca.ERROR, 'approval-evidence-missing',
                       'Status is %s but %s %s blank. Without the approver, the date and the signed '
                       'source, the change is not treated as approved.'
                       % (status, ', '.join(missing), 'is' if len(missing) == 1 else 'are'), ref=cid)
            change['approval_complete'] = False
        else:
            change['approval_complete'] = change['dates']['approved_date'] is not None
        if kind != 'asi' and cols.has('amount') and amount is None:
            report.add(ca.ERROR, 'approved-without-amount',
                       'Status is %s but the amount is blank. Blank is unknown, not zero.' % status, ref=cid)
        if kind in ('pco', 'cor'):
            report.add(ca.WARNING, 'approved-proposal-not-converted',
                       'Status is %s but the kind is still %s. An approved proposal changes the contract '
                       'only through a signed Change Order; record its number and kind.' % (status, kind),
                       ref=cid)
        raised, approved = change['dates']['date'], change['dates']['approved_date']
        if raised and approved and approved < raised:
            report.add(ca.ERROR, 'approved-before-raised',
                       'Approval date %s is before the date the change was raised (%s).' % (approved, raised),
                       ref=cid)
    else:
        change['approval_complete'] = False
        if status is not None and (change['certified_in'] or cols.get(row, 'paid_date')):
            report.add(ca.ERROR, 'unapproved-change-billed',
                       'Status is %s but the row records a certificate or a payment. A change with no '
                       'recorded approval must not be certified or paid.' % status, ref=cid, hard_flag=True)
    if status in ('certified', 'paid') and cols.has('certified_in') and not change['certified_in']:
        report.add(ca.ERROR, 'certificate-reference-missing',
                   'Status is %s but certified_in does not name the certificate.' % status, ref=cid)
    if status == 'paid' and cols.has('paid_date') and not cols.get(row, 'paid_date'):
        report.add(ca.ERROR, 'paid-date-missing', 'Status is paid but paid_date is blank.', ref=cid)
    if amount is not None and amount != 0 and cols.has('currency') and not change['currency']:
        report.add(ca.ERROR, 'currency-missing', 'An amount is recorded without a currency.', ref=cid)


def in_contract(change):
    """True when the change adjusts the contract sum: a Change Order with complete approval evidence."""
    return (change['status'] in APPROVED and change.get('approval_complete')
            and change['kind'] in ('co', None) and change['amount'] is not None)


def _totals(changes, cols, report):
    if not cols.has('amount'):
        report.skipped('register totals', 'the register has no amount column')
        return
    totals = {}
    for change in changes.values():
        if change['amount'] is None or change['kind'] == 'asi':
            continue
        bucket = totals.setdefault(change['currency'] or 'unstated currency',
                                   {'approved_change_orders': Decimal(0), 'directed_not_yet_change_orders': Decimal(0),
                                    'pending': Decimal(0), 'approved_time_days': Decimal(0)})
        if in_contract(change):
            bucket['approved_change_orders'] += change['amount']
            bucket['approved_time_days'] += change['time_days'] or Decimal(0)
        elif change['kind'] == 'ccd' and change['status'] in APPROVED and change.get('approval_complete'):
            bucket['directed_not_yet_change_orders'] += change['amount']
        elif change['status'] in OPEN:
            bucket['pending'] += change['amount']
    report.figures['register_totals'] = {
        currency: {key: ca.money(value) for key, value in bucket.items()} for currency, bucket in sorted(totals.items())}
    report.ran('register totals by currency')


def check_quote(path, report, changes=None, decimal_comma=False):
    """Recompute a contractor quote from its own line items, markups and tax."""
    quote = ca.read_json(path)
    if not isinstance(quote, dict) or not isinstance(quote.get('lines'), list) or not quote['lines']:
        raise ca.InputError('%s needs a "lines" list with at least one line item' % path)
    ref = str(quote.get('ref') or Path(path).name)

    def number(value, what):
        try:
            return ca.parse_decimal(value, decimal_comma)
        except ValueError:
            raise ca.InputError('%s: %s %r is not a number' % (path, what, value))

    try:
        unit = Decimal(str(quote.get('rounding') or '0.01'))  # always written with a decimal point
    except ArithmeticError:
        raise ca.InputError('%s: rounding %r is not a number' % (path, quote.get('rounding')))
    if unit <= 0:
        raise ca.InputError('%s: rounding must be positive' % path)
    rates = {ca.norm(r.get('key', '')): r for r in quote.get('contract_rates', []) if isinstance(r, dict)}
    subtotal = Decimal(0)
    for index, line in enumerate(quote['lines'], start=1):
        label = '%s line %d' % (ref, index)
        qty, rate, amount = (number(line.get(k), k) for k in ('qty', 'rate', 'amount'))
        if amount is None and (qty is None or rate is None):
            report.add(ca.ERROR, 'quote-line-incomplete',
                       'The line has no amount and no quantity and rate to compute one.', ref=label)
            continue
        if qty is not None and rate is not None:
            computed = ca.quantize(qty * rate, unit)
            if amount is None:
                amount = computed
            elif abs(computed - amount) > unit / 2:
                report.add(ca.ERROR, 'quote-line-arithmetic',
                           '%s × %s = %s, but the quote states %s (difference %s).'
                           % (ca.money(qty), ca.money(rate), ca.money(computed), ca.money(amount),
                              ca.money(amount - computed)), ref=label)
        else:
            report.add(ca.WARNING, 'quote-lump-sum-line',
                       'The line is a lump sum with no quantity and unit rate, so it cannot be checked '
                       'against a rate. Ask for the breakdown.', ref=label)
        if ca.norm(line.get('type', '')) in ('deduct', 'credit', 'omit', 'omission') and amount > 0:
            report.add(ca.ERROR, 'quote-credit-sign',
                       'The line is marked as a credit or deduct but its amount %s is positive.'
                       % ca.money(amount), ref=label)
        key = ca.norm(line.get('rate_key', ''))
        if key:
            agreed = rates.get(key)
            if agreed is None:
                report.add(ca.WARNING, 'quote-rate-not-in-contract',
                           'Rate key %r has no agreed contract rate to compare.' % line.get('rate_key'), ref=label)
            elif rate is not None:
                agreed_rate = number(agreed.get('rate'), 'contract rate')
                if agreed_rate is not None and rate != agreed_rate:
                    report.add(ca.ERROR, 'quote-rate-differs-from-contract',
                               'Unit rate %s differs from the agreed contract rate %s for %r.'
                               % (ca.money(rate), ca.money(agreed_rate), line.get('rate_key')), ref=label)
                if agreed.get('unit') and line.get('unit') and ca.norm(agreed['unit']) != ca.norm(line['unit']):
                    report.add(ca.ERROR, 'quote-unit-differs-from-contract',
                               'Unit %r differs from the contract unit %r.' % (line['unit'], agreed['unit']), ref=label)
        subtotal += amount
    report.ran('quote line arithmetic and credit signs (' + ref + ')')
    if quote.get('contract_rates'):
        report.ran('quote unit rates against agreed contract rates (' + ref + ')')
    else:
        report.skipped('quote unit rates against agreed contract rates (' + ref + ')', 'no contract rates were supplied')
    stated = quote.get('stated') or {}
    _compare(report, ref, 'quote-subtotal', 'Line items add up to', subtotal, number(stated.get('subtotal'), 'subtotal'), unit)
    running = subtotal
    for markup in quote.get('markups') or []:
        label = str(markup.get('label') or 'markup')
        base_name = ca.norm(markup.get('base', 'subtotal'))
        if base_name not in QUOTE_BASES:
            raise ca.InputError('%s: markup base must be "subtotal" or "running"' % path)
        base = subtotal if base_name == 'subtotal' else running
        rate = number(markup.get('rate_percent'), 'markup rate')
        stated_amount = number(markup.get('amount'), 'markup amount')
        if rate is None:
            if stated_amount is None:
                raise ca.InputError('%s: markup %r has neither a rate nor an amount' % (path, label))
            report.add(ca.WARNING, 'quote-markup-rate-not-stated',
                       '%s is a stated amount with no rate, so it cannot be recomputed.' % label, ref=ref)
            amount = stated_amount
        else:
            amount = ca.quantize(base * rate / 100, unit)
            cap = number(markup.get('max_rate_percent'), 'markup cap')
            if cap is not None and rate > cap:
                report.add(ca.ERROR, 'quote-markup-above-contract',
                           '%s is %s%%, above the %s%% the contract allows.' % (label, ca.money(rate), ca.money(cap)), ref=ref)
            if stated_amount is not None and abs(stated_amount - amount) > unit / 2:
                report.add(ca.ERROR, 'quote-markup-arithmetic',
                           '%s: %s%% of %s = %s, but the quote states %s (difference %s).'
                           % (label, ca.money(rate), ca.money(base), ca.money(amount), ca.money(stated_amount),
                              ca.money(stated_amount - amount)), ref=ref)
            if base < 0 and (stated_amount if stated_amount is not None else amount) > 0:
                report.add(ca.ERROR, 'quote-markup-on-credit-sign',
                           '%s is added as a positive amount to a net credit, which reduces the credit.' % label, ref=ref)
            elif base < 0:
                report.add(ca.WARNING, 'quote-markup-on-credit',
                           '%s is applied to a net credit. Check what the contract says about markup on deducts.' % label,
                           ref=ref)
        running += amount
    tax = quote.get('tax')
    tax_amount = Decimal(0)
    if tax:
        rate = number(tax.get('rate_percent'), 'tax rate')
        stated_tax = number(tax.get('amount'), 'tax amount')
        base_name = ca.norm(tax.get('base', 'running'))
        if base_name not in QUOTE_BASES:
            raise ca.InputError('%s: tax base must be "subtotal" or "running"' % path)
        tax_base = number(tax.get('taxable_amount'), 'taxable amount')
        if tax_base is None:
            tax_base = subtotal if base_name == 'subtotal' else running
        if rate is None:
            tax_amount = stated_tax or Decimal(0)
            report.skipped('quote tax (' + ref + ')', 'no tax rate was supplied')
        else:
            tax_amount = ca.quantize(tax_base * rate / 100, unit)
            _compare(report, ref, 'quote-tax', '%s%% tax on %s is' % (ca.money(rate), ca.money(tax_base)), tax_amount, stated_tax, unit)
            report.ran('quote tax (' + ref + ')')
    total = running + tax_amount
    stated_total = number(stated.get('total'), 'total')
    _compare(report, ref, 'quote-total', 'Lines, markups and tax add up to', total, stated_total, unit)
    if stated_total is None:
        report.skipped('quote stated total (' + ref + ')', 'the quote file states no total to compare')
    report.ran('quote markups and total (' + ref + ')')
    report.figures.setdefault('quotes', {})[ref] = {
        'subtotal': ca.money(subtotal), 'markups': ca.money(running - subtotal), 'tax': ca.money(tax_amount),
        'total': ca.money(total), 'currency': str(quote.get('currency') or '')}
    if changes is not None:
        change = changes.get(str(quote.get('change_id') or ref).lower())
        if change is None:
            report.add(ca.WARNING, 'quote-not-in-register', 'The quote has no row in the change register.', ref=ref)
        else:
            if change['amount'] is not None and abs(change['amount'] - total) > unit / 2:
                report.add(ca.ERROR, 'quote-differs-from-register',
                           'The recomputed quote total %s differs from the register amount %s.'
                           % (ca.money(total), ca.money(change['amount'])), ref=change['id'])
            if quote.get('currency') and change['currency'] and ca.norm(quote['currency']) != ca.norm(change['currency']):
                report.add(ca.ERROR, 'quote-currency-differs-from-register',
                           'Quote currency %s differs from the register currency %s.'
                           % (quote['currency'], change['currency']), ref=change['id'])
            report.ran('quote total against the register (' + ref + ')')


def _compare(report, ref, code, what, computed, stated, unit):
    if stated is not None and abs(stated - computed) > unit / 2:
        report.add(ca.ERROR, code + '-arithmetic', '%s %s, but the quote states %s (difference %s).'
                   % (what, ca.money(computed), ca.money(stated), ca.money(stated - computed)), ref=ref)


BILLED_ALIASES = {
    'change_id': ['id', 'change', 'ref', 'co no', 'change no', 'change order', 'number', 'no'],
    'amount_to_date': ['to date', 'total to date', 'billed to date', 'claimed to date', 'total completed', 'total'],
    'amount_this_period': ['this period', 'current', 'amount', 'claimed', 'this claim'],
}


def check_billed(path, changes, report, decimal_comma=False):
    """Hard-flag every change on a contractor bill or certificate that has no recorded approval."""
    header, rows = ca.read_csv(path)
    cols = ca.Columns(header, BILLED_ALIASES, str(path))
    if not cols.has('change_id'):
        raise ca.InputError('%s has no column naming the change' % path)
    for row in rows:
        cid = cols.get(row, 'change_id')
        if not cid:
            continue
        amounts = {}
        for field in ('amount_to_date', 'amount_this_period'):
            try:
                amounts[field] = ca.parse_decimal(cols.get(row, field), decimal_comma)
            except ValueError:
                raise ca.InputError('%s line %d: %s is not a number' % (path, row['__line__'], field))
        billed = amounts['amount_to_date'] if amounts['amount_to_date'] is not None else amounts['amount_this_period']
        change = changes.get(cid.lower()) or next(
            (c for c in changes.values() if c['contractor_ref'] and c['contractor_ref'].lower() == cid.lower()), None)
        if change is None:
            report.add(ca.ERROR, 'billed-change-not-in-register',
                       'The contractor bills change %s, which has no row in the change register.' % cid,
                       ref=cid, hard_flag=True)
            continue
        if change['kind'] == 'ccd' and change['status'] in APPROVED and change.get('approval_complete'):
            report.add(ca.WARNING, 'directive-billed',
                       'A signed Construction Change Directive is billed before it became a Change Order. '
                       'Certify only the amount that is not in dispute under the contract.', ref=change['id'])
        elif not in_contract(change):
            why = ('its approval evidence is incomplete' if change['status'] in APPROVED
                   else 'its status is ' + str(change['status'] or 'unknown'))
            if change['kind'] not in ('co', None) and change['status'] in APPROVED and change.get('approval_complete'):
                why = 'it is recorded as %s, not as a signed Change Order' % change['kind']
            report.add(ca.ERROR, 'unapproved-change-billed',
                       'The contractor bills change %s%s, but %s. Do not certify it.'
                       % (change['id'], ' for ' + ca.money(billed) if billed is not None else '', why),
                       ref=change['id'], hard_flag=True)
            continue
        approved = change['amount']
        if approved is None:
            continue
        # Billing follows the sign of the approved amount: a credit is billed as a negative amount.
        wrong = [(what.replace('_', ' '), amount) for what, amount in sorted(amounts.items())
                 if amount is not None and amount != 0 and approved != 0 and (amount > 0) != (approved > 0)]
        if wrong:
            credit = approved < 0
            report.add(ca.ERROR, 'billed-sign-differs-from-approved',
                       'The approved amount %s is %s, but %s. %s'
                       % (ca.money(approved), 'a credit or deduct' if credit else 'an addition',
                          ' and '.join('%s is %s' % (what, ca.money(amount)) for what, amount in wrong),
                          'The credit is billed as an addition. Do not certify it.' if credit
                          else 'A negative amount is billed against an addition. Ask why.'),
                       ref=change['id'], hard_flag=credit)
        elif billed is not None and abs(billed) > abs(approved):
            report.add(ca.ERROR, 'billed-exceeds-approved',
                       'Billed to date %s is more than the approved amount %s.'
                       % (ca.money(billed), ca.money(approved)), ref=change['id'])
    report.ran('changes on the contractor bill against recorded approvals')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--register', help='change register CSV (CHANGES.csv or an export of the project register)')
    parser.add_argument('--quote', action='append', default=[], help='contractor quote JSON; repeatable')
    parser.add_argument('--billed', help='CSV of the changes claimed on a contractor bill or certificate')
    parser.add_argument('--decimal-comma', action='store_true', help='numbers are written 1.234,56')
    order = parser.add_mutually_exclusive_group()
    order.add_argument('--day-first', dest='day_first', action='store_const', const=True, default=None)
    order.add_argument('--month-first', dest='day_first', action='store_const', const=False)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    if not args.register and not args.quote:
        parser.error('give --register, --quote or both')
    if args.billed and not args.register:
        parser.error('--billed needs --register')
    report = ca.Report('change_orders')
    changes = None
    if args.register:
        changes = load_register(args.register, report, args.decimal_comma, args.day_first)
    else:
        report.skipped('register lifecycle and approval evidence', 'no register was supplied')
    for quote in args.quote:
        check_quote(quote, report, changes, args.decimal_comma)
    if not args.quote:
        report.skipped('quote arithmetic', 'no quote was supplied')
    if args.billed:
        check_billed(args.billed, changes, report, args.decimal_comma)
    else:
        report.skipped('changes on the contractor bill against recorded approvals', 'no bill or certificate lines were supplied')
    return report.emit(args.json)


if __name__ == '__main__':
    sys.exit(ca.run(main))
