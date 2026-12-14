"""Focused checks for tools/validators/discovery_sources.py on the synthetic discovery example."""
import csv
import io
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
            ('path as supplied label', 'S001', dict(url='supplied:/Users/x/file.pdf', canonical_url='supplied:/Users/x/file.pdf'), 'never a path'),
        ]
        for name, row_id, change, expected in mutations:
            with self.subTest(name):
                self.save(original)
                self.edit(row_id, **change)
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

    def test_text_dir(self):
        texts = self.tmp / 'text'
        texts.mkdir()
        (texts / 'S001.txt').write_text('The method “estimates\n reverberation  time for **shoebox** rooms”. Sec. 5 Table 2: 4.0x. '
                                        'Sec. 6: evaluated on [rectangular](https://example.org) rooms only', encoding='utf-8')
        code, out = run(self.scope, '--text-dir', texts)
        self.assertEqual(code, 0, out)
        self.assertIn('not checked against text', out)
        (texts / 'S001.txt').write_text('A different page entirely', encoding='utf-8')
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
