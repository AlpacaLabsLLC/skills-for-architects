"""Focused checks for tools/validators/discovery_sources.py on the synthetic discovery example."""
import csv
import io
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools/validators/discovery_sources.py'
EXAMPLE = ROOT / 'skills/discovery-research/examples/synthetic-room-acoustics/room-acoustics-estimation'


def run(*args):
    done = subprocess.run([sys.executable, '-I', str(TOOL), *map(str, args)], capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr


class DiscoverySourcesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.scope = self.tmp / 'room-acoustics-estimation'
        shutil.copytree(EXAMPLE, self.scope)

    def rows(self):
        with open(self.scope / 'sources.csv', newline='', encoding='utf-8') as handle:
            return list(csv.DictReader(handle))

    def save(self, rows, eol='\r\n'):
        buffer = io.StringIO(newline='')
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), lineterminator=eol)
        writer.writeheader()
        writer.writerows(rows)
        (self.scope / 'sources.csv').write_bytes(buffer.getvalue().encode('utf-8'))

    def edit(self, row_id, **changes):
        rows = self.rows()
        next(r for r in rows if r['id'] == row_id).update(changes)
        self.save(rows)

    def assert_fails(self, text):
        code, out = run(self.scope)
        self.assertEqual(code, 1, out)
        self.assertIn(text, out)

    def test_example_is_clean(self):
        code, out = run(self.scope)
        self.assertEqual(code, 0, out)
        self.assertIn('0 errors, 0 warnings', out)
        self.assertIn('14 logged attempts by type', out)

    def test_ledger_rules(self):
        rows = self.rows()
        self.save(rows, eol='\n')
        self.assert_fails('CRLF')
        self.save(rows)
        (self.scope / 'sources.csv').write_bytes((self.scope / 'sources.csv').read_bytes().replace(b'source_type', b'type'))
        self.assert_fails('exact 15-column header')

    def test_row_rules(self):
        original = self.rows()
        mutations = [
            ('duplicate canonical', 'S003', dict(canonical_url='https://code.example.org/example-org/roomsim/'), 'canonical_url duplicates S002'),
            ('duplicate id', 'S003', dict(id='S002'), 'duplicate id'),
            ('bad access', 'S003', dict(access_level='read'), 'access_level'),
            ('snippet over cap', 'S007', dict(confidence='medium'), 'capped at low'),
            ('partial over cap', 'S004', dict(confidence='high'), 'capped at medium'),
            ('blocked with claim', 'S006', dict(claim_extracted='[1] x'), 'blocked rows must have empty'),
            ('blocked without reason', 'S006', dict(notes='login wall'), "blocked: <reason>"),
            ('unverified not blocked', 'S003', dict(confidence='unverified'), 'only for blocked'),
            ('excerpt missing', 'S001', dict(locator_or_excerpt='[1] Abstract: "a"; [2] Sec. 5: "b"'), 'do not match claim numbers'),
            ('excerpt too long', 'S001', dict(locator_or_excerpt='[1] Abstract: "' + ' '.join(['word'] * 26) + '"; [2] Sec. 5: "b"; [3] Sec. 6: "c"'), 'limit 25'),
            ('excerpt unquoted', 'S001', dict(locator_or_excerpt='[1] Abstract; [2] Sec. 5: "b"; [3] Sec. 6: "c"'), 'non-empty quoted excerpt'),
            ('bad date', 'S001', dict(retrieved='2026-13-40'), 'real YYYY-MM-DD'),
            ('trailing slash', 'S003', dict(canonical_url='https://acoustics-app.example.com/pricing/'), 'must be normalized'),
            ('bare host slash', 'S007', dict(canonical_url='https://other-app.example.com/'), 'must be normalized'),
            ('blocked one route', 'S006', dict(notes='blocked: paywall; tried: fetch of the landing page'), 'at least two routes'),
            ('blocked bad reason', 'S006', dict(notes='blocked: sad; tried: a + b'), "blocked: <reason>; tried:"),
            ('oss published without release', 'S002', dict(published='2026-11-02'), None),
            ('path as supplied label', 'S001', dict(url='supplied:/Users/x/file.pdf', canonical_url='supplied:/Users/x/file.pdf'), 'never a path'),
        ]
        for name, row_id, change, expected in mutations:
            with self.subTest(name):
                self.save(original)
                self.edit(row_id, **change)
                if expected is None:
                    code, out = run(self.scope)
                    self.assertEqual(code, 0, out)
                    self.assertIn("'release: <tag>'", out)
                else:
                    self.assert_fails(expected)

    def test_summary_citations(self):
        summary = self.scope / 'summary.md'
        text = summary.read_text(encoding='utf-8')
        for name, bad, expected in [('missing claim', text + '\nS001[9]\n', 'has no claim [9]'),
                                    ('missing row', text + '\nS099[1]\n', 'no such ledger row'),
                                    ('blocked claim', text + '\nS006[1]\n', 'has no claim [1]'),
                                    ('unknown scope', text + '\nother-scope/S001[1]\n', 'cannot resolve scope'),
                                    ('range', text + '\nS001[1-2]\n', 'malformed claim citation')]:
            with self.subTest(name):
                summary.write_text(bad, encoding='utf-8')
                self.assert_fails(expected)
        summary.write_text(text.replace('Knowledge gaps:', 'Gaps:'), encoding='utf-8')
        self.assert_fails('Knowledge gaps:')

    def summary_edit(self, old, new):
        path = self.scope / 'summary.md'
        text = path.read_text(encoding='utf-8')
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding='utf-8')

    def test_coverage_and_sections(self):
        self.summary_edit('| article | 1 | 1 | 0 | 0 | 0 | 2 | 2 | 2 | yes |', '| article | 1 | 1 | 0 | 0 | 0 | 3 | 2 | 2 | yes |')
        self.assert_fails("coverage row 'article' must read")
        self.setUp()
        self.summary_edit('| paper | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 2 | no |', '| paper | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 2 | yes |')
        self.assert_fails("is 'no', summary says 'yes'")
        self.setUp()
        self.summary_edit('| paper | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 2 | no |', '| paper | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | yes |')
        self.assertEqual(run(self.scope)[0], 0)  # a lowered target recomputes consistently
        self.setUp()
        self.summary_edit('Only articles reached the target; paper, oss and app fell short on this budget. The oss row rests on an API record and a README head, so it is shallow.',
                          'The oss target was met.')
        self.assert_fails('says the oss target is met')
        self.setUp()
        self.summary_edit('Only articles reached the target; paper, oss and app fell short on this budget. The oss row rests on an API record and a README head, so it is shallow.',
                          'Coverage targets were met.')
        self.assert_fails('says the coverage target is met')
        self.setUp()
        self.summary_edit('| article | 1 | 1 | 0 | 0 | 0 | 2 | 2 | 2 | yes |\n', '')
        self.assert_fails("no row for source type 'article'")
        self.setUp()
        self.summary_edit('## Supplied context', '## Background')
        self.assert_fails("missing required section '## Supplied Context'")
        self.setUp()
        path = self.scope / 'summary.md'
        path.write_text(re.sub(r'(## Supplied context\n).*?(## Open questions)', r'\1\n\2', path.read_text(encoding='utf-8'), flags=re.S),
                        encoding='utf-8')
        self.assert_fails("section '## Supplied Context' is empty")

    def test_independence(self):
        self.summary_edit('| paper | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 2 | no |', '| paper | 1 | 0 | 0 | 0 | 1 | 1 | 2 | 2 | no |')
        self.assert_fails('independent 2 exceeds counted 1')
        self.setUp()
        self.summary_edit('| app | 1 | 0 | 0 | 1 | 0 | 1 | 0 | 2 | no |', '| app | 1 | 0 | 0 | 1 | 0 | 1 | 1 | 2 | no |')
        self.assert_fails('independent 1 exceeds counted 1 minus 1 rows tagged')
        self.setUp()
        self.summary_edit('| article | 1 | 1 | 0 | 0 | 0 | 2 | 2 | 2 | yes |', '| article | 1 | 1 | 0 | 0 | 0 | 2 | 0 | 2 | yes |')
        self.assert_fails("say 'met, vendor-only'")
        self.summary_edit('The oss row rests', 'Articles: met, vendor-only. The oss row rests')
        code, out = run(self.scope)
        self.assertEqual(code, 0, out)
        self.setUp()
        self.summary_edit('| article | 1 | 1 | 0 | 0 | 0 | 2 | 2 | 2 | yes |', '| article | 1 | 1 | 0 | 0 | 0 | 2 | 2 | yes |')
        self.assert_fails("coverage row 'article' must read")

    def test_api_only_rows_are_not_full(self):
        self.edit('S002', access_level='full', confidence='high',
                  locator_or_excerpt='[1] API stargazers_count: "1204"; [2] API pushed_at: "2026-11-02T09:14:00Z"; '
                                     '[3] API license.spdx_id: "MIT"; [4] API description: "shoebox rooms, per-octave RT60"; '
                                     '[5] API archived: "false"')
        self.assert_fails('an API record alone is abstract')

    def test_log_receipt_and_redaction(self):
        log = self.scope / 'notes' / 'queries.md'
        text = log.read_text(encoding='utf-8')
        log.write_text(text.replace('; Skill revision: 0000000 (synthetic).', '.'), encoding='utf-8')
        code, out = run(self.scope)
        self.assertEqual(code, 0, out)
        self.assertIn('names no', out)
        log.write_text(text.replace('`reverberation time estimation small room fast method`', '[redacted]'), encoding='utf-8')
        code, out = run(self.scope)
        self.assertEqual(code, 0, out)
        self.assertIn("'[redacted]' appears but no 'Redaction:", out)
        lines = log.read_text(encoding='utf-8').splitlines()
        lines.insert(1, 'Redaction: 2026-12-14, n1')
        log.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        code, out = run(self.scope)
        self.assertNotIn('appears but', out)
        self.assertIn('1 redacted markers', out)

    def test_blocked_attempt_cap(self):
        self.edit('S006', notes='blocked: paywall; tried: a + b + c + d + e. Nothing usable.')
        code, out = run(self.scope)
        self.assertEqual(code, 0, out)
        self.assertIn('5 routes tried; the cap is 4', out)

    def test_index_findings_supplied_context_and_terms(self):
        index = self.tmp / 'README.md'
        shutil.copy(EXAMPLE.parent / 'README.md', index)
        text = index.read_text(encoding='utf-8')

        def check(body, *extra):
            index.write_text(body, encoding='utf-8')
            return run(self.scope, '--index', index, *extra)

        code, out = check(text)
        self.assertEqual(code, 0, out)
        self.assertIn('2 numbered findings checked', out)
        cases = [('uncited finding', text.replace('Rests on room-acoustics-estimation/S003[2] and room-acoustics-estimation/S003[3], ', 'Rests on the vendor page, '),
                  'finding 2: cites no <scope-slug>/S###[n]'),
                 ('unscoped id', text.replace('room-acoustics-estimation/S003[3]', 'S003[3]'), 'index citations must read'),
                 ('missing claim', text.replace('S003[3]', 'S003[9]'), 'has no claim [9]'),
                 ('missing row', text.replace('S003[3]', 'S099[1]'), 'no such ledger row'),
                 ('no findings', text.replace('## Findings', '## Notes'), "no numbered '## Findings'"),
                 ('no supplied', text.replace('## Supplied context', '## Background'), "no '## Supplied context'")]
        for name, body, expected in cases:
            with self.subTest(name):
                code, out = check(body)
                self.assertEqual(code, 1, out)
                self.assertIn(expected, out)
        with self.subTest('supplied term'):
            code, out = check(text.replace('Rests on room', 'Alex Example says so. Rests on room', 1), '--supplied-terms', 'Alex Example')
            self.assertEqual(code, 1, out)
            self.assertIn("supplied term 'Alex Example'", out)

    def test_ua_retry_api_bundles_and_budget(self):
        self.edit('S004', notes=self.rows()[3]['notes'] + ' route: ua-retry')
        code, out = run(self.scope)
        self.assertEqual(code, 0, out)
        self.assertIn('needs the exact string recorded', out)
        self.edit('S004', notes=self.rows()[3]['notes'] + ' ua-retry [UA: Mozilla/5.0 (X11; Linux x86_64) Gecko/20100101 Firefox/130.0]')
        code, out = run(self.scope)
        self.assertNotIn('needs the exact string', out)
        self.edit('S002', locator_or_excerpt='[1] API stargazers_count | forks_count | open_issues_count: "1204 | 88 | 3"; '
                                             '[2] API pushed_at: "2026-11-02T09:14:00Z"; [3] API license.spdx_id: "MIT"; '
                                             '[4] README, Features: "shoebox rooms, per-octave RT60"; [5] API archived: "false"')
        code, out = run(self.scope)
        self.assertIn('bundles 3 API fields in one claim', out)
        log = self.scope / 'notes' / 'queries.md'
        text = log.read_text(encoding='utf-8')
        log.write_text(text.replace('Budget: 14 (', 'Budget: 12 ('), encoding='utf-8')
        self.assert_fails('14 logged attempts exceed the stated allowance 12')
        log.write_text(text.replace('Budget: 14 (', 'Budget: 12 (').replace('\nBudget', '\nPass 2 budget: 2 (authorized by the user)\nBudget'),
                       encoding='utf-8')
        code, out = run(self.scope)
        self.assertNotIn('exceed the stated allowance', out)
        log.write_text('\n'.join(l for l in text.splitlines() if 'Budget:' not in l) + '\n', encoding='utf-8')
        code, out = run(self.scope)
        self.assertIn("no 'Budget: <n>' line", out)

    def test_pairing_warnings_and_listing(self):
        rows = self.rows()
        s1 = next(r for r in rows if r['id'] == 'S001')
        s1['locator_or_excerpt'] = ('[1] Sec. 6: "evaluated on rectangular rooms only"; [2] Abstract: "estimates reverberation '
                                    'time for shoebox rooms"; [3] Sec. 5, Table 2: "4.0x faster than the baseline"')
        self.save(rows)
        code, out = run(self.scope)
        self.assertEqual(code, 0, out)
        self.assertIn('check for a swapped pair', out)
        code, out = run(self.scope, '--pairs')
        self.assertIn('claim:   Accuracy was checked only on rectangular rooms.', out)
        self.assertIn('excerpt: "evaluated on rectangular rooms only"', out)

    def test_text_dir(self):
        texts = self.tmp / 'text'
        texts.mkdir()
        (texts / 'S001.txt').write_text('The method “estimates\n reverberation  time for **shoebox** rooms”. Sec. 5 Table 2: 4.0x faster than the baseline. '
                                        'Sec. 6: evaluated on [rectangular](https://example.org) rooms only', encoding='utf-8')
        code, out = run(self.scope, '--text-dir', texts)
        self.assertEqual(code, 0, out)
        self.assertIn('text-checked for 1 rows; 5 rows had no', out)
        (texts / 'S001.txt').write_text('A different page entirely', encoding='utf-8')
        (texts / 'S002.json').write_text('{"stargazers_count": 1204, "pushed_at": "2026-11-02T09:14:00Z", "license": '
                                         '{"spdx_id": "MIT"}, "archived": false}', encoding='utf-8')
        self.assert_fails_with_text(texts)

    def assert_fails_with_text(self, texts):
        code, out = run(self.scope, '--text-dir', texts)
        self.assertEqual(code, 1, out)
        self.assertIn('not found in S001.txt', out)

    def test_two_scopes_report_shared_sources(self):
        other = self.tmp / 'second-scope'
        shutil.copytree(self.scope, other)
        code, out = run(self.scope, other)
        self.assertEqual(code, 0, out)
        self.assertIn('shared source https://code.example.org/example-org/roomsim: ', out)
        self.assertIn('room-acoustics-estimation/S002', out)
        self.assertIn('second-scope/S002', out)

    def test_read_only(self):
        before = {p: p.read_bytes() for p in self.scope.rglob('*') if p.is_file()}
        run(self.scope)
        self.assertEqual(before, {p: p.read_bytes() for p in self.scope.rglob('*') if p.is_file()})

    def test_usage_errors(self):
        code, _ = run(self.tmp / 'nowhere')
        self.assertEqual(code, 2)


if __name__ == '__main__':
    unittest.main(verbosity=1)
