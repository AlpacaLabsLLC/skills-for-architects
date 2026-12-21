"""Checks for the Construction Administration checkers on synthetic fixtures.

Covers tools/validators/change_orders.py, payment_certificate.py, schedule_audit.py and
rfi_submittal_log.py. Every fixture is invented; see tests/fixtures/construction-administration/README.md.
"""
import csv
import importlib.util
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'tools/validators'
FIXTURES = ROOT / 'tests/fixtures/construction-administration'

_spec = importlib.util.spec_from_file_location('as_ca_common', TOOLS / 'ca_common.py')
ca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ca)


def run(tool, *args):
    """Run a checker isolated (-I), as the skills instruct, and return (exit code, parsed JSON or text)."""
    done = subprocess.run([sys.executable, '-I', str(TOOLS / tool), *map(str, args), '--json'],
                          capture_output=True, text=True, encoding='utf-8')
    if done.returncode == 2:
        return 2, done.stderr
    return done.returncode, json.loads(done.stdout)


def codes(result, hard=None):
    return [f['code'] for f in result['findings'] if hard is None or bool(f.get('hard_flag')) == hard]


def refs(result, code):
    return [f['ref'] for f in result['findings'] if f['code'] == code]


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        shutil.copytree(FIXTURES, self.tmp / 'f')
        self.f = self.tmp / 'f'

    def rows(self, relative):
        with open(self.f / relative, newline='', encoding='utf-8') as handle:
            return list(csv.DictReader(handle))

    def save(self, relative, rows, eol='\n'):
        buffer = io.StringIO(newline='')
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), lineterminator=eol)
        writer.writeheader()
        writer.writerows(rows)
        (self.f / relative).write_bytes(buffer.getvalue().encode('utf-8'))

    def edit(self, relative, key, **changes):
        rows = self.rows(relative)
        first = list(rows[0])[0]
        hit = [r for r in rows if r[first] == key]
        self.assertEqual(len(hit), 1, key)
        for name, value in changes.items():
            self.assertIn(name, hit[0])
            hit[0][name] = value
        self.save(relative, rows)

    def append(self, relative, **values):
        rows = self.rows(relative)
        rows.append({name: values.get(name, '') for name in rows[0]})
        self.save(relative, rows)

    def json(self, relative):
        return json.loads((self.f / relative).read_text(encoding='utf-8'))

    def save_json(self, relative, data):
        (self.f / relative).write_text(json.dumps(data, indent=2), encoding='utf-8')


class CommonParsing(unittest.TestCase):
    def test_money_is_exact_decimal_in_both_conventions(self):
        self.assertEqual(ca.parse_decimal('1,234.56'), Decimal('1234.56'))
        self.assertEqual(ca.parse_decimal('(3,200.00)'), Decimal('-3200.00'))
        self.assertEqual(ca.parse_decimal('-$5'), Decimal('-5'))
        self.assertEqual(ca.parse_decimal('$-5'), Decimal('-5'))
        self.assertEqual(ca.parse_decimal('USD 1 200.50'), Decimal('1200.50'))
        self.assertEqual(ca.parse_decimal('12.5%'), Decimal('12.5'))
        self.assertEqual(ca.parse_decimal('1.234,56', decimal_comma=True), Decimal('1234.56'))
        self.assertEqual(ca.parse_decimal('€ 3,50', decimal_comma=True), Decimal('3.50'))
        self.assertEqual(ca.parse_decimal('0.1') + ca.parse_decimal('0.2'), Decimal('0.3'))

    def test_blank_is_unknown_not_zero(self):
        for blank in ('', '  ', None, '-', '—'):
            self.assertIsNone(ca.parse_decimal(blank))

    def test_wrong_convention_is_refused_not_misread(self):
        for text, comma in (('1.234,56', False), ('1,234.56', True), ('1,2,3', False), ('abc', False), ('12..5', False)):
            with self.subTest(text=text), self.assertRaises(ValueError):
                ca.parse_decimal(text, decimal_comma=comma)

    def test_dates(self):
        import datetime
        day = datetime.date(2026, 1, 5)
        for text in ('2026-01-05', '2026-01-05T08:00:00', '2026-01-05 08:00', '05-Jan-26', '05-Jan-26 A', '5 January 2026',
                     'Jan 5, 2026', 'Mon 1/5/26'):
            with self.subTest(text=text):
                self.assertEqual(ca.parse_date(text, day_first=False), day)
        self.assertEqual(ca.parse_date('05/01/2026', day_first=True), day)
        self.assertEqual(ca.parse_date('13/01/2026'), datetime.date(2026, 1, 13))
        self.assertIsNone(ca.parse_date(''))
        with self.assertRaises(ValueError):
            ca.parse_date('03/04/2026')
        with self.assertRaises(ValueError):
            ca.parse_date('2026-02-30')

    def test_working_days_skip_weekends_and_holidays(self):
        import datetime
        friday = datetime.date(2026, 5, 29)
        self.assertEqual(ca.add_days(friday, 1, working=True), datetime.date(2026, 6, 1))
        self.assertEqual(ca.add_days(friday, 1, working=True, holidays={datetime.date(2026, 6, 1)}), datetime.date(2026, 6, 2))
        self.assertEqual(ca.add_days(friday, 10), datetime.date(2026, 6, 8))

    def test_ambiguous_columns_stop_the_check(self):
        with self.assertRaises(ca.InputError):
            ca.Columns(['Amount', 'Value'], {'amount': ['value']}, 'register')


class ChangeOrders(Case):
    REG = 'changes/CHANGES.csv'

    def check(self, *extra):
        return run('change_orders.py', '--register', self.f / self.REG, *extra)

    def test_clean_register_quote_and_bill(self):
        rc, out = self.check('--quote', self.f / 'changes/quote-pco-003.json', '--billed', self.f / 'changes/billed.csv')
        self.assertEqual((rc, out['findings'], out['not_checked']), (0, [], []))
        self.assertEqual(out['figures']['register_totals']['USD'],
                         {'approved_change_orders': '15250.00', 'directed_not_yet_change_orders': '12000.00',
                          'pending': '7584.19', 'approved_time_days': '5'})
        self.assertEqual(out['figures']['quotes']['PCO-003']['total'], '7584.19')

    def test_approval_needs_approver_date_and_source(self):
        for field in ('approved_by', 'approved_date', 'approval_source'):
            with self.subTest(field=field):
                self.setUp()
                self.edit(self.REG, 'CO-001', **{field: ''})
                rc, out = self.check()
                self.assertEqual(rc, 1)
                self.assertEqual(refs(out, 'approval-evidence-missing'), ['CO-001'])
                # Without complete evidence the amount leaves the approved total.
                self.assertEqual(out['figures']['register_totals']['USD']['approved_change_orders'], '-3200.00')

    def test_lifecycle_states(self):
        self.edit(self.REG, 'PCO-003', status='Under Review')
        self.edit(self.REG, 'CO-001', status='certified', certified_in='Certificate 4')
        self.edit(self.REG, 'CO-002', status='paid', certified_in='Certificate 4', paid_date='2026-06-20')
        rc, out = self.check()
        self.assertEqual((rc, out['findings']), (0, []))
        self.edit(self.REG, 'CO-001', certified_in='')
        self.edit(self.REG, 'CO-002', paid_date='')
        self.edit(self.REG, 'PCO-006', status='maybe')
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertEqual(sorted(codes(out)), ['certificate-reference-missing', 'paid-date-missing', 'unknown-status'])

    def test_unapproved_change_with_certificate_is_a_hard_flag(self):
        self.edit(self.REG, 'PCO-003', certified_in='Certificate 4')
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertEqual(codes(out, hard=True), ['unapproved-change-billed'])

    def test_asi_cannot_carry_cost_or_time(self):
        self.edit(self.REG, 'ASI-004', amount='950.00', currency='USD')
        rc, out = self.check()
        self.assertEqual((rc, refs(out, 'asi-with-cost-or-time')), (1, ['ASI-004']))
        self.edit(self.REG, 'ASI-004', amount='', currency='', time_days='2')
        self.assertEqual(refs(self.check()[1], 'asi-with-cost-or-time'), ['ASI-004'])

    def test_directive_is_not_in_the_contract_sum_and_billing_it_warns(self):
        self.append('changes/billed.csv', change_id='CCD-005', amount_this_period='4000.00', amount_to_date='4000.00')
        rc, out = self.check('--billed', self.f / 'changes/billed.csv')
        self.assertEqual((rc, codes(out)), (0, ['directive-billed']))
        self.assertEqual(out['figures']['register_totals']['USD']['approved_change_orders'], '15250.00')

    def test_billed_unapproved_missing_or_excess_change(self):
        for cid, amount, code, hard in (('PCO-003', '7584.19', 'unapproved-change-billed', True),
                                        ('PCO-006', '4100.00', 'unapproved-change-billed', True),
                                        ('COR-014', '100.00', 'unapproved-change-billed', True),  # contractor's own number
                                        ('CO-099', '100.00', 'billed-change-not-in-register', True),
                                        ('ASI-004', '100.00', 'unapproved-change-billed', True),
                                        ('CO-001', '20000.00', 'billed-exceeds-approved', False)):
            with self.subTest(cid=cid):
                self.setUp()
                rows = [r for r in self.rows('changes/billed.csv') if r['change_id'] != cid]
                rows.append({'change_id': cid, 'amount_this_period': amount, 'amount_to_date': amount})
                self.save('changes/billed.csv', rows)
                rc, out = self.check('--billed', self.f / 'changes/billed.csv')
                self.assertEqual(rc, 1)
                self.assertEqual(codes(out), [code])
                self.assertEqual(bool(out['findings'][0].get('hard_flag')), hard)
                self.assertEqual(out['hard_flags'], 1 if hard else 0)

    def test_approved_change_with_incomplete_evidence_is_flagged_when_billed(self):
        self.edit(self.REG, 'CO-001', approval_source='')
        rc, out = self.check('--billed', self.f / 'changes/billed.csv')
        self.assertEqual(rc, 1)
        self.assertEqual(codes(out, hard=True), ['unapproved-change-billed'])

    def quote(self, mutate):
        data = self.json('changes/quote-pco-003.json')
        mutate(data)
        self.save_json('changes/quote-pco-003.json', data)
        return self.check('--quote', self.f / 'changes/quote-pco-003.json')

    def test_quote_arithmetic_errors(self):
        cases = {
            'quote-line-arithmetic': lambda q: q['lines'][1].update(amount='1630.00'),
            'quote-subtotal-arithmetic': lambda q: q['stated'].update(subtotal='6180.00'),
            'quote-markup-arithmetic': lambda q: q['markups'][0].update(amount='680.00'),
            'quote-tax-arithmetic': lambda q: q['tax'].update(amount='600.00'),
            'quote-total-arithmetic': lambda q: q['stated'].update(total='7684.19'),
            'quote-credit-sign': lambda q: q['lines'][3].update(rate='6.50', amount='390.00'),
            'quote-rate-differs-from-contract': lambda q: q['lines'][0].update(rate='95.00', amount='2280.00'),
            'quote-markup-above-contract': lambda q: q['markups'][0].update(rate_percent='15', amount='912.00'),
        }
        for code, mutate in cases.items():
            with self.subTest(code=code):
                self.setUp()
                rc, out = self.quote(mutate)
                self.assertEqual(rc, 1)
                self.assertIn(code, codes(out))

    def test_quote_markup_compounding_and_register_amount(self):
        # Profit on the subtotal only instead of on subtotal + overhead: 5% of 6,080.00 = 304.00.
        rc, out = self.quote(lambda q: q['markups'][1].update(base='subtotal', amount='304.00'))
        self.assertEqual(rc, 1)
        self.assertEqual(out['figures']['quotes']['PCO-003']['total'], '7551.36')
        self.assertEqual(sorted(codes(out)), ['quote-differs-from-register', 'quote-tax-arithmetic', 'quote-total-arithmetic'])

    def test_quote_lump_sum_and_net_credit_markup(self):
        def credit(q):
            q['lines'] = [{'description': 'Omit canopy lighting', 'type': 'deduct', 'amount': '-3000.00'}]
            q['markups'] = [{'label': 'Overhead', 'rate_percent': '10', 'base': 'subtotal', 'amount': '300.00'}]
            q['tax'], q['stated'], q['ref'] = None, {'subtotal': '-3000.00', 'total': '-2700.00'}, 'COR-099'
        rc, out = self.quote(credit)
        self.assertEqual(rc, 1)
        self.assertIn('quote-lump-sum-line', codes(out))
        self.assertIn('quote-markup-on-credit-sign', codes(out))
        self.assertIn('quote-not-in-register', codes(out))

    def test_quote_alone_reports_what_was_not_checked(self):
        rc, out = run('change_orders.py', '--quote', self.f / 'changes/quote-pco-003.json')
        self.assertEqual(rc, 0)
        self.assertIn('register lifecycle and approval evidence', [n['check'] for n in out['not_checked']])

    def test_existing_register_layout_is_read_by_column_name(self):
        rows = [{'Change No': r['id'], 'Title': r['description'], 'State': r['status'], 'Type': r['kind'], 'CCY': r['currency'],
                 'Value': r['amount'], 'Approver': r['approved_by'], 'Date Approved': r['approved_date'],
                 'Approval Document': r['approval_source']} for r in self.rows(self.REG)]
        self.save(self.REG, rows, eol='\r\n')
        rc, out = self.check('--billed', self.f / 'changes/billed.csv')
        self.assertEqual((rc, out['findings']), (0, []))
        self.assertEqual(out['figures']['register_totals']['USD']['approved_change_orders'], '15250.00')
        self.assertTrue(any('time_days' in n['check'] for n in out['not_checked']))

    def test_basic_seven_column_register_has_no_amounts_to_total(self):
        self.save(self.REG, [{k: r[k] for k in ('id', 'description', 'status', 'source', 'document_ids', 'date', 'notes')}
                             for r in self.rows(self.REG)])
        rc, out = self.check()
        self.assertEqual(rc, 1)  # approved rows without approval evidence columns
        self.assertNotIn('register_totals', out['figures'])
        self.assertIn('register totals', [n['check'] for n in out['not_checked']])

    def test_unreadable_input_exits_2(self):
        self.edit(self.REG, 'CO-001', amount='eighteen thousand')
        rc, out = self.check()
        self.assertEqual((rc, refs(out, 'unreadable-amount')), (1, ['CO-001']))
        (self.f / self.REG).write_text('description,notes\nno id column,\n', encoding='utf-8')
        self.assertEqual(self.check()[0], 2)
        self.assertEqual(run('change_orders.py', '--register', self.f / 'missing.csv')[0], 2)

    def test_duplicate_id(self):
        self.append(self.REG, id='co-001', status='proposed', kind='pco')
        self.assertEqual(refs(self.check()[1], 'duplicate-id'), ['co-001'])


class PaymentCertificate(Case):
    def check(self, *extra, lines=True, sov=True, prior=True, changes=True, today='2026-06-08'):
        args = ['--application', self.f / 'payment/application-04.json', '--today', today]
        if lines:
            args += ['--lines', self.f / 'payment/lines-04.csv']
        if sov:
            args += ['--sov', self.f / 'payment/sov.csv']
        if prior:
            args += ['--prior', self.f / 'payment/application-03.json']
        if changes:
            args += ['--changes', self.f / 'changes/CHANGES.csv']
        return run('payment_certificate.py', *args, *extra)

    def line(self, item, **changes):
        self.edit('payment/lines-04.csv', item, **changes)

    def stated(self, **changes):
        data = self.json('payment/application-04.json')
        for key, value in changes.items():
            section, _, name = key.partition('__')
            data[section][name] = value
        self.save_json('payment/application-04.json', data)

    def test_clean_application_reproduces_every_figure(self):
        rc, out = self.check()
        self.assertEqual((rc, out['findings'], out['not_checked']), (0, [], []))
        self.assertEqual(out['figures']['certificate'], {
            'currency': 'USD', 'revised_contract_sum': '1265250.00', 'total_completed_and_stored': '679025.00',
            'retainage_held': '67902.50', 'earned_less_retainage': '611122.50', 'previous_certificates': '432000.00',
            'current_payment_due': '179122.50', 'balance_to_finish_including_retainage': '654127.50',
            'percent_complete': '53.67', 'pending_and_directed_changes': '19584.19',
            'forecast_final_contract_sum': '1284834.19'})

    def test_first_and_prior_application_is_clean(self):
        rc, out = run('payment_certificate.py', '--application', self.f / 'payment/application-03.json',
                      '--sov', self.f / 'payment/sov.csv', '--today', '2026-05-08')
        self.assertEqual((rc, out['findings']), (0, []))
        self.assertEqual(out['figures']['certificate']['current_payment_due'], '193050.00')

    def test_missing_inputs_are_not_checked_never_passed(self):
        rc, out = self.check(sov=False, prior=False, changes=False)
        self.assertEqual(rc, 0)
        skipped = {n['check'] for n in out['not_checked']}
        self.assertTrue({'application lines against the contract Schedule of Values',
                         'changes in the claim against recorded approvals',
                         'previous amounts against the prior certificate', 'cost forecast'} <= skipped)
        reason = next(n['reason'] for n in out['not_checked'] if n['check'].startswith('changes in the claim'))
        self.assertIn('2 claimed change line(s) were not verified', reason)
        self.assertEqual(out['result'], 'no-errors-in-checked-scope')

    def test_contract_sum_arithmetic(self):
        self.stated(contract__revised_sum='1270250.00')
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertIn('contract-sum-arithmetic', codes(out))
        self.assertIn('scheduled-values-differ-from-contract', codes(out))

    def test_approved_changes_must_match_the_register(self):
        self.edit('changes/CHANGES.csv', 'CO-002', status='under-review', approved_by='', approved_date='', approval_source='')
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertIn('approved-changes-differ-from-register', codes(out))
        self.assertEqual(refs(out, 'unapproved-change-in-claim'), ['10'])
        self.assertEqual(out['hard_flags'], 1)

    def test_unapproved_change_slipped_into_the_claim(self):
        rows = self.rows('payment/lines-04.csv')
        slipped = dict(rows[0])
        slipped.update({'Item No': '11', 'Description of Work': 'Reception desk blocking', 'Scheduled Value': '7,584.19',
                        'From Previous Application': '0.00', 'This Period': '7,584.19', 'Materials Presently Stored': '0.00',
                        'Total Completed and Stored to Date': '7,584.19', '%': '100', 'Balance to Finish': '0.00',
                        'Change Order': 'PCO-003'})
        self.save('payment/lines-04.csv', rows + [slipped])
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertEqual(refs(out, 'unapproved-change-in-claim'), ['11'])
        self.assertTrue(all(f.get('hard_flag') for f in out['findings'] if f['code'] == 'unapproved-change-in-claim'))
        # The same line with no change reference is caught against the contract Schedule of Values.
        slipped['Change Order'] = ''
        self.save('payment/lines-04.csv', rows + [slipped])
        rc, out = self.check()
        self.assertEqual(codes(out, hard=True), ['line-not-in-contract'])
        # A directive is not a Change Order either.
        slipped.update({'Change Order': 'CCD-005', 'Scheduled Value': '12,000.00', 'This Period': '12,000.00',
                        'Total Completed and Stored to Date': '12,000.00'})
        self.save('payment/lines-04.csv', rows + [slipped])
        self.assertEqual(codes(self.check()[1], hard=True), ['unapproved-change-in-claim'])

    def test_change_line_value_must_equal_the_approved_amount(self):
        self.line('9', **{'Scheduled Value': '19,450.00', 'Balance to Finish': '10,225.00', '%': '47'})
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertEqual(refs(out, 'change-line-value-differs'), ['9'])

    def test_overbilling_above_100_percent(self):
        self.line('2', **{'This Period': '9,000.00', 'Total Completed and Stored to Date': '189,000.00', '%': '105',
                          'Balance to Finish': '(9,000.00)'})
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertEqual(refs(out, 'line-overbilled'), ['2'])
        self.assertIn('105.00%', next(f['message'] for f in out['findings'] if f['code'] == 'line-overbilled'))

    def test_line_arithmetic(self):
        for code, change in (('line-total-arithmetic', {'Total Completed and Stored to Date': '264,500.00'}),
                             ('line-percent-arithmetic', {'%': '90'}),
                             ('line-balance-arithmetic', {'Balance to Finish': '56,500.00'})):
            with self.subTest(code=code):
                self.setUp()
                self.line('3', **change)
                rc, out = self.check()
                self.assertEqual(rc, 1)
                self.assertIn('3', refs(out, code))

    def test_previous_must_equal_the_prior_certificate(self):
        # Moving 10,000 from "this period" to "previous" keeps every total but rewrites history.
        self.line('3', **{'From Previous Application': '196,000.00', 'This Period': '67,500.00'})
        rc, out = self.check()
        self.assertEqual((rc, codes(out)), (1, ['previous-differs-from-prior-certificate']))
        self.assertEqual(refs(out, 'previous-differs-from-prior-certificate'), ['3'])

    def test_stored_material_carried_forward_either_way(self):
        # Stored material from certificate 3 is installed: it moves into previous work.
        self.line('6', **{'From Previous Application': '22,500.00', 'This Period': '22,500.00', 'Materials Presently Stored': '0.00'})
        rc, out = self.check()
        self.assertEqual((rc, out['findings']), (0, []))

    def test_prior_line_cannot_disappear(self):
        self.save('payment/lines-04.csv', [r for r in self.rows('payment/lines-04.csv') if r['Item No'] != '7'])
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertEqual(refs(out, 'prior-line-dropped'), ['7'])
        self.assertEqual(refs(out, 'contract-line-missing'), ['7'])

    def test_scheduled_value_cannot_move_between_lines(self):
        # Front-loading: value moved from closeout to general conditions, total unchanged.
        self.line('1', **{'Scheduled Value': '105,000.00', '%': '45', 'Balance to Finish': '57,500.00'})
        self.line('8', **{'Scheduled Value': '15,000.00', 'Balance to Finish': '15,000.00'})
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertEqual(refs(out, 'scheduled-value-changed'), ['1', '8'])
        self.assertNotIn('scheduled-values-differ-from-contract', codes(out))

    def test_totals_retainage_due_and_balance(self):
        for code, key, value in (('total-completed-arithmetic', 'stated__total_completed_and_stored', '689025.00'),
                                 ('retainage-arithmetic', 'stated__retainage', '33951.25'),
                                 ('earned-less-retainage-arithmetic', 'stated__earned_less_retainage', '621122.50'),
                                 ('previous-certificates-differ-from-prior', 'stated__previous_certificates', '422000.00'),
                                 ('current-payment-due-arithmetic', 'stated__current_payment_due', '189122.50'),
                                 ('balance-to-finish-arithmetic', 'stated__balance_to_finish', '644127.50')):
            with self.subTest(code=code):
                self.setUp()
                self.stated(**{key: value})
                rc, out = self.check()
                self.assertEqual(rc, 1)
                self.assertIn(code, codes(out))

    def test_retainage_rates_for_work_and_stored_material(self):
        # 10% on work, 0% on stored material: (679,025 − 29,000) × 10% = 65,002.50.
        self.stated(retainage__stored_percent='0', stated__retainage='65002.50', stated__earned_less_retainage='614022.50',
                    stated__current_payment_due='182022.50', stated__balance_to_finish='651227.50')
        rc, out = self.check()
        self.assertEqual((rc, out['findings']), (0, []))
        self.assertEqual(out['figures']['certificate']['retainage_held'], '65002.50')

    def test_no_retainage_rate_means_retainage_not_checked(self):
        data = self.json('payment/application-04.json')
        del data['retainage']
        self.save_json('payment/application-04.json', data)
        rc, out = self.check()
        self.assertEqual(rc, 0)
        self.assertIn('retainage from the stated rates', [n['check'] for n in out['not_checked']])

    def test_review_period(self):
        rc, out = self.check(today='2026-06-09')
        self.assertEqual((rc, out['findings']), (0, []))
        self.assertEqual(out['figures']['review']['respond_by'], '2026-06-09')
        rc, out = self.check(today='2026-06-12')
        self.assertEqual((rc, codes(out)), (0, ['review-period-passed']))
        self.assertIn('3 day(s) ago', out['findings'][0]['message'])

    def test_international_certificate_decimal_comma_retention_cap_and_vat(self):
        args = ('--application', self.f / 'payment/application-eur.json', '--decimal-comma', '--day-first', '--today', '2026-06-10')
        rc, out = run('payment_certificate.py', *args)
        self.assertEqual((rc, out['findings']), (0, []))
        figures = out['figures']['certificate']
        self.assertEqual((figures['currency'], figures['retainage_held'], figures['other_deductions'],
                          figures['current_payment_due'], figures['tax'], figures['gross_due']),
                         ('EUR', '11880.00', '5000.00', '47440.00', '9962.40', '57402.40'))
        self.assertEqual(out['figures']['review'], {'received': '2026-06-02', 'review_days': 14, 'respond_by': '2026-06-16',
                                                    'checked_on': '2026-06-10'})
        data = self.json('payment/application-eur.json')
        data['retainage']['cap_percent_of_contract'] = '2'  # cap: 2% of 480.000,00 = 9.600,00
        data['tax']['amount'] = '9.900,00'
        self.save_json('payment/application-eur.json', data)
        rc, out = run('payment_certificate.py', *args)
        self.assertEqual(rc, 1)
        self.assertEqual(out['figures']['certificate']['retainage_held'], '9600.00')
        self.assertIn('retainage-arithmetic', codes(out))
        self.assertIn('tax-arithmetic', codes(out))

    def test_wrong_number_convention_and_ambiguous_date_stop_the_check(self):
        rc, message = run('payment_certificate.py', '--application', self.f / 'payment/application-eur.json', '--today', '2026-06-10')
        self.assertEqual(rc, 2)
        self.assertIn('cannot check', message)
        rc, message = run('payment_certificate.py', '--application', self.f / 'payment/application-eur.json', '--decimal-comma',
                          '--today', '2026-06-10')
        self.assertEqual(rc, 2)
        self.assertIn('ambiguous date', message)


class ReviewRound1Payment(Case):
    """Regressions for the independent review of PR 234: billing sign, currency and retainage release."""

    def small(self, lines, sov=None, changes=None, prior=None, today='2026-06-08', **app):
        """Build a minimal application from scratch, as the reviewer's reproductions do."""
        d = self.tmp / 'small'
        d.mkdir(exist_ok=True)
        data = {'certificate_no': '1', 'currency': 'USD', 'lines': lines}
        data.update(app)
        (d / 'app.json').write_text(json.dumps(data), encoding='utf-8')
        args = ['--application', d / 'app.json', '--today', today]
        for flag, text in (('--sov', sov), ('--changes', changes)):
            if text is not None:
                (d / (flag[2:] + '.csv')).write_text(text, encoding='utf-8')
                args += [flag, d / (flag[2:] + '.csv')]
        if prior is not None:
            (d / 'prior.json').write_text(json.dumps(prior), encoding='utf-8')
            args += ['--prior', d / 'prior.json']
        return run('payment_certificate.py', *args)

    REGISTER = ('id,status,kind,currency,amount,approved_by,approved_date,approval_source\n'
                'CO-1,approved,co,%s,-100,Owner representative,2026-05-01,Signed Change Order 1\n')
    CREDIT = [{'id': '1', 'scheduled_value': '500', 'this_period': '500', 'total': '500'},
              {'id': '2', 'scheduled_value': '-100', 'this_period': '100', 'total': '100', 'change_id': 'CO-1'}]

    def test_p1_1_credit_billed_as_a_positive_addition_is_a_hard_flag(self):
        rc, out = self.small(self.CREDIT, sov='id,scheduled_value,currency\n1,500,USD\n2,-100,USD\n', changes=self.REGISTER % 'USD',
                             contract={'original_sum': '500', 'approved_changes': '-100', 'revised_sum': '400'})
        self.assertEqual(rc, 1)
        self.assertEqual(codes(out), ['line-billed-wrong-sign'])
        self.assertEqual(refs(out, 'line-billed-wrong-sign'), ['2'])
        self.assertEqual(out['hard_flags'], 1)
        self.assertIn('billing direction: additions billed as positive, credits and deducts as negative', out['checked'])

    def test_p1_1_credit_applied_correctly_is_clean(self):
        lines = [dict(self.CREDIT[0]), dict(self.CREDIT[1], this_period='-100', total='-100')]
        rc, out = self.small(lines, sov='id,scheduled_value,currency\n1,500,USD\n2,-100,USD\n', changes=self.REGISTER % 'USD',
                             contract={'original_sum': '500', 'approved_changes': '-100', 'revised_sum': '400'},
                             retainage={'work_percent': '0'}, stated={'previous_certificates': '0'})
        self.assertEqual((rc, out['findings']), (0, []))
        self.assertEqual(out['figures']['certificate']['current_payment_due'], '400.00')

    def test_p1_1_fixture_credit_line_sign_and_negative_overbilling_bounds(self):
        def credit(**changes):
            self.setUp()
            self.edit('payment/lines-04.csv', '10', **changes)
            return run('payment_certificate.py', '--application', self.f / 'payment/application-04.json', '--lines',
                       self.f / 'payment/lines-04.csv', '--sov', self.f / 'payment/sov.csv', '--changes',
                       self.f / 'changes/CHANGES.csv', '--today', '2026-06-08')[1]
        out = credit(**{'This Period': '3,200.00', 'Total Completed and Stored to Date': '3,200.00'})
        self.assertEqual(refs(out, 'line-billed-wrong-sign'), ['10'])
        self.assertTrue(next(f for f in out['findings'] if f['code'] == 'line-billed-wrong-sign')['hard_flag'])
        self.assertNotIn('line-overbilled', [f['code'] for f in out['findings'] if f['ref'] == '10'])
        # More credit than approved: beyond the bound in the negative direction.
        out = credit(**{'This Period': '(4,000.00)', 'Total Completed and Stored to Date': '(4,000.00)', '%': '125',
                        'Balance to Finish': '800.00'})
        self.assertEqual(refs(out, 'line-overbilled'), ['10'])
        self.assertNotIn('line-billed-wrong-sign', codes(out))
        # Part of the credit applied: inside the bound, no line finding.
        out = credit(**{'This Period': '(1,600.00)', 'Total Completed and Stored to Date': '(1,600.00)', '%': '50',
                        'Balance to Finish': '(1,600.00)'})
        self.assertEqual([f for f in out['findings'] if f['ref'] == '10'], [])
        # A credit applied earlier and partly taken back this period is a question, not silence.
        out = credit(**{'From Previous Application': '(3,200.00)', 'This Period': '1,000.00',
                        'Total Completed and Stored to Date': '(2,200.00)', '%': '69', 'Balance to Finish': '(1,000.00)'})
        self.assertEqual(refs(out, 'credit-taken-back'), ['10'])

    def test_p1_1_negative_billing_on_an_addition(self):
        rc, out = self.small([{'id': '1', 'scheduled_value': '500', 'this_period': '-50', 'total': '-50'}])
        self.assertEqual(rc, 1)
        self.assertEqual(codes(out), ['line-billed-wrong-sign', 'negative-progress'])
        self.assertEqual(out['hard_flags'], 0)
        rc, out = self.small([{'id': '1', 'scheduled_value': '0', 'this_period': '-50', 'total': '-50'}])
        self.assertEqual(codes(out), ['negative-progress'])   # a zero-value line has no direction to be wrong about
        rc, out = self.small([{'id': '1', 'scheduled_value': '0', 'this_period': '50', 'total': '50'}])
        self.assertEqual(codes(out), ['line-overbilled'])

    def test_p1_1_change_order_bill_sign(self):
        reg = self.f / 'changes/CHANGES.csv'

        def billed(cid, this_period, to_date):
            rows = [r for r in self.rows('changes/billed.csv') if r['change_id'] != cid]
            rows.append({'change_id': cid, 'amount_this_period': this_period, 'amount_to_date': to_date})
            self.save('changes/billed.csv', rows)
            return run('change_orders.py', '--register', reg, '--billed', self.f / 'changes/billed.csv')
        rc, out = billed('CO-002', '3200.00', '3200.00')
        self.assertEqual((rc, codes(out), out['hard_flags']), (1, ['billed-sign-differs-from-approved'], 1))
        rc, out = billed('CO-002', '100.00', '-3100.00')          # a positive period inside a negative total
        self.assertEqual((rc, codes(out), out['hard_flags']), (1, ['billed-sign-differs-from-approved'], 1))
        rc, out = billed('CO-002', '-4000.00', '-4000.00')
        self.assertEqual((rc, codes(out)), (1, ['billed-exceeds-approved']))
        rc, out = billed('CO-002', '-3200.00', '-3200.00')
        self.assertEqual((rc, out['findings']), (0, []))
        rc, out = billed('CO-001', '-100.00', '-100.00')
        self.assertEqual((rc, codes(out), out['hard_flags']), (1, ['billed-sign-differs-from-approved'], 0))
        # The reviewer's reproduction: approved credit of -100 billed as +100.
        small = self.tmp / 'r.csv'
        small.write_text(self.REGISTER % 'USD', encoding='utf-8')
        bill = self.tmp / 'b.csv'
        bill.write_text('change_id,amount_this_period,amount_to_date\nCO-1,100,100\n', encoding='utf-8')
        rc, out = run('change_orders.py', '--register', small, '--billed', bill)
        self.assertEqual((rc, codes(out), out['hard_flags']), (1, ['billed-sign-differs-from-approved'], 1))

    ONE = [{'id': '1', 'scheduled_value': '100', 'this_period': '100', 'total': '100'}]

    def test_p1_2_sov_in_another_currency_is_not_compared_as_equal(self):
        rc, out = self.small(self.ONE, sov='id,scheduled_value,currency\n1,100,EUR\n')
        self.assertEqual(rc, 1)
        self.assertEqual((codes(out), refs(out, 'sov-currency-differs')), (['sov-currency-differs'], ['1']))
        self.assertIn('application lines against the contract Schedule of Values: 1 line(s) in another currency',
                      [n['check'] for n in out['not_checked']])
        self.assertNotIn('currency of the Schedule of Values', out['checked'])
        rc, out = self.small(self.ONE, sov='id,scheduled_value,currency\n1,100,usd\n')
        self.assertEqual((rc, out['findings']), (0, []))
        self.assertIn('currency of the Schedule of Values', out['checked'])

    def test_p1_2_source_without_currency_is_reported_as_not_checked(self):
        rc, out = self.small(self.ONE, sov='id,scheduled_value\n1,100\n')
        self.assertEqual((rc, out['findings']), (0, []))
        self.assertIn('currency of the Schedule of Values', [n['check'] for n in out['not_checked']])
        rc, out = self.small(self.ONE, sov='id,scheduled_value,currency\n1,100,\n')
        self.assertIn('currency of the Schedule of Values', [n['check'] for n in out['not_checked']])

    def test_p1_2_application_lines_in_mixed_currencies_are_never_added(self):
        lines = [dict(self.ONE[0], currency='USD'), {'id': '2', 'scheduled_value': '50', 'this_period': '50', 'total': '50', 'currency': 'EUR'}]
        rc, out = self.small(lines)
        self.assertEqual((rc, refs(out, 'currency-mismatch')), (1, ['2']))
        self.assertNotIn('certificate', out['figures'])
        self.assertIn('application totals', [n['check'] for n in out['not_checked']])

    def test_p1_2_application_without_currency_against_sources_that_state_one(self):
        rules = {'retainage': {'work_percent': '0'}, 'stated': {'previous_certificates': '0'}}
        rc, out = self.small(self.ONE, sov='id,scheduled_value,currency\n1,100,EUR\n', currency='', **rules)
        self.assertEqual((rc, codes(out)), (1, ['application-currency-missing']))
        self.assertIn('certificate', out['figures'])
        lines = [dict(self.ONE[0], currency='USD'), {'id': '2', 'scheduled_value': '50', 'this_period': '50', 'total': '50', 'currency': 'EUR'}]
        rc, out = self.small(lines, currency='', **rules)
        self.assertEqual((rc, codes(out)), (1, ['application-currency-missing']))
        self.assertNotIn('certificate', out['figures'])

    def test_p1_2_prior_certificate_in_another_currency(self):
        prior = {'currency': 'EUR', 'stated': {'earned_less_retainage': '40'},
                 'lines': [{'id': '1', 'scheduled_value': '100', 'this_period': '40', 'total': '40'}]}
        lines = [{'id': '1', 'scheduled_value': '100', 'previous': '40', 'this_period': '60', 'total': '100'}]
        rc, out = self.small(lines, prior=prior, retainage={'work_percent': '0'}, stated={'previous_certificates': '40'})
        self.assertEqual((rc, codes(out)), (1, ['prior-currency-differs']))
        skipped = {n['check']: n['reason'] for n in out['not_checked']}
        self.assertEqual(skipped['previous amounts against the prior certificate'], 'the prior certificate is in another currency')
        self.assertEqual(skipped['previous certificates = prior certificate total'], 'the prior certificate is in another currency')
        rc, out = self.small(lines, prior=dict(prior, currency='USD'), retainage={'work_percent': '0'}, stated={'previous_certificates': '40'})
        self.assertEqual((rc, out['findings']), (0, []))
        self.assertIn('currency of the prior certificate', out['checked'])

    def test_p1_2_change_approved_in_another_currency_does_not_cover_the_line(self):
        lines = [dict(self.CREDIT[0]), dict(self.CREDIT[1], this_period='-100', total='-100')]
        rc, out = self.small(lines, changes=self.REGISTER % 'EUR',
                             contract={'original_sum': '500', 'approved_changes': '-100', 'revised_sum': '400'})
        self.assertEqual(rc, 1)
        self.assertEqual(refs(out, 'change-currency-differs'), ['2'])
        self.assertTrue(next(f for f in out['findings'] if f['code'] == 'change-currency-differs')['hard_flag'])
        # The EUR approval is not counted toward the USD contract sum either.
        self.assertIn('approved-changes-differ-from-register', codes(out))

    def test_p1_2_full_fixture_checks_every_currency(self):
        rc, out = run('payment_certificate.py', '--application', self.f / 'payment/application-04.json', '--lines',
                      self.f / 'payment/lines-04.csv', '--sov', self.f / 'payment/sov.csv', '--prior',
                      self.f / 'payment/application-03.json', '--changes', self.f / 'changes/CHANGES.csv', '--today', '2026-06-08')
        self.assertEqual((rc, out['findings'], out['not_checked']), (0, [], []))
        for check in ('currency of the Schedule of Values', 'currency of the change register', 'currency of the prior certificate'):
            self.assertIn(check, out['checked'])
        self.edit('payment/sov.csv', '4', currency='CAD')
        rc, out = run('payment_certificate.py', '--application', self.f / 'payment/application-04.json', '--lines',
                      self.f / 'payment/lines-04.csv', '--sov', self.f / 'payment/sov.csv', '--today', '2026-06-08')
        self.assertEqual((rc, refs(out, 'sov-currency-differs')), (1, ['4']))

    def test_p1_3_release_above_retainage_held_is_refused(self):
        rc, out = self.small(self.ONE, contract={'original_sum': '100', 'approved_changes': '0', 'revised_sum': '100'},
                             retainage={'work_percent': '10', 'released': '20'}, stated={'previous_certificates': '0'})
        self.assertEqual(rc, 1)
        self.assertEqual((codes(out), out['hard_flags']), (['retainage-release-exceeds-held'], 1))
        self.assertIn('released 20 is more than the retainage held 10.00', out['findings'][0]['message'])
        self.assertNotIn('certificate', out['figures'])      # no payment due of 110, no balance of -10
        self.assertEqual({n['check']: n['reason'] for n in out['not_checked']}['amount due'],
                         'the retainage release exceeds the retainage held')

    def test_p1_3_release_up_to_the_amount_held_is_allowed(self):
        for released, held, due in (('10', '0.00', '100.00'), ('4', '6.00', '94.00'), ('0', '10.00', '90.00')):
            with self.subTest(released=released):
                rc, out = self.small(self.ONE, contract={'original_sum': '100', 'approved_changes': '0', 'revised_sum': '100'},
                                     retainage={'work_percent': '10', 'released': released}, stated={'previous_certificates': '0'})
                self.assertEqual((rc, out['findings']), (0, []))
                figures = out['figures']['certificate']
                self.assertEqual((figures['retainage_held'], figures['current_payment_due']), (held, due))

    def test_p1_3_release_is_measured_against_the_capped_amount(self):
        # 10% of 100 is 10, capped at 5: a release of 8 exceeds what is held.
        rc, out = self.small(self.ONE, retainage={'work_percent': '10', 'cap_amount': '5', 'released': '8'},
                             stated={'previous_certificates': '0'})
        self.assertEqual((rc, codes(out)), (1, ['retainage-release-exceeds-held']))

    def test_p1_3_invalid_retainage_inputs_and_negative_stated_retainage(self):
        for rule in ({'work_percent': '-5'}, {'work_percent': '150'}, {'work_percent': '10', 'stored_percent': '101'},
                     {'work_percent': '10', 'released': '-1'}, {'work_percent': '10', 'cap_amount': '-1'},
                     {'work_percent': '10', 'cap_percent_of_contract': '120'}):
            with self.subTest(rule=rule):
                rc, out = self.small(self.ONE, retainage=rule, stated={'previous_certificates': '0'})
                self.assertEqual((rc, codes(out)), (1, ['retainage-input-invalid']))
                self.assertNotIn('certificate', out['figures'])
        # No rate supplied: the stated amount is used as given, but never a negative one.
        rc, out = self.small(self.ONE, stated={'retainage': '-10', 'previous_certificates': '0'})
        self.assertEqual((rc, codes(out), out['hard_flags']), (1, ['retainage-negative'], 1))
        self.assertNotIn('certificate', out['figures'])
        rc, out = self.small(self.ONE, stated={'retainage': '10', 'previous_certificates': '0'},
                             retainage={'released': '20'})
        self.assertEqual(out['figures']['certificate']['retainage_held'], '10')


def xlsx(path, table):
    """Write a minimal workbook: shared strings, numbers, and ISO dates stored as date-formatted serials."""
    import datetime
    strings, cells = [], []
    for r, row in enumerate(table, start=1):
        out = []
        for c, value in enumerate(row):
            ref = chr(65 + c) + str(r)
            if value == '':
                continue
            if re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
                serial = (datetime.date.fromisoformat(value) - datetime.date(1899, 12, 30)).days
                out.append('<c r="%s" s="1"><v>%d</v></c>' % (ref, serial))
            elif re.fullmatch(r'-?\d+(\.\d+)?', value):
                out.append('<c r="%s"><v>%s</v></c>' % (ref, value))
            else:
                if value not in strings:
                    strings.append(value)
                out.append('<c r="%s" t="s"><v>%d</v></c>' % (ref, strings.index(value)))
        cells.append('<row r="%d">%s</row>' % (r, ''.join(out)))
    main = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
    with zipfile.ZipFile(path, 'w') as book:
        book.writestr('[Content_Types].xml', '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        book.writestr('xl/workbook.xml', '<workbook xmlns="%s" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                      '<sheets><sheet name="Schedule" sheetId="1" r:id="rId1"/></sheets></workbook>' % main)
        book.writestr('xl/_rels/workbook.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                      '<Relationship Id="rId1" Type="x" Target="worksheets/sheet1.xml"/></Relationships>')
        book.writestr('xl/styles.xml', '<styleSheet xmlns="%s"><cellXfs count="2"><xf numFmtId="0"/><xf numFmtId="14"/></cellXfs></styleSheet>' % main)
        book.writestr('xl/sharedStrings.xml', '<sst xmlns="%s">%s</sst>' % (main, ''.join(
            '<si><t>%s</t></si>' % s.replace('&', '&amp;').replace('<', '&lt;') for s in strings)))
        book.writestr('xl/worksheets/sheet1.xml', '<worksheet xmlns="%s"><sheetData>%s</sheetData></worksheet>' % (main, ''.join(cells)))


class ScheduleAudit(Case):
    BASE, UPDATE = 'schedule/baseline.csv', 'schedule/update.csv'

    def check(self, *extra, update=None, baseline=True, data_date='2026-06-01'):
        args = ['--update', self.f / (update or self.UPDATE)]
        if baseline:
            args += ['--baseline', self.f / self.BASE]
        if data_date:
            args += ['--data-date', data_date]
        return run('schedule_audit.py', *args, *extra)

    def test_baseline_against_itself_is_clean(self):
        rc, out = self.check(update=self.BASE, data_date=None)
        self.assertEqual((rc, out['findings']), (0, []))
        self.assertEqual([n['check'] for n in out['not_checked']], ['dates against the data date'])

    def test_update_findings_and_plain_questions(self):
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertEqual(out['not_checked'], [])
        self.assertEqual(out['figures']['slip_days'], {'project': 21, 'A1000': 0, 'A1120': 21})
        self.assertEqual(sorted(set(codes(out))), [
            'activities-added-or-removed', 'critical-path-changed', 'hard-constraint', 'milestone-slip', 'negative-float',
            'non-working-day', 'open-finish', 'open-start', 'out-of-sequence-progress'])
        found = {f['code']: f for f in out['findings']}
        self.assertEqual(refs(out, 'milestone-slip'), ['', 'A1120'])
        self.assertEqual(refs(out, 'hard-constraint'), ['A1090', 'A1120'])
        self.assertEqual(found['critical-path-changed']['activities'], ['A1040', 'A1060', 'A1090'])
        self.assertEqual(found['open-start']['activities'], ['A1095'])
        self.assertEqual(found['open-finish']['activities'], ['A1090'])
        self.assertEqual(found['out-of-sequence-progress']['activities'], ['A1040'])
        self.assertEqual(found['negative-float']['worst_days'], '-15')
        self.assertEqual(len(found['negative-float']['activities']), 9)
        self.assertIn('Sat 2026-06-06', found['non-working-day']['message'])
        # Every finding the owner must act on comes with a question free of scheduling jargon.
        for finding in out['findings']:
            self.assertTrue(finding.get('question'), finding['code'])
            self.assertIsNone(re.search(r'\b(float|CPM|FS|SS|FF|lag|predecessor|successor|constraint)\b', finding['question']), finding['question'])
        self.assertIn('moved 21 day(s) later, from 2026-09-25 to 2026-10-16', found['milestone-slip']['question'])

    def test_six_day_week_and_holiday(self):
        rc, out = self.check('--work-week', '6')
        self.assertNotIn('non-working-day', codes(out))
        rc, out = self.check('--work-week', '6', '--holiday', '2026-06-08')
        self.assertIn('A1050 Exterior envelope (start Mon 2026-06-08)', next(
            f['message'] for f in out['findings'] if f['code'] == 'non-working-day'))

    def test_slip_threshold_and_named_milestone(self):
        rc, out = self.check('--slip-days', '30')
        self.assertNotIn('milestone-slip', codes(out))
        rc, out = self.check('--milestone', 'A1070')
        self.assertEqual(refs(out, 'milestone-slip'), ['', 'A1070', 'A1120'])
        rc, out = self.check('--milestone', 'A9999')
        self.assertEqual(refs(out, 'milestone-not-found'), ['a9999'])

    def test_removed_milestone_and_unknown_predecessor(self):
        rows = [r for r in self.rows(self.UPDATE) if r['Activity ID'] != 'A1120']
        self.save(self.UPDATE, rows)
        self.edit(self.UPDATE, 'A1110', Predecessors='A1100, A7777')
        rc, out = self.check()
        self.assertEqual(refs(out, 'milestone-removed'), ['A1120'])
        self.assertEqual(refs(out, 'unknown-predecessor'), ['A1110'])

    def test_date_anomalies_against_the_data_date(self):
        self.edit(self.UPDATE, 'A1050', Finish='2026-06-01', Start='2026-06-08')        # finish before start
        self.edit(self.UPDATE, 'A1040', **{'Actual Start': '2026-06-03'})                # actual in the future
        self.edit(self.UPDATE, 'A1095', Start='2026-05-27', Finish='2026-05-29')         # unfinished, dates passed
        rc, out = self.check()
        self.assertEqual(rc, 1)
        found = {f['code']: f for f in out['findings']}
        self.assertEqual(refs(out, 'finish-before-start'), ['A1050'])
        self.assertEqual(found['actual-date-after-data-date']['activities'], ['A1040'])
        self.assertIn('A1095', found['dates-behind-data-date']['activities'])

    def test_relationship_types_and_lags_are_parsed(self):
        # SS link: successor may start once the predecessor has started, so this is in sequence.
        self.edit(self.UPDATE, 'A1040', Predecessors='A1030SS+5d')
        rc, out = self.check()
        self.assertNotIn('out-of-sequence-progress', codes(out))
        self.assertNotIn('unknown-predecessor', codes(out))
        self.edit(self.UPDATE, 'A1040', Predecessors='A1030: FS -2 days')
        self.assertIn('out-of-sequence-progress', codes(self.check()[1]))

    def test_successor_column_alone_carries_the_logic(self):
        succ = {}
        rows = self.rows(self.UPDATE)
        for r in rows:
            for p in filter(None, (x.strip() for x in r['Predecessors'].split(','))):
                succ.setdefault(p, []).append(r['Activity ID'])
        for r in rows:
            r['Successors'] = ', '.join(succ.get(r['Activity ID'], []))
            del r['Predecessors']
        self.save(self.UPDATE, rows)
        rc, out = self.check()
        found = {f['code']: f for f in out['findings']}
        self.assertEqual(found['open-start']['activities'], ['A1095'])
        self.assertEqual(found['open-finish']['activities'], ['A1090'])
        self.assertEqual(found['out-of-sequence-progress']['activities'], ['A1040'])

    def test_missing_columns_are_reported_as_not_checked(self):
        keep = ('Activity ID', 'Activity Name', 'Start', 'Finish')
        self.save(self.UPDATE, [{k: r[k] for k in keep} for r in self.rows(self.UPDATE)])
        rc, out = self.check(baseline=False, data_date=None)
        self.assertEqual(rc, 0)
        skipped = {n['check'] for n in out['not_checked']}
        self.assertEqual(skipped, {'milestone slip against the baseline', 'critical-path changes since the baseline',
                                   'open ends (missing predecessor or successor)', 'out-of-sequence progress',
                                   'date constraints that can hide float', 'negative float', 'dates against the data date'})

    def test_spreadsheet_exports_xlsx_semicolon_and_slash_dates(self):
        table = [list(self.rows(self.UPDATE)[0])] + [list(r.values()) for r in self.rows(self.UPDATE)]
        xlsx(self.f / 'schedule/update.xlsx', table)
        expected = self.check()[1]
        rc, out = self.check(update='schedule/update.xlsx')
        self.assertEqual(rc, 1)
        self.assertEqual(codes(out), codes(expected))
        self.assertEqual(out['figures'], expected['figures'])
        # A European export: semicolons, day-first dates, weekday names, hour floats, fraction percent.
        rows = self.rows(self.UPDATE)
        for r in rows:
            for k in ('Start', 'Finish', 'Actual Start', 'Actual Finish', 'Constraint Date'):
                if r[k]:
                    y, m, d = r[k].split('-')
                    r[k] = '%s/%s/%s' % (d, m, y)
            r['Total Float'] = '%dh' % (int(r['Total Float']) * 8)
            r['% Complete'] = str(int(r['% Complete']) / 100)
        buffer = io.StringIO(newline='')
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), delimiter=';', lineterminator='\r\n')
        writer.writeheader()
        writer.writerows(rows)
        (self.f / 'schedule/update-eu.csv').write_bytes(b'\xef\xbb\xbf' + buffer.getvalue().encode('utf-8'))
        rc, out = self.check('--day-first', update='schedule/update-eu.csv')
        self.assertEqual(codes(out), codes(expected))
        self.assertEqual(out['figures'], expected['figures'])
        rc, message = self.check(update='schedule/update-eu.csv')
        self.assertEqual(rc, 2)
        self.assertIn('--day-first or --month-first', message)

    def test_primavera_xer(self):
        rc, out = self.check(update='schedule/update.xer', baseline=False, data_date=None)
        self.assertEqual(rc, 1)
        self.assertEqual(out['figures']['schedule'], {'activities': 4, 'complete': 1, 'data_date': '2026-06-01'})  # LOE excluded
        found = {f['code']: f for f in out['findings']}
        self.assertEqual(sorted(found), ['hard-constraint', 'negative-float', 'out-of-sequence-progress'])
        self.assertEqual(found['negative-float']['worst_days'], '-5')           # −40 h on an 8 h calendar
        self.assertIn('"Finish On or Before" constraint on 2026-06-19', found['hard-constraint']['message'])
        self.assertEqual(found['out-of-sequence-progress']['activities'], ['B120'])
        self.assertEqual({n['check'] for n in out['not_checked']},
                         {'milestone slip against the baseline', 'critical-path changes since the baseline'})

    def test_microsoft_project_xml_with_embedded_baseline(self):
        rc, out = self.check(update='schedule/update.xml', baseline=False, data_date=None)
        self.assertEqual(rc, 1)
        self.assertEqual(out['figures']['schedule'], {'activities': 4, 'complete': 1, 'data_date': '2026-06-01'})  # summary excluded
        self.assertEqual(out['figures']['slip_days'], {'project': 7, '4': 7})
        found = {f['code']: f for f in out['findings']}
        self.assertEqual(sorted(found), ['hard-constraint', 'milestone-slip', 'negative-float'])
        self.assertEqual(found['negative-float']['worst_days'], '-5')           # −24000 tenths of a minute
        self.assertIn('"Must Start On" constraint on 2026-06-15', found['hard-constraint']['message'])

    def test_different_schedules_do_not_pass_as_a_comparison(self):
        rows = self.rows(self.UPDATE)
        for r in rows:
            r['Activity ID'] = 'Z' + r['Activity ID'][1:]
            r['Predecessors'] = r['Predecessors'].replace('A1', 'Z1')
        self.save(self.UPDATE, rows)
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertIn('baseline-ids-do-not-match', codes(out))

    def test_unsupported_or_unreadable_input_exits_2(self):
        (self.f / 'schedule/update.mpp').write_bytes(b'\x00\x01binary')
        rc, message = self.check(update='schedule/update.mpp')
        self.assertEqual(rc, 2)
        self.assertIn('Export the schedule table as CSV, XLSX', message)
        (self.f / 'schedule/bad.xlsx').write_bytes(b'not a zip')
        self.assertEqual(self.check(update='schedule/bad.xlsx')[0], 2)
        self.append(self.UPDATE, **{'Activity ID': 'A1010', 'Finish': '2026-03-06'})
        self.assertEqual(self.check()[0], 2)

    def test_host_native_with_no_external_translator(self):
        source = (TOOLS / 'schedule_audit.py').read_text(encoding='utf-8')
        self.assertNotIn('mpp' + '2p6', source)
        self.assertNotIn('subprocess', source)   # no external converter is launched
        imports = set(re.findall(r'^(?:import|from) ([a-z_.]+)', source, re.M))
        self.assertTrue(imports <= {'argparse', 'datetime', 'importlib.util', 're', 'sys', 'zipfile', 'decimal', 'pathlib', 'xml.etree'})


class ReviewRound1Schedule(Case):
    """Regressions for the independent review of PR 234: sequence judged by recorded actual dates."""
    HEAD = 'Activity ID,Activity Name,Start,Finish,% Complete,Actual Start,Actual Finish,Predecessors\n'

    def audit(self, rows, *extra, data_date='2026-01-15'):
        path = self.tmp / 'seq.csv'
        path.write_text(self.HEAD + ''.join(r + '\n' for r in rows), encoding='utf-8')
        return run('schedule_audit.py', '--update', path, '--data-date', data_date, *extra)

    def pairs(self, out):
        return [f['activities'] for f in out['findings'] if f['code'] == 'out-of-sequence-progress']

    def test_p2_1_start_before_a_finished_predecessor_finished(self):
        rc, out = self.audit(['A,Footings,2026-01-02,2026-01-10,100,2026-01-02,2026-01-10,',
                              'B,Walls,2026-01-05,2026-01-20,50,2026-01-05,,A'])
        self.assertEqual(rc, 1)
        self.assertEqual(self.pairs(out), [['B']])
        finding = next(f for f in out['findings'] if f['code'] == 'out-of-sequence-progress')
        self.assertIn('started 2026-01-05, before the predecessor finished 2026-01-10', finding['message'])
        self.assertIn('by the dates recorded', finding['question'])
        self.assertIsNone(re.search(r'\b(float|FS|SS|FF|lag|predecessor|successor)\b', finding['question']))

    def test_p2_1_start_on_or_after_the_predecessor_finish_is_in_sequence(self):
        for start in ('2026-01-10', '2026-01-12'):
            with self.subTest(start=start):
                rc, out = self.audit(['A,Footings,2026-01-02,2026-01-10,100,2026-01-02,2026-01-10,',
                                      'B,Walls,%s,2026-01-20,50,%s,,A' % (start, start)], '--work-week', '7')
                self.assertEqual(self.pairs(out), [])

    def test_p2_1_lag_and_lead_in_working_days(self):
        # A finishes Friday 2026-01-09. FS+3d allows a start on Wednesday 2026-01-14.
        def b(start, link):
            return self.pairs(self.audit(['A,Footings,2026-01-02,2026-01-09,100,2026-01-02,2026-01-09,',
                                          'B,Walls,%s,2026-01-30,10,%s,,%s' % (start, start, link)], data_date='2026-01-20')[1])
        self.assertEqual(b('2026-01-12', 'A'), [])
        self.assertEqual(b('2026-01-12', 'AFS+3d'), [['B']])
        self.assertEqual(b('2026-01-13', 'A: FS + 3 days'), [['B']])
        self.assertEqual(b('2026-01-14', 'AFS+3d'), [])
        self.assertEqual(b('2026-01-12', 'AFS+24h'), [['B']])          # 24 h on an 8 h day is 3 days
        self.assertEqual(b('2026-01-08', 'A'), [['B']])
        self.assertEqual(b('2026-01-08', 'AFS-1d'), [])                # a one-day lead allows Thursday
        self.assertEqual(b('2026-01-07', 'AFS-1d'), [['B']])

    def test_p2_1_other_relationship_types_use_the_matching_dates(self):
        def case(a, b):
            return self.pairs(self.audit([a, b], data_date='2026-02-10')[1])
        a = 'A,Rough-in,2026-01-05,2026-01-16,100,2026-01-05,2026-01-16,'
        # SS: B may start once A has started.
        self.assertEqual(case(a, 'B,Inspection,2026-01-02,2026-01-20,100,2026-01-02,2026-01-20,ASS'), [['B']])
        self.assertEqual(case(a, 'B,Inspection,2026-01-06,2026-01-20,100,2026-01-06,2026-01-20,ASS'), [])
        self.assertEqual(case(a, 'B,Inspection,2026-01-06,2026-01-20,100,2026-01-06,2026-01-20,ASS+2d'), [['B']])
        # FF: B may finish once A has finished.
        self.assertEqual(case(a, 'B,Inspection,2026-01-06,2026-01-14,100,2026-01-06,2026-01-14,AFF'), [['B']])
        self.assertEqual(case(a, 'B,Inspection,2026-01-06,2026-01-16,100,2026-01-06,2026-01-16,AFF'), [])
        # SF: B may finish once A has started.
        self.assertEqual(case(a, 'B,Temporary power,2025-12-20,2026-01-02,100,2025-12-20,2026-01-02,ASF'), [['B']])
        self.assertEqual(case(a, 'B,Temporary power,2025-12-20,2026-01-05,100,2025-12-20,2026-01-05,ASF'), [])

    def test_p2_1_without_actual_dates_the_current_state_still_decides(self):
        rc, out = self.audit(['A,Footings,2026-01-02,2026-01-20,60,,,', 'B,Walls,2026-01-05,2026-01-25,50,,,A'])
        self.assertEqual(self.pairs(out), [['B']])
        self.assertIn('started while the predecessor has not finished', out['findings'][0]['message'])
        rc, out = self.audit(['A,Footings,2026-01-02,2026-01-10,100,,,', 'B,Walls,2026-01-05,2026-01-25,50,,,A'])
        self.assertEqual(self.pairs(out), [])      # no dates to compare and the predecessor is complete

    def test_p2_1_successor_column_and_exported_formats_carry_the_lag(self):
        path = self.tmp / 'succ.csv'
        path.write_text('Activity ID,Finish,Actual Start,Actual Finish,Successors\n'
                        'A,2026-01-09,2026-01-02,2026-01-09,BFS+3d\nB,2026-01-30,2026-01-12,,\n', encoding='utf-8')
        rc, out = run('schedule_audit.py', '--update', path, '--data-date', '2026-01-20')
        self.assertEqual(self.pairs(out), [['B']])
        # Microsoft Project XML: Framing started Monday 2026-05-18 after Demolition finished Friday 2026-05-15.
        xml = (self.f / 'schedule/update.xml').read_text(encoding='utf-8')
        link = '<PredecessorLink><PredecessorUID>11</PredecessorUID><Type>1</Type><LinkLag>%d</LinkLag></PredecessorLink>'
        self.assertIn(link % 0, xml)
        self.assertEqual(self.pairs(run('schedule_audit.py', '--update', self.f / 'schedule/update.xml')[1]), [])
        (self.f / 'schedule/update.xml').write_text(xml.replace(link % 0, link % 9600), encoding='utf-8')   # 2 days
        self.assertEqual(self.pairs(run('schedule_audit.py', '--update', self.f / 'schedule/update.xml')[1]), [['2']])
        # Primavera XER: B110 started 2026-05-18 after B100 finished 2026-05-15; a 16 h lag makes that early.
        xer = (self.f / 'schedule/update.xer').read_text(encoding='utf-8')
        row = '%R\t1\t2\t1\t100\t100\tPR_FS\t0\n'
        self.assertIn(row, xer)
        (self.f / 'schedule/update.xer').write_text(xer.replace(row, row.replace('PR_FS\t0', 'PR_FS\t16')), encoding='utf-8')
        out = run('schedule_audit.py', '--update', self.f / 'schedule/update.xer')[1]
        self.assertEqual(self.pairs(out), [['B110', 'B120']])


class ReviewRound1Submittals(Case):
    """Regressions for the independent review of PR 234: the latest cycle never depends on row order."""
    HEAD = 'id,revision,title,spec_section,received,returned,action,status\n'

    def log(self, rows):
        results = []
        for order in (rows, list(reversed(rows))):
            path = self.tmp / 'sub.csv'
            path.write_text(self.HEAD + ''.join(r + '\n' for r in order), encoding='utf-8')
            rc, out = run('rfi_submittal_log.py', '--submittals', path, '--today', '2026-02-01')
            results.append((rc, sorted((f['code'], f['ref']) for f in out['findings']), out['figures']['submittals']))
        self.assertEqual(results[0], results[1], 'row order changed the result')
        return results[0]

    def test_p2_2_newest_first_export_is_not_an_outstanding_resubmittal(self):
        rc, found, figures = self.log(['S1,1,Steel,05 12 00,2026-01-08,2026-01-11,Approved,closed',
                                       'S1,0,Steel,05 12 00,2025-12-20,2026-01-02,Revise and resubmit,closed'])
        self.assertEqual((rc, found, figures['resubmittal_outstanding']), (0, [], 0))

    def test_p2_2_latest_revision_still_outstanding_in_either_order(self):
        rc, found, figures = self.log(['S1,0,Steel,05 12 00,2025-12-20,2026-01-02,Approved as noted,closed',
                                       'S1,1,Steel,05 12 00,2026-01-08,2026-01-11,Revise and resubmit,closed'])
        self.assertEqual((found, figures['resubmittal_outstanding']), ([('resubmittal-outstanding', 'S1 rev 1')], 1))

    def test_p2_2_revision_labels_numbers_prefixes_and_letters(self):
        for first, second, third in (('0', '2', '10'), ('R0', 'R2', 'R10'), ('Rev 0', 'Rev. 2', 'Revision 10'), ('A', 'B', 'C')):
            with self.subTest(labels=(first, second, third)):
                rc, found, figures = self.log(['S1,%s,Steel,05 12 00,2025-12-01,2025-12-05,Revise and resubmit,closed' % first,
                                               'S1,%s,Steel,05 12 00,2025-12-10,2025-12-15,Rejected,closed' % second,
                                               'S1,%s,Steel,05 12 00,2026-01-08,2026-01-11,Approved,closed' % third])
                self.assertEqual((found, figures['resubmittal_outstanding']), ([], 0))

    def test_p2_2_blank_revision_is_the_first_cycle(self):
        rc, found, figures = self.log(['S1,,Steel,05 12 00,2025-12-20,2026-01-02,Revise and resubmit,closed',
                                       'S1,1,Steel,05 12 00,2026-01-08,2026-01-11,Approved,closed'])
        self.assertEqual((found, figures['resubmittal_outstanding']), ([], 0))

    def test_p2_2_repeated_or_unreadable_revisions_fall_back_to_dates(self):
        # Both rows say revision 0: a duplicate, resolved by the later date received.
        rc, found, figures = self.log(['S1,0,Steel,05 12 00,2025-12-20,2026-01-02,Revise and resubmit,closed',
                                       'S1,0,Steel,05 12 00,2026-01-08,2026-01-11,Approved,closed'])
        self.assertEqual((found, figures['resubmittal_outstanding']), ([('duplicate-id', 'S1')], 0))
        rc, found, figures = self.log(['S1,first,Steel,05 12 00,2025-12-20,2026-01-02,Approved,closed',
                                       'S1,second,Steel,05 12 00,2026-01-08,2026-01-11,Revise and resubmit,closed'])
        self.assertEqual((found, figures['resubmittal_outstanding']), ([('resubmittal-outstanding', 'S1 rev second')], 1))
        # Mixed numbers and letters: the labels do not order, the dates do.
        rc, found, figures = self.log(['S1,1,Steel,05 12 00,2025-12-20,2026-01-02,Revise and resubmit,closed',
                                       'S1,B,Steel,05 12 00,2026-01-08,2026-01-11,Approved,closed'])
        self.assertEqual((found, figures['resubmittal_outstanding']), ([], 0))

    def test_p2_2_a_tie_is_reported_as_ambiguous_not_guessed(self):
        rc, found, figures = self.log(['S1,0,Steel,05 12 00,2026-01-08,2026-01-11,Revise and resubmit,closed',
                                       'S1,0,Steel,05 12 00,2026-01-08,2026-01-11,Approved,closed'])
        self.assertEqual(found, [('duplicate-id', 'S1'), ('revision-order-ambiguous', 'S1')])
        self.assertEqual(figures['resubmittal_outstanding'], 0)
        # Dates received tie, dates returned decide.
        rc, found, figures = self.log(['S1,x1,Steel,05 12 00,2026-01-08,2026-01-09,Revise and resubmit,closed',
                                       'S1,x2,Steel,05 12 00,2026-01-08,2026-01-12,Approved,closed'])
        self.assertEqual((found, figures['resubmittal_outstanding']), ([], 0))
        # Unreadable labels and a missing date: nothing singles out a row.
        rc, found, figures = self.log(['S1,x1,Steel,05 12 00,2026-01-08,,,open',
                                       'S1,x2,Steel,05 12 00,,2026-01-12,Approved,closed'])
        self.assertIn(('revision-order-ambiguous', 'S1'), found)

    def permutations(self, rows, today='2026-02-01'):
        """Run the log in every row order and require one identical result."""
        import itertools
        results = []
        for order in itertools.permutations(rows):
            path = self.tmp / 'perm.csv'
            path.write_text(self.HEAD + ''.join(r + '\n' for r in order), encoding='utf-8')
            rc, out = run('rfi_submittal_log.py', '--submittals', path, '--today', today)
            results.append((rc, sorted((f['code'], f['ref']) for f in out['findings']),
                            out['figures']['submittals']['resubmittal_outstanding'],
                            sorted(f['message'] for f in out['findings'])))
        self.assertEqual(len(results), 6)
        for result in results[1:]:
            self.assertEqual(result, results[0], 'row order changed the result')
        return results[0]

    def test_round2_return_date_only_orders_the_latest_receipt_cohort(self):
        # x1 and x2 share the latest date received; x3 was received earlier but returned last.
        # x3 must not win on its return date: x2 is the latest cycle and is still outstanding.
        rc, found, outstanding, messages = self.permutations([
            'S1,x1,Panel,01,2026-01-10,2026-01-11,approved,returned',
            'S1,x2,Panel,01,2026-01-10,2026-01-12,revise and resubmit,returned',
            'S1,x3,Panel,01,2026-01-01,2026-01-14,approved,returned'])
        self.assertEqual((rc, found, outstanding), (0, [('resubmittal-outstanding', 'S1 rev x2')], 1))
        self.assertFalse(any('revision label' in m for m in messages))

    def test_round2_latest_receipt_cohort_resolved_the_other_way(self):
        rc, found, outstanding, messages = self.permutations([
            'S1,x1,Panel,01,2026-01-10,2026-01-12,approved,returned',
            'S1,x2,Panel,01,2026-01-10,2026-01-11,revise and resubmit,returned',
            'S1,x3,Panel,01,2026-01-01,2026-01-14,rejected,returned'])
        self.assertEqual((found, outstanding), ([], 0))

    def test_round2_cohort_that_cannot_be_ordered_stays_ambiguous(self):
        for x1_returned, x2_returned in (('2026-01-12', '2026-01-12'), ('2026-01-11', '')):
            with self.subTest(returned=(x1_returned, x2_returned)):
                rc, found, outstanding, messages = self.permutations([
                    'S1,x1,Panel,01,2026-01-10,%s,approved,returned' % x1_returned,
                    'S1,x2,Panel,01,2026-01-10,%s,revise and resubmit,%s' % (x2_returned, 'returned' if x2_returned else 'open'),
                    'S1,x3,Panel,01,2026-01-01,2026-01-14,approved,returned'])
                self.assertIn(('revision-order-ambiguous', 'S1'), found)
                self.assertEqual(outstanding, 0)
                self.assertNotIn('revision-order-conflicts-with-dates', [c for c, _ in found])
                self.assertTrue(any('If S1 rev x2 is the latest, a resubmittal is outstanding' in m for m in messages))

    def test_round2_missing_receipt_dates(self):
        # One cycle has no date received: it cannot be placed, so the log is ambiguous.
        rc, found, outstanding, messages = self.permutations([
            'S1,x1,Panel,01,2026-01-10,2026-01-11,approved,returned',
            'S1,x2,Panel,01,,2026-01-12,revise and resubmit,returned',
            'S1,x3,Panel,01,2026-01-01,2026-01-14,approved,returned'])
        self.assertIn(('revision-order-ambiguous', 'S1'), found)
        self.assertEqual(outstanding, 0)
        # No cycle has a date received: the date returned is the only evidence and decides.
        rc, found, outstanding, messages = self.permutations([
            'S1,x1,Panel,01,,2026-01-11,approved,returned',
            'S1,x2,Panel,01,,2026-01-14,revise and resubmit,returned',
            'S1,x3,Panel,01,,2026-01-12,approved,returned'])
        self.assertEqual(outstanding, 1)
        self.assertIn(('resubmittal-outstanding', 'S1 rev x2'), found)
        self.assertNotIn('revision-order-ambiguous', [c for c, _ in found])

    def test_round2_label_conflict_warning_only_when_labels_decided(self):
        # Readable labels decide and disagree with the dates: the warning names the label.
        rc, found, outstanding, messages = self.permutations([
            'S1,0,Panel,01,2026-01-10,2026-01-11,approved,returned',
            'S1,1,Panel,01,2026-01-12,2026-01-13,approved,returned',
            'S1,2,Panel,01,2026-01-01,2026-01-14,revise and resubmit,returned'])
        self.assertEqual(outstanding, 1)
        self.assertIn(('revision-order-conflicts-with-dates', 'S1 rev 2'), found)
        self.assertTrue(any('S1 rev 1 was received later (2026-01-12 against 2026-01-01)' in m for m in messages))
        # Dates decided: the same shape with unreadable labels says nothing about labels.
        rc, found, outstanding, messages = self.permutations([
            'S1,x0,Panel,01,2026-01-10,2026-01-11,approved,returned',
            'S1,x1,Panel,01,2026-01-12,2026-01-13,approved,returned',
            'S1,x2,Panel,01,2026-01-01,2026-01-14,revise and resubmit,returned'])
        self.assertEqual((found, outstanding), ([], 0))

    def test_p2_2_revision_label_that_disagrees_with_the_dates_is_reported(self):
        rc, found, figures = self.log(['S1,0,Steel,05 12 00,2026-01-08,2026-01-11,Revise and resubmit,closed',
                                       'S1,1,Steel,05 12 00,2025-12-20,2026-01-02,Approved,closed'])
        self.assertEqual((found, figures['resubmittal_outstanding']), ([('revision-order-conflicts-with-dates', 'S1 rev 1')], 0))

    def test_p2_2_fixture_logs_give_the_same_result_reversed(self):
        for name in ('logs/SUBMITTAL-LOG.csv', 'logs/SUBMITTAL-LOG-issues.csv'):
            with self.subTest(name=name):
                before = run('rfi_submittal_log.py', '--submittals', self.f / name, '--today', '2026-06-08')[1]
                rows = self.rows(name)
                self.save(name, list(reversed(rows)))
                after = run('rfi_submittal_log.py', '--submittals', self.f / name, '--today', '2026-06-08')[1]
                key = lambda out: sorted((f['code'], f['ref']) for f in out['findings'])
                self.assertEqual((key(before), before['figures']), (key(after), after['figures']))
                self.assertIn('submittal log: latest revision by revision number and dates', after['checked'])


class RfiSubmittalLog(Case):
    def check(self, *extra, rfi='logs/RFI-LOG.csv', sub='logs/SUBMITTAL-LOG.csv', today='2026-06-08'):
        args = ['--today', today]
        if rfi:
            args += ['--rfi', self.f / rfi]
        if sub:
            args += ['--submittals', self.f / sub]
        return run('rfi_submittal_log.py', *args, *extra)

    def test_clean_logs(self):
        rc, out = self.check()
        self.assertEqual((rc, out['findings'], out['not_checked']), (0, [], []))
        self.assertEqual(out['figures']['rfis'], {'open': 1, 'answered': 1, 'closed': 2, 'void': 0, 'overdue': 0, 'longest_overdue_days': 0})

    def test_rfi_issues(self):
        rc, out = self.check(rfi='logs/RFI-LOG-issues.csv', sub=None)
        self.assertEqual(rc, 1)
        self.assertEqual(refs(out, 'rfi-overdue'), ['RFI-003', 'RFI-010'])
        self.assertEqual([f['days_overdue'] for f in out['findings'] if f['code'] == 'rfi-overdue'], [11, 4])
        self.assertEqual(refs(out, 'rfi-answered-late'), ['RFI-004'])
        self.assertEqual(refs(out, 'status-drift'), ['RFI-005', 'RFI-009'])
        self.assertEqual(refs(out, 'cross-reference-missing'), ['RFI-006'])
        self.assertEqual(refs(out, 'ball-in-court-missing'), ['RFI-006'])
        self.assertEqual(refs(out, 'possible-change'), ['RFI-008'])
        self.assertEqual(out['hard_flags'], 1)
        self.assertEqual(out['figures']['rfis']['longest_overdue_days'], 11)
        self.assertEqual([n['check'] for n in out['not_checked']], ['submittal log'])

    def test_rfi_change_wording_without_impact_columns(self):
        rows = [{k: v for k, v in r.items() if k not in ('cost_impact', 'time_impact')} for r in self.rows('logs/RFI-LOG.csv')]
        rows[0]['subject'] = 'Slab edge detail is not in the contract drawings; time extension needed'
        self.save('logs/RFI-LOG.csv', rows)
        rc, out = self.check(sub=None)
        self.assertEqual((rc, refs(out, 'possible-change')), (1, ['RFI-001']))
        rows[0]['change_ref'] = 'PCO-009'
        self.save('logs/RFI-LOG.csv', rows)
        self.assertEqual(self.check(sub=None)[0], 0)

    def test_submittal_issues(self):
        rc, out = self.check(rfi=None, sub='logs/SUBMITTAL-LOG-issues.csv')
        self.assertEqual(rc, 1)
        self.assertEqual(refs(out, 'submittal-overdue'), ['SUB-004'])
        self.assertEqual(refs(out, 'cross-reference-missing'), ['SUB-005'])
        self.assertEqual(refs(out, 'possible-change'), ['SUB-006', 'SUB-008'])
        self.assertEqual(refs(out, 'status-drift'), ['SUB-007', 'SUB-008'])
        self.assertEqual(refs(out, 'submittal-returned-late'), ['SUB-007'])
        self.assertEqual(refs(out, 'resubmittal-outstanding'), ['SUB-002'])
        self.assertEqual(out['hard_flags'], 2)

    def test_resubmittal_closes_the_earlier_cycle(self):
        rc, out = self.check(rfi=None)
        self.assertNotIn('resubmittal-outstanding', codes(out))
        self.save('logs/SUBMITTAL-LOG.csv', [r for r in self.rows('logs/SUBMITTAL-LOG.csv') if r['revision'] != '1'])
        self.assertEqual(refs(self.check(rfi=None)[1], 'resubmittal-outstanding'), ['SUB-002'])

    def test_turnaround_period_calendar_and_working_days(self):
        # RFI-003 received Mon 2026-06-01 with no due date: 10 calendar days → 06-11; 5 working days → 06-08.
        self.edit('logs/RFI-LOG.csv', 'RFI-003', due='')
        self.assertEqual(self.check(sub=None, today='2026-06-11')[0], 0)
        rc, out = self.check(sub=None, today='2026-06-12')
        self.assertEqual((rc, refs(out, 'rfi-overdue')), (1, ['RFI-003']))
        self.assertEqual(self.check('--rfi-days', '5', '--working-days', sub=None, today='2026-06-08')[0], 0)
        self.assertEqual(self.check('--rfi-days', '5', '--working-days', sub=None, today='2026-06-09')[0], 1)
        self.assertEqual(self.check('--rfi-days', '5', '--working-days', '--holiday', '2026-06-05', sub=None, today='2026-06-09')[0], 0)
        # SUB-003 received 2026-06-01, due recorded 06-15; default 14 days gives the same date.
        self.edit('logs/SUBMITTAL-LOG.csv', 'SUB-003', due='')
        self.assertEqual(self.check(rfi=None, today='2026-06-15')[0], 0)
        self.assertEqual(refs(self.check(rfi=None, today='2026-06-16')[1], 'submittal-overdue'), ['SUB-003'])

    def test_unknown_vocabulary_and_bad_dates_are_errors(self):
        self.edit('logs/RFI-LOG.csv', 'RFI-002', status='sort of done')
        self.edit('logs/RFI-LOG.csv', 'RFI-001', responded='2026-05-01')
        self.edit('logs/SUBMITTAL-LOG.csv', 'SUB-001', action='Looks fine')
        self.edit('logs/SUBMITTAL-LOG.csv', 'SUB-003', received='soon')
        rc, out = self.check()
        self.assertEqual(rc, 1)
        self.assertEqual(sorted(codes(out)), ['received-date-missing', 'response-before-receipt', 'unknown-action',
                                              'unknown-status', 'unreadable-date'])

    def test_missing_columns_are_not_checked(self):
        self.save('logs/RFI-LOG.csv', [{'id': r['id'], 'subject': r['subject']} for r in self.rows('logs/RFI-LOG.csv')])
        rc, out = self.check(sub=None)
        self.assertEqual(rc, 0)
        self.assertEqual(len([n for n in out['not_checked'] if n['check'].startswith('RFI log')]), 3)

    def test_needs_a_log_and_a_review_date(self):
        done = subprocess.run([sys.executable, '-I', str(TOOLS / 'rfi_submittal_log.py'), '--today', '2026-06-08'], capture_output=True)
        self.assertEqual(done.returncode, 2)
        done = subprocess.run([sys.executable, '-I', str(TOOLS / 'rfi_submittal_log.py'), '--rfi', str(self.f / 'logs/RFI-LOG.csv')],
                              capture_output=True)
        self.assertEqual(done.returncode, 2)


class CsvRowWidth(Case):
    """A CSV row with more or fewer fields than the header is refused, never padded or cut."""

    def read(self, text):
        path = self.tmp / 'table.csv'
        path.write_bytes(text.encode('utf-8'))
        return ca.read_csv(path)

    def refused(self, text):
        with self.assertRaises(ca.InputError) as caught:
            self.read(text)
        return str(caught.exception)

    def test_overflow_row_names_the_line_and_both_counts(self):
        message = self.refused('id,amount,status\nCO-1,100.00,approved\nCO-2,1,250.00,approved\n')
        self.assertIn('the header has 3 column(s)', message)
        self.assertIn('line 3 has 4 field(s) (1 extra)', message)
        self.assertNotIn('line 2', message)
        self.assertIn('nothing was checked', message)

    def test_truncated_row_names_the_line_and_both_counts(self):
        message = self.refused('id,amount,status\nCO-1,100.00,approved\nCO-2\nCO-3,5.00\n')
        self.assertIn('line 3 has 1 field(s) (2 missing)', message)
        self.assertIn('line 4 has 2 field(s) (1 missing)', message)

    def test_every_uneven_row_is_listed_up_to_a_stated_limit(self):
        message = self.refused('a,b\n1,2\n1,2,3\n1\n')
        self.assertIn('line 3 has 3 field(s) (1 extra); line 4 has 1 field(s) (1 missing)', message)
        message = self.refused('a,b\n' + '1\n' * (ca.MAX_UNEVEN_ROWS_SHOWN + 5))
        self.assertEqual(message.count(' has 1 field(s)'), ca.MAX_UNEVEN_ROWS_SHOWN)
        self.assertIn('and 5 more row(s)', message)

    def test_trailing_extra_delimiter_is_an_overflow_even_when_the_extra_field_is_blank(self):
        self.assertIn('line 2 has 3 field(s) (1 extra)', self.refused('a,b\n1,2,\n'))

    def test_even_rows_quoted_delimiters_and_blank_lines_are_read(self):
        header, rows = self.read('id,amount,note,\r\n\r\nCO-1,"1,250.00","a, b",\r\n,,,\r\nCO-2,5,"two\nlines",\r\n')
        self.assertEqual(header, ['id', 'amount', 'note', ''])
        self.assertEqual([(r['id'], r['amount'], r['note'], r['__line__']) for r in rows],
                         [('CO-1', '1,250.00', 'a, b', 3), ('CO-2', '5', 'two\nlines', 6)])
        header, rows = self.read('id;amount\nCO-1;1.250,00\n')
        self.assertEqual(rows[0]['amount'], '1.250,00')
        self.assertIn('line 3 has 3 field(s) (1 extra)', self.refused('id;amount\nCO-1;1\nCO-2;1;2\n'))

    def uneven(self, relative, extra):
        """Rewrite a fixture with its first data row one field too long or one field too short."""
        lines = (self.f / relative).read_text(encoding='utf-8').splitlines()
        width = len(next(csv.reader([lines[0]])))
        cells = next(csv.reader([lines[1]]))
        cells = cells + ['overflow'] if extra else cells[:-1]
        buffer = io.StringIO(newline='')
        csv.writer(buffer, lineterminator='\n').writerow(cells)
        (self.f / relative).write_text('\n'.join([lines[0], buffer.getvalue().rstrip('\n')] + lines[2:]) + '\n', encoding='utf-8')
        return 'the header has %d column(s), but line 2 has %d field(s) (1 %s)' % (
            width, width + (1 if extra else -1), 'extra' if extra else 'missing')

    def test_every_checker_refuses_an_uneven_file(self):
        f = self.f
        commands = {
            'changes/CHANGES.csv': ('change_orders.py', '--register', f / 'changes/CHANGES.csv'),
            'changes/billed.csv': ('change_orders.py', '--register', f / 'changes/CHANGES.csv', '--billed', f / 'changes/billed.csv'),
            'payment/lines-04.csv': ('payment_certificate.py', '--application', f / 'payment/application-04.json',
                                     '--lines', f / 'payment/lines-04.csv', '--today', '2026-06-08'),
            'payment/sov.csv': ('payment_certificate.py', '--application', f / 'payment/application-03.json',
                                '--sov', f / 'payment/sov.csv', '--today', '2026-05-08'),
            'schedule/update.csv': ('schedule_audit.py', '--baseline', f / 'schedule/baseline.csv', '--update', f / 'schedule/update.csv'),
            'logs/RFI-LOG.csv': ('rfi_submittal_log.py', '--rfi', f / 'logs/RFI-LOG.csv', '--today', '2026-06-08'),
            'logs/SUBMITTAL-LOG.csv': ('rfi_submittal_log.py', '--submittals', f / 'logs/SUBMITTAL-LOG.csv', '--today', '2026-06-08'),
        }
        for relative, command in commands.items():
            original = (f / relative).read_bytes()
            for extra in (True, False):
                with self.subTest(file=relative, extra=extra):
                    expected = self.uneven(relative, extra)
                    rc, message = run(*command)
                    self.assertEqual(rc, 2, message)
                    self.assertIn('cannot check: ', message)
                    self.assertIn(relative.rsplit('/', 1)[1], message)
                    self.assertIn(expected, message)
                (f / relative).write_bytes(original)
            self.assertNotEqual(run(*command)[0], 2, relative)

    def test_unquoted_thousands_separator_is_not_read_as_a_smaller_amount(self):
        # Before the check, "1,250.00" unquoted was read as an amount of 1 and the rest was dropped.
        (self.f / 'changes/billed.csv').write_text('change_id,amount_this_period,amount_to_date\nCO-001,1,250.00,9225.00\n',
                                                   encoding='utf-8')
        rc, message = run('change_orders.py', '--register', self.f / 'changes/CHANGES.csv', '--billed', self.f / 'changes/billed.csv')
        self.assertEqual(rc, 2)
        self.assertIn('line 2 has 4 field(s) (1 extra)', message)


class SpreadsheetPrecision(Case):
    """Unrounded spreadsheet cells behind cent and two-decimal display are not arithmetic errors; real errors are."""

    # Cells as a spreadsheet stores them: each line is a third or a seventh of its scheduled value.
    CELLS = [
        {'id': '1', 'scheduled_value': '10000', 'previous': '1666.6666666666667', 'this_period': '1666.6666666666667',
         'stored': '0', 'total': '3333.3333333333335', 'percent': '33.333333333333336', 'balance': '6666.666666666666'},
        {'id': '2', 'scheduled_value': '20000', 'previous': '0', 'this_period': '2857.142857142857',
         'stored': '0', 'total': '2857.142857142857', 'percent': '14.285714285714285', 'balance': '17142.857142857143'},
        {'id': '3', 'scheduled_value': '5000', 'previous': '714.2857142857143', 'this_period': '1428.5714285714287',
         'stored': '0', 'total': '2142.857142857143', 'percent': '42.85714285714286', 'balance': '2857.142857142857'},
    ]
    # The same lines written to the cent with two-decimal percentages, adjusted so that each line adds up.
    SHOWN = [
        {'id': '1', 'scheduled_value': '10000.00', 'previous': '1666.66', 'this_period': '1666.67', 'stored': '0.00',
         'total': '3333.33', 'percent': '33.33%', 'balance': '6666.67'},
        {'id': '2', 'scheduled_value': '20000.00', 'previous': '0.00', 'this_period': '2857.14', 'stored': '0.00',
         'total': '2857.14', 'percent': '14.29%', 'balance': '17142.86'},
        {'id': '3', 'scheduled_value': '5000.00', 'previous': '714.29', 'this_period': '1428.57', 'stored': '0.00',
         'total': '2142.86', 'percent': '42.86%', 'balance': '2857.14'},
    ]
    # Totals as printed: the sum of the unrounded cells is 8333.333333333333; retainage is 10 percent of it.
    STATED = {'total_completed_and_stored': '8333.33', 'retainage': '833.33', 'earned_less_retainage': '7500.00',
              'previous_certificates': '2142.86', 'current_payment_due': '5357.14', 'balance_to_finish': '27500.00'}

    def check(self, lines, *extra, stated=None, **app):
        data = {'certificate_no': '1', 'currency': 'USD', 'lines': lines,
                'contract': {'original_sum': '35000.00', 'approved_changes': '0.00', 'revised_sum': '35000.00'},
                'retainage': {'work_percent': '10'}, 'stated': dict(self.STATED, **(stated or {}))}
        data.update(app)
        (self.tmp / 'app.json').write_text(json.dumps(data), encoding='utf-8')
        return run('payment_certificate.py', '--application', self.tmp / 'app.json', '--today', '2026-06-08', *extra)

    def changed(self, lines, item, **values):
        return [dict(line, **values) if line['id'] == item else line for line in lines]

    def problems(self, out):
        """Findings other than the info findings that list accepted rounding."""
        return [f for f in out['findings'] if f['severity'] != 'info']

    def accepted(self, out):
        return [(f['code'], f['ref']) for f in out['findings'] if f['severity'] == 'info']

    def test_unrounded_cells_against_printed_totals_are_clean(self):
        rc, out = self.check(self.CELLS)
        self.assertEqual((rc, self.problems(out), codes(out)), (0, [], ['sub-unit-differences']))
        self.assertRegex(out['findings'][0]['message'], r'^\d+ comparison\(s\) differed by a nonzero amount of at most half a '
                                                        r'rounding unit \(0\.005\) .* The largest is 0\.00\d+, in ".+" at ')
        figures = out['figures']['certificate']
        self.assertEqual((figures['total_completed_and_stored'], figures['retainage_held'], figures['earned_less_retainage'],
                          figures['current_payment_due'], figures['balance_to_finish_including_retainage']),
                         ('8333.33', '833.33', '7500.00', '5357.14', '27500.00'))

    def test_lines_written_to_the_cent_against_printed_totals_are_clean(self):
        rc, out = self.check(self.SHOWN)
        self.assertEqual((rc, out['findings']), (0, []))

    def test_a_printed_line_that_misses_by_one_cent_needs_a_stated_tolerance(self):
        # The sheet prints 1666.67 + 1666.67 = 3333.33 because the cells hold 1666.666... and 3333.333...
        printed = self.changed(self.SHOWN, '1', previous='1666.67')
        rc, out = self.check(printed)
        self.assertEqual((rc, refs(out, 'line-total-arithmetic')), (1, ['1']))
        rc, out = self.check(printed, '--tolerance', '0.01')
        self.assertEqual((rc, codes(out), refs(out, 'rounding-difference-accepted')), (0, ['rounding-difference-accepted'], ['1']))
        self.assertEqual((out['errors'], out['warnings']), (0, 0))
        rc, out = self.check(self.changed(printed, '1', total='3333.32'), '--tolerance', '0.01')
        self.assertEqual(rc, 1)
        self.assertIn('line-total-arithmetic', codes(out))

    def test_unrounded_stated_figures_are_clean(self):
        rc, out = self.check(self.SHOWN, stated={'total_completed_and_stored': '8333.333333333334',
                                                 'retainage': '833.3333333333334', 'earned_less_retainage': '7500.000000000001',
                                                 'current_payment_due': '5357.1368', 'balance_to_finish': '27499.9932'})
        self.assertEqual((rc, self.problems(out)), (0, []))
        # 27499.9932 is 0.0068 from the recomputed 27500.00: accepted, and listed.
        self.assertEqual(self.accepted(out), [('rounding-difference-accepted', 'certificate 1'), ('sub-unit-differences', 'certificate 1')])
        self.assertIn('balance to finish', out['findings'][0]['message'])

    def test_a_sub_cent_difference_is_not_an_error_and_a_cent_is(self):
        rc, out = self.check(self.SHOWN, stated={'current_payment_due': '5357.1468'})   # 0.0068 from the recomputed 5357.14
        self.assertEqual((rc, self.problems(out), codes(out)), (0, [], ['rounding-difference-accepted']))
        rc, out = self.check(self.SHOWN, stated={'current_payment_due': '5357.144'})    # equal at the cent
        self.assertEqual((rc, codes(out)), (0, ['sub-unit-differences']))
        rc, out = self.check(self.SHOWN, stated={'current_payment_due': '5357.15'})
        self.assertEqual((rc, codes(out)), (1, ['current-payment-due-arithmetic']))
        rc, out = self.check(self.changed(self.SHOWN, '1', total='3333.34'))
        self.assertEqual(rc, 1)
        self.assertIn('line-total-arithmetic', codes(out))
        rc, out = self.check(self.changed(self.CELLS, '2', balance='17142.87'))
        self.assertEqual((rc, refs(out, 'line-balance-arithmetic')), (1, ['2']))

    def test_two_decimal_percent_matches_the_unrounded_cell_and_the_printed_value(self):
        # 3333.33 / 10000 is 33.3333; the sheet prints 33.33 and the cell holds 33.333333333333336.
        for lines in (self.CELLS, self.SHOWN, self.changed(self.SHOWN, '1', percent='33.333333333333336'),
                      self.changed(self.CELLS, '2', percent='14.29'), self.changed(self.CELLS, '2', percent='14')):
            rc, out = self.check(lines)
            self.assertEqual((rc, [c for c in codes(out) if c != 'sub-unit-differences']), (0, []))

    def test_wrong_percent_still_fails(self):
        for percent in ('33.35', '33.31', '35.333333333333336', '33.5', '31', '0.3333'):
            with self.subTest(percent=percent):
                rc, out = self.check(self.changed(self.SHOWN, '1', percent=percent))
                self.assertEqual((rc, refs(out, 'line-percent-arithmetic')), (1, ['1']))
        rc, out = self.check(self.changed(self.SHOWN, '1', percent='33.37'), '--percent-tolerance', '0.05')
        self.assertEqual((rc, self.accepted(out)), (0, [('rounding-difference-accepted', '1')]))
        rc, out = self.check(self.changed(self.SHOWN, '1', percent='33.40'), '--percent-tolerance', '0.05')
        self.assertEqual((rc, refs(out, 'line-percent-arithmetic')), (1, ['1']))

    def test_drift_of_a_few_cents_fails_unless_a_tolerance_is_given_and_is_then_listed(self):
        stated = {'total_completed_and_stored': '8333.36'}   # 0.03 above the sum of the lines
        rc, out = self.check(self.SHOWN, stated=stated)
        self.assertEqual((rc, codes(out)), (1, ['total-completed-arithmetic']))
        rc, out = self.check(self.SHOWN, '--tolerance', '0.05', stated=stated)
        self.assertEqual((rc, codes(out)), (0, ['rounding-difference-accepted']))
        self.assertEqual(out['findings'][0]['severity'], 'info')
        self.assertIn('recomputed 8333.33, stated 8333.36. The difference of 0.03 is within the --tolerance of 0.05',
                      out['findings'][0]['message'])
        rc, out = self.check(self.SHOWN, '--tolerance', '0.03', stated=stated)
        self.assertEqual((rc, codes(out)), (0, ['rounding-difference-accepted']))
        rc, out = self.check(self.SHOWN, '--tolerance', '0.02', stated=stated)
        self.assertEqual((rc, codes(out)), (1, ['total-completed-arithmetic']))
        rc, out = self.check(self.SHOWN, '--tolerance', '0.05', stated={'current_payment_due': '5367.14'})
        self.assertEqual((rc, codes(out)), (1, ['current-payment-due-arithmetic']))

    def test_overbilling_fails_whatever_the_tolerance(self):
        over = {'previous': '0', 'this_period': '10000.03', 'total': '10000.03', 'percent': '100.00', 'balance': '-0.03'}
        for extra in ((), ('--tolerance', '0.05'), ('--tolerance', '1000')):
            with self.subTest(extra=extra):
                rc, out = self.check(self.changed(self.SHOWN, '1', **over), *extra)
                self.assertEqual(rc, 1)
                self.assertEqual(refs(out, 'line-overbilled'), ['1'])
        rc, out = self.check(self.changed(self.SHOWN, '1', previous='0', this_period='10500.00', total='10500.00',
                                          percent='105.00', balance='-500.00'))
        self.assertIn('(105.00%)', next(f['message'] for f in out['findings'] if f['code'] == 'line-overbilled'))
        # A line at exactly 100 percent whose cell carries binary noise is not overbilled.
        rc, out = self.check(self.changed(self.SHOWN, '1', previous='0', this_period='10000.000000000002',
                                          total='10000.000000000002', percent='100.00000000000001', balance='0'))
        self.assertNotIn('line-overbilled', codes(out))

    def test_tolerance_does_not_reach_the_contract_or_the_prior_certificate(self):
        sov = self.tmp / 'sov.csv'
        sov.write_text('id,scheduled_value\n1,10000.03\n2,20000.00\n3,5000.00\n', encoding='utf-8')
        rc, out = self.check(self.SHOWN, '--tolerance', '0.05', '--sov', sov)
        self.assertEqual((rc, refs(out, 'scheduled-value-changed')), (1, ['1']))
        sov.write_text('id,scheduled_value\n1,10000.004\n2,20000\n3,5000\n', encoding='utf-8')
        rc, out = self.check(self.SHOWN, '--sov', sov)
        self.assertEqual((rc, codes(out)), (0, ['sub-unit-differences']))
        prior = self.tmp / 'prior.csv'
        prior.write_text('id,scheduled_value,total\n1,10000,1666.70\n2,20000,0\n3,5000,714.29\n', encoding='utf-8')
        rc, out = self.check(self.SHOWN, '--tolerance', '0.05', '--prior', prior)
        self.assertEqual((rc, refs(out, 'previous-differs-from-prior-certificate')), (1, ['1']))

    def test_tolerances_must_be_plain_non_negative_numbers(self):
        for flag in ('--tolerance', '--percent-tolerance'):
            for value in ('-0.01', 'a cent', 'NaN', 'Infinity'):
                with self.subTest(flag=flag, value=value):
                    rc, message = self.check(self.SHOWN, flag + '=' + value)
                    self.assertEqual(rc, 2)
                    self.assertIn(flag, message)

    def test_fixture_applications_are_unchanged_by_the_precision_rules(self):
        base = ('--application', self.f / 'payment/application-04.json', '--lines', self.f / 'payment/lines-04.csv',
                '--sov', self.f / 'payment/sov.csv', '--prior', self.f / 'payment/application-03.json',
                '--changes', self.f / 'changes/CHANGES.csv', '--today', '2026-06-08')
        plain = run('payment_certificate.py', *base)
        self.assertEqual(plain, run('payment_certificate.py', *base, '--tolerance', '0.05', '--percent-tolerance', '0.05'))
        self.assertEqual((plain[0], plain[1]['findings']), (0, []))


class ReviewRound1Precision(Case):
    """Regressions for the independent review of PR 236: strict sources, strict overbilling, nothing accepted silently."""

    def accepted(self, out):
        return [(f['code'], f['ref']) for f in out['findings'] if f['severity'] == 'info']

    def small(self, lines, *extra, prior=None, changes=None, **app):
        data = {'certificate_no': '1', 'currency': 'USD', 'lines': lines}
        data.update(app)
        (self.tmp / 'small.json').write_text(json.dumps(data), encoding='utf-8')
        args = ['--application', self.tmp / 'small.json', '--today', '2026-06-08']
        if prior is not None:
            (self.tmp / 'prior.json').write_text(json.dumps(prior), encoding='utf-8')
            args += ['--prior', self.tmp / 'prior.json']
        if changes is not None:
            (self.tmp / 'changes.csv').write_text(changes, encoding='utf-8')
            args += ['--changes', self.tmp / 'changes.csv']
        return run('payment_certificate.py', *args, *extra)

    LINE = [{'id': '1', 'scheduled_value': '100', 'previous': '0', 'this_period': '50', 'total': '50'}]
    TOLERANCES = ((), ('--tolerance', '0.05'), ('--tolerance', '1000'))

    def strict(self, code, *args, **kwargs):
        for extra in self.TOLERANCES:
            with self.subTest(code=code, extra=extra):
                rc, out = self.small(*args, *extra, **kwargs)
                self.assertEqual(rc, 1)
                self.assertIn(code, codes(out))
                self.assertEqual([f['severity'] for f in out['findings'] if f['code'] == code], ['error'])
                self.assertNotIn('rounding-difference-accepted', codes(out))

    def test_f1_prior_certified_total_is_strict(self):
        self.strict('previous-certificates-differ-from-prior', self.LINE,
                    prior={'lines': [{'id': '1', 'scheduled_value': '100', 'total': '0'}], 'stated': {'earned_less_retainage': '0.03'}},
                    stated={'previous_certificates': '0', 'retainage': '0'})

    def test_f1_approved_changes_against_the_register_are_strict(self):
        register = ('id,status,kind,currency,amount,approved_by,approved_date,approval_source\n'
                    'CO-1,approved,co,USD,0.03,Owner representative,2026-05-01,Signed Change Order 1\n')
        self.strict('approved-changes-differ-from-register', self.LINE, changes=register,
                    contract={'original_sum': '100', 'approved_changes': '0', 'revised_sum': '100'})

    def test_f1_contract_sum_and_scheduled_values_are_strict(self):
        self.strict('scheduled-values-differ-from-contract', self.LINE,
                    contract={'original_sum': '100.03', 'approved_changes': '0', 'revised_sum': '100.03'})
        self.strict('contract-sum-arithmetic', self.LINE,
                    contract={'original_sum': '100', 'approved_changes': '0', 'revised_sum': '100.03'})
        lines = self.LINE + [{'id': '2', 'scheduled_value': '10.03', 'previous': '0', 'this_period': '0', 'total': '0', 'change_id': 'CO-1'}]
        self.strict('change-lines-differ-from-approved-changes', lines,
                    contract={'original_sum': '100', 'approved_changes': '10', 'revised_sum': '110'})
        self.strict('base-lines-differ-from-original-contract', lines,
                    contract={'original_sum': '100.03', 'approved_changes': '10.03', 'revised_sum': '110.06'})

    def test_f1_source_comparisons_are_strict_below_one_cent_too(self):
        # 0.0068 is accepted as display rounding in the application's own arithmetic, never against a source.
        rc, out = self.small(self.LINE, contract={'original_sum': '100.0068', 'approved_changes': '0', 'revised_sum': '100.0068'})
        self.assertEqual((rc, codes(out)), (1, ['scheduled-values-differ-from-contract']))
        rc, out = self.small(self.LINE, prior={'lines': [{'id': '1', 'scheduled_value': '100', 'total': '0.0068'}]})
        self.assertEqual((rc, refs(out, 'previous-differs-from-prior-certificate')), (1, ['1']))
        (self.tmp / 'sov.csv').write_text('id,scheduled_value\n1,100.0068\n', encoding='utf-8')
        rc, out = self.small(self.LINE, '--sov', self.tmp / 'sov.csv', '--tolerance', '0.05')
        self.assertEqual((rc, refs(out, 'scheduled-value-changed')), (1, ['1']))

    def test_f1_line_level_sources_stay_strict_with_a_tolerance(self):
        register = ('id,status,kind,currency,amount,approved_by,approved_date,approval_source\n'
                    'CO-1,approved,co,USD,10,Owner representative,2026-05-01,Signed Change Order 1\n')
        lines = self.LINE + [{'id': '2', 'scheduled_value': '10.03', 'previous': '0', 'this_period': '0', 'total': '0', 'change_id': 'CO-1'}]
        self.strict('change-line-value-differs', lines, changes=register)
        self.strict('previous-differs-from-prior-certificate',
                    [{'id': '1', 'scheduled_value': '100', 'previous': '20.03', 'this_period': '30', 'total': '50.03'}],
                    prior={'lines': [{'id': '1', 'scheduled_value': '100', 'total': '20'}]})

    def test_f2_sub_cent_overbilling_is_an_error_with_or_without_a_tolerance(self):
        over = [{'id': '1', 'scheduled_value': '100', 'previous': '0', 'stored': '0', 'this_period': '100.0068',
                 'total': '100.0068', 'percent': '100.00', 'balance': '-0.0068'}]
        for extra in self.TOLERANCES:
            with self.subTest(extra=extra):
                rc, out = self.small(over, *extra)
                self.assertEqual((rc, refs(out, 'line-overbilled')), (1, ['1']))
                self.assertIn('(100.01%)', next(f['message'] for f in out['findings'] if f['code'] == 'line-overbilled'))
        credit = [{'id': '1', 'scheduled_value': '-100', 'previous': '0', 'this_period': '-100.0068', 'total': '-100.0068'}]
        self.assertEqual(refs(self.small(credit, '--tolerance', '1000')[1], 'line-overbilled'), ['1'])

    def test_f2_binary_noise_at_exactly_100_percent_is_not_overbilling_and_is_counted(self):
        noise = [{'id': '1', 'scheduled_value': '100', 'previous': '0', 'this_period': '100.00000000000001',
                  'total': '100.00000000000001', 'percent': '100.00000000000001'}]
        rc, out = self.small(noise)
        self.assertEqual((rc, codes(out)), (0, ['sub-unit-differences']))
        self.assertIn('total completed and stored within the scheduled value', out['findings'][0]['message'])

    def test_f3_accepted_percent_difference_is_listed(self):
        for percent, extra in (('50.04', ('--percent-tolerance', '0.05')), ('50.01', ()), ('49.99', ())):
            with self.subTest(percent=percent):
                rc, out = self.small([dict(self.LINE[0], percent=percent)], *extra)
                self.assertEqual((rc, self.accepted(out)), (0, [('rounding-difference-accepted', '1')]))
                message = out['findings'][0]['message']
                self.assertIn('percent complete: total 50 ÷ scheduled value 100 = 50.00%%, stated %s%%' % percent, message)
                self.assertIn('The difference of %s percentage point(s) is within the allowance of %s'
                              % (('0.04', '0.05') if extra else ('0.01', '0.01')), message)
        rc, out = self.small([dict(self.LINE[0], percent='50.00')])
        self.assertEqual((rc, out['findings']), (0, []))
        rc, out = self.small([dict(self.LINE[0], percent='50.04')])
        self.assertEqual((rc, refs(out, 'line-percent-arithmetic')), (1, ['1']))

    def test_f3_accepted_sub_cent_amount_is_listed_with_and_without_a_tolerance(self):
        stated = {'retainage': '0', 'previous_certificates': '0', 'current_payment_due': '50.0068'}
        for extra in ((), ('--tolerance', '0.05')):
            with self.subTest(extra=extra):
                rc, out = self.small(self.LINE, *extra, stated=stated)
                self.assertEqual((rc, self.accepted(out)), (0, [('rounding-difference-accepted', 'certificate 1')]))
                message = out['findings'][0]['message']
                self.assertIn('current payment due: recomputed 50, stated 50.0068. The difference of 0.0068 is less than one '
                              'rounding unit (0.01)', message)
                self.assertIn('not verified as correct', message)

    def test_f3_every_accepted_difference_is_listed_and_exact_figures_list_nothing(self):
        lines = [dict(self.LINE[0], total='50.008', balance='49.992', percent='50.02')]
        rc, out = self.small(lines, stated={'total_completed_and_stored': '50.03'})
        self.assertEqual((rc, codes(out)), (1, ['rounding-difference-accepted'] * 2 + ['total-completed-arithmetic']))
        rc, out = self.small(lines, '--tolerance', '0.03', stated={'total_completed_and_stored': '50.03'})
        self.assertEqual((rc, codes(out)), (0, ['rounding-difference-accepted'] * 3))
        self.assertEqual((out['errors'], out['warnings']), (0, 0))
        rc, out = self.small(self.LINE, stated={'total_completed_and_stored': '50.004'})
        self.assertEqual((rc, codes(out)), (0, ['sub-unit-differences']))
        self.assertIn('1 comparison(s)', out['findings'][0]['message'])
        self.assertIn('The largest is 0.004, in "sum of line totals = total completed and stored" at certificate 1', out['findings'][0]['message'])
        rc, out = self.small(self.LINE, stated={'total_completed_and_stored': '50.00'})
        self.assertEqual((rc, out['findings']), (0, []))


class Package(unittest.TestCase):
    SCRIPTS = ('ca_common.py', 'change_orders.py', 'payment_certificate.py', 'schedule_audit.py', 'rfi_submittal_log.py')
    STDLIB = {'argparse', 'csv', 'datetime', 'decimal', 'importlib', 'io', 'json', 'pathlib', 're', 'sys', 'xml', 'zipfile'}

    def test_standard_library_only_and_no_binary_floats(self):
        for name in self.SCRIPTS:
            source = (TOOLS / name).read_text(encoding='utf-8')
            modules = {m.split('.')[0] for m in re.findall(r'^\s*(?:import|from) ([A-Za-z_.]+)', source, re.M)}
            with self.subTest(name=name):
                self.assertTrue(modules <= self.STDLIB, modules - self.STDLIB)
                self.assertIsNone(re.search(r'\bfloat\(', source))
                self.assertNotIn('subprocess', source)
                self.assertNotIn("open(path, 'w", source)

    def test_fixtures_and_tools_name_no_real_party(self):
        banned = re.compile(r'\b(' + '|'.join(('t' + 'gs', 'arbo' + 'real', 'slan' + 'tis', 'indus' + 'trious', 'mpp' + '2p6',
                                               'tal' + 'ler')) + r')\b', re.I)
        paths = [TOOLS / n for n in self.SCRIPTS] + [p for p in FIXTURES.rglob('*') if p.is_file()]
        paths += [p for skill in ('change-order', 'payment-certificate', 'schedule-audit', 'rfi-submittal')
                  for p in (ROOT / 'skills' / skill).rglob('*') if p.is_file()]
        paths += [ROOT / 'docs/records/construction.md', ROOT / 'clusters/construction-administration.json']
        for path in paths:
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertIsNone(banned.search(path.read_text(encoding='utf-8')))

    def test_first_use_templates_support_every_check(self):
        skills = ROOT / 'skills'
        rc, out = run('change_orders.py', '--register', skills / 'change-order/templates/CHANGES.csv')
        self.assertEqual((rc, out['findings'], out['not_checked'][:1]), (0, [], [{'check': 'quote arithmetic', 'reason': 'no quote was supplied'}]))
        self.assertTrue((skills / 'change-order/templates/CHANGES.csv').read_text(encoding='utf-8').startswith(
            (skills / 'project/templates/CHANGES.csv').read_text(encoding='utf-8').strip() + ','))
        rc, out = run('rfi_submittal_log.py', '--rfi', skills / 'rfi-submittal/templates/RFI-LOG.csv',
                      '--submittals', skills / 'rfi-submittal/templates/SUBMITTAL-LOG.csv', '--today', '2026-06-08')
        self.assertEqual((rc, out['findings'], out['not_checked']), (0, [], []))
        record = (ROOT / 'docs/records/construction.md').read_text(encoding='utf-8')
        for path in skills.glob('*/templates/*.csv'):
            if path.parent.parent.name in ('change-order', 'payment-certificate', 'rfi-submittal'):
                with self.subTest(path=path.name):
                    self.assertIn(path.read_text(encoding='utf-8').strip(), record)

    def test_skill_descriptions_fit_the_startup_budget(self):
        for name in ('change-order', 'payment-certificate', 'schedule-audit', 'rfi-submittal'):
            text = (ROOT / 'skills' / name / 'SKILL.md').read_text(encoding='utf-8')
            description = json.loads(re.search(r'^description: (.*)$', text, re.M).group(1))
            with self.subTest(name=name):
                self.assertTrue(130 <= len(description) <= 150, len(description))

    def test_text_output_marks_hard_flags_and_unrun_checks(self):
        done = subprocess.run([sys.executable, '-I', str(TOOLS / 'rfi_submittal_log.py'), '--rfi',
                               str(FIXTURES / 'logs/RFI-LOG-issues.csv'), '--today', '2026-06-08'],
                              capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(done.returncode, 1)
        self.assertIn('HARD FLAG possible-change [RFI-008]', done.stdout)
        self.assertIn('NOT CHECKED submittal log: no submittal log was supplied', done.stdout)
        self.assertIn('A check that did not run is not a pass.', done.stdout)
        self.assertEqual(done.stderr, '')


if __name__ == '__main__':
    unittest.main()
