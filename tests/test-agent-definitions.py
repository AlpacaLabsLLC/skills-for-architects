"""Static role/package contracts, not live delegation acceptance."""
import importlib.util
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('categories', ROOT / 'tools/validators/validate-categories.py')
categories = importlib.util.module_from_spec(spec)
spec.loader.exec_module(categories)
NAMES = {'site-researcher', 'zoning-analyst', 'space-programmer', 'materials-researcher',
         'document-specialist', 'rhino-modeler', 'project-records-specialist'}


def validate_roles(root):
    components, _ = categories.validate(root)
    rows = {k: v for k, v in components.items() if v['category'] == 'agents'}
    assert set(rows) == {'agent:' + n for n in NAMES}
    guide = (root / 'docs/agents.md').read_text(encoding='utf-8')
    for key, row in rows.items():
        path = root / row['path']
        text = path.read_text(encoding='utf-8')
        assert text.startswith('---\n')
        front, body = text[4:].split('\n---\n', 1)
        # The deliberately small portable subset is two scalar YAML fields.
        fields = dict(line.split(': ', 1) for line in front.splitlines())
        assert set(fields) == {'name', 'description'}
        assert fields['name'] == path.stem == key.removeprefix('agent:')
        assert re.fullmatch('[a-z]+(?:-[a-z]+)*', fields['name'])
        assert isinstance(json.loads(fields['description']), str) and json.loads(fields['description']).strip()
        for heading in ('Assignment', 'Skills and procedures', 'Tool prerequisites and unsupported hosts', 'Deliverable and stop condition'):
            assert '\n## ' + heading + '\n' in body
        for phrase in ('Do not delegate', 'host enforces permissions', 'absent or denied',
                       'Without native delegation', 'must not claim a specialist was spawned',
                       'passed, failed and not checked'):
            assert phrase in body, (path, phrase)
        links = re.findall(r'\]\(([^)]+)\)', body)
        for link in links:
            target = (path.parent / link.split('#')[0]).resolve()
            assert target.is_relative_to(root.resolve()) and target.is_file(), (path, link)
        skill_links = {str((path.parent / link).resolve().relative_to(root.resolve()))
                       for link in links if link.endswith('/SKILL.md')}
        assert skill_links == {components[d]['path'] for d in row['dependencies']}
        for dependency in row['dependencies']:
            assert (root / components[dependency]['path']).with_name('host-contract.json').is_file()
        assert '../' + row['path'] in guide
    assert '7 on-demand agent definitions' in (root / 'README.md').read_text(encoding='utf-8')
    assert not (root / 'workflows').exists()
    assert all(r['category'] != 'workflows' for r in components.values())
    assert len([r for r in components.values() if r['category'] == 'skills']) == 67
    assert 'No Codex agent registration is claimed' in guide
    assert 'Shipped 1.5.4 removed the former pack' in guide
    assert 'prose alone is not a sandbox' in guide
    assert 'agents' not in json.loads((root / '.codex-plugin/plugin.json').read_text())


class AgentDefinitions(unittest.TestCase):
    def test_source_contract(self):
        validate_roles(ROOT)

    def package(self):
        tmp = tempfile.TemporaryDirectory(prefix='as-agent-package-')
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name) / 'package'
        # Export declared public resource roots, not Git metadata or private evals.
        root.mkdir()
        for name in ('agents', 'docs', 'skills', 'corpus', 'schema', 'clusters', 'tools',
                     'studio', 'rules', 'hooks', 'mcp', 'tests', '.claude-plugin', '.codex-plugin'):
            shutil.copytree(ROOT / name, root / name, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy2(ROOT / 'README.md', root)
        return root

    def test_export_outside_git(self):
        root = self.package()
        assert not (root / '.git').exists()
        validate_roles(root)

    def test_missing_definition_is_rejected(self):
        root = self.package()
        (root / 'agents/site-researcher.md').unlink()
        with self.assertRaises(ValueError):
            validate_roles(root)

    def test_unknown_dependency_is_rejected(self):
        root = self.package()
        path = root / 'corpus/components.json'
        data = json.loads(path.read_text())
        next(r for r in data['components'] if r['category'] == 'agents')['dependencies'] = ['skill:missing']
        path.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            validate_roles(root)

    def test_missing_permission_boundary_is_rejected(self):
        root = self.package()
        path = root / 'agents/site-researcher.md'
        path.write_text(path.read_text().replace('host enforces permissions', 'role grants access'))
        with self.assertRaises(AssertionError):
            validate_roles(root)

    def test_broken_reference_is_rejected(self):
        root = self.package()
        path = root / 'agents/site-researcher.md'
        path.write_text(path.read_text().replace('../docs/geographic-applicability.md', '../docs/absent.md'))
        with self.assertRaises(AssertionError):
            validate_roles(root)


if __name__ == '__main__':
    unittest.main()
