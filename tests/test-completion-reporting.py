"""Check completion guidance and required package closure, not user-workflow success."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('completion_capabilities', ROOT / 'tools/validators/capabilities.py')
capabilities = importlib.util.module_from_spec(spec)
spec.loader.exec_module(capabilities)


class CompletionReporting(unittest.TestCase):
    def test_shared_reference_distinguishes_evidence_and_completion(self):
        text = (ROOT / 'docs/completion-reporting.md').read_text()
        for phrase in ('Source data', 'Arch Studio instructions', 'Host operations', 'Outputs',
                       'Validation', 'Unresolved items', 'Canonical writes', 'Full completion',
                       'Partial or blocked', 'Instructions delivered', 'Use product-cut-sheet',
                       '2 of 3', 'write outcome is unknown', 'machine-contract fields'):
            self.assertIn(phrase, text)
        for file in ('docs/host-harness-contract.md', 'docs/host-adapters.md', 'skills/studio/SKILL.md'):
            self.assertIn('completion-reporting.md', (ROOT / file).read_text())

    def test_not_checked_is_never_a_pass_and_the_brief_decides(self):
        rule = (ROOT / 'rules/check-results.md').read_text(encoding='utf-8')
        report = (ROOT / 'docs/completion-reporting.md').read_text(encoding='utf-8')
        for text in (rule, report):
            flat = ' '.join(text.split())
            self.assertRegex(flat, r'Not checked is never (a pass|counted as passed)')
            self.assertIn('no data', flat)
            self.assertRegex(flat, r'consistent with itself but misses the brief \**fails')
        self.assertIn('## Check results', report)
        self.assertIn('../rules/check-results.md', report)
        self.assertIn('./check-results.md', (ROOT / 'rules/README.md').read_text(encoding='utf-8'))

    def test_schedule_and_ffe_skills_report_check_results_against_the_brief(self):
        for name in ('drawing-quantity-extract', 'lighting-report-extract', 'schedule-quantity-reconcile',
                     'master-schedule', 'ffe-spec-book', 'spec-writer', 'product-audit'):
            with self.subTest(skill=name):
                text = (ROOT / 'skills' / name / 'SKILL.md').read_text(encoding='utf-8')
                linked = [part for part in text.split('\n\n') if 'completion-reporting.md#check-results' in part]
                self.assertEqual(len(linked), 1)
                for phrase in ('brief', 'not checked', 'fail'):
                    self.assertIn(phrase, ' '.join(linked[0].split()))

    def test_every_declared_critical_capability_requires_the_same_reference(self):
        definitions = capabilities.definitions(ROOT)
        components = json.loads((ROOT / 'corpus/components.json').read_text())['components']
        self.assertEqual({row['id'] for row in definitions},
                         {row['id'] for row in components if row.get('capability')})
        for row in definitions:
            with self.subTest(component=row['id']):
                self.assertIn('docs/completion-reporting.md', row['references'])
                self.assertNotIn('docs/completion-reporting.md', [r['path'] for r in row.get('conditionalReferences', [])])
        capabilities.generate(ROOT)

    def test_missing_or_undeclared_reporting_resource_fails_package_validation(self):
        with tempfile.TemporaryDirectory(prefix='as-completion-') as tmp:
            root = Path(tmp) / 'package'
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('.git', '__pycache__', '.DS_Store'))
            registry = root / 'corpus/components.json'
            original = registry.read_text()
            document = json.loads(original)
            row = next(r for r in document['components'] if r['id'] == 'skill:ffe-spec-book')
            row['capability']['references'].remove('docs/completion-reporting.md')
            registry.write_text(json.dumps(document))
            with self.assertRaisesRegex(ValueError, 'required host references'):
                capabilities.definitions(root)
            registry.write_text(original)
            (root / 'docs/completion-reporting.md').unlink()
            with self.assertRaises(ValueError):
                capabilities.definitions(root)


if __name__ == '__main__':
    unittest.main()
