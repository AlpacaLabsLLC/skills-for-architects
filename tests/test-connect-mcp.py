"""Contract coverage, not evidence of a live third-party MCP connection."""
import json
from pathlib import Path
import re
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[1]


class ConnectMCPContracts(unittest.TestCase):
    def test_declaration_and_membership(self):
        text = (ROOT / 'skills/connect-mcp/SKILL.md').read_text()
        meta = yaml.safe_load(text.split('---', 2)[1])
        self.assertEqual(meta['name'], 'connect-mcp')
        self.assertTrue(130 <= len(meta['description']) <= 150)
        registry = json.loads((ROOT / 'corpus/components.json').read_text())
        component = next(c for c in registry['components'] if c['id'] == 'skill:connect-mcp')
        self.assertEqual(component['capability']['description'], meta['description'])
        cluster = json.loads((ROOT / 'clusters/firm-operations.json').read_text())
        self.assertEqual(cluster['members'].count('skill:connect-mcp'), 1)
        hosts = json.loads((ROOT / 'corpus/host-contracts.json').read_text())
        self.assertEqual(hosts['components']['skill:connect-mcp'], 'skills/connect-mcp/host-contract.json')
        contract = json.loads((ROOT / hosts['components']['skill:connect-mcp']).read_text())
        output = next(m for m in contract['modes'] if m['mode'] == 'file-output')
        self.assertTrue({'file.read', 'file.write'} <= set(output['required']))
        self.assertEqual(contract['owned_records'], [])

    def test_secret_and_mutation_boundaries(self):
        text = (ROOT / 'skills/connect-mcp/SKILL.md').read_text()
        for invariant in (
            'Never request tokens or API keys in chat',
            'Never place secrets in command arguments, shell history, logs, screenshots',
            'committed `.mcp.json` or other repo files',
            'Inspect `.gitignore` and actual tracked status',
            'git check-ignore', 'git ls-files',
            'Do not put secrets into any repo file even if ignored',
            'show the exact destination', 'redacted configuration diff or command',
            'guard against stale writes', 'freshly read back',
            'revoke or rotate', 'verify the selected host\'s actual interpolation behavior',
        ):
            with self.subTest(invariant=invariant):
                self.assertIn(invariant, text)

    def test_verification_and_separation(self):
        text = (ROOT / 'skills/connect-mcp/SKILL.md').read_text()
        for invariant in (
            'local stdio', 'remote HTTP', 'OAuth', 'claude mcp add', 'codex mcp add',
            'Gemini CLI', 'Google Antigravity',
            'Never claim connected without an actual host check',
            'actual tool discovery', 'no tools', 'only resources or prompts',
            'configured but unverified', 'authentication pending',
            'Do not use a write tool as a smoke test',
            'Scaffold only when requested', 'do not replace Norma',
            'alter plugin server manifests',
        ):
            with self.subTest(invariant=invariant):
                self.assertIn(invariant, text)
        self.assertNotIn('~/', text)

    def test_codex_setup_matches_registered_hook(self):
        plugin = json.loads((ROOT / '.codex-plugin/plugin.json').read_text())
        hooks = json.loads((ROOT / plugin['hooks']).read_text())['hooks']
        row = next(line for line in (ROOT / 'docs/setups.md').read_text().splitlines()
                   if line.startswith('| Codex |'))
        for group in hooks['SessionStart']:
            for hook in group['hooks']:
                name = re.search(r'/hooks/([^/"\\]+)\.sh', hook['command']).group(1)
                self.assertIn(f'`{name}`', row)
        self.assertIn('trust-gated', row)
        self.assertIn('none of the Claude Code `project-check`', row)
        self.assertNotIn('no Arch Studio lifecycle hooks', row)

    def test_current_skill_counts_match_registry(self):
        registry = json.loads((ROOT / 'corpus/components.json').read_text())
        count = sum(c['category'] == 'skills' for c in registry['components'])
        current_statements = {
            'README.md': r'Start with the (\d+) bundled skills',
            'rules/terminology.md': r'currently contains (\d+) skills',
            'docs/basic-workflow.md': r'Start with the (\d+) bundled skills',
            'docs/editions.md': r'[Aa]ll (\d+) skills',
            'docs/agents.md': r'Skills total (\d+)',
            'skills/start/SKILL.md': r'separate from the (\d+) skills',
        }
        for path, pattern in current_statements.items():
            with self.subTest(path=path):
                match = re.search(pattern, (ROOT / path).read_text())
                self.assertIsNotNone(match)
                self.assertEqual(int(match.group(1)), count)

    def test_setups_coverage_and_limits(self):
        text = (ROOT / 'docs/setups.md').read_text()
        for invariant in ('## 1. Zero-CLI', '## 2. CLI / IDE', '## 3. CLI + Agent Orchestration',
                          'macOS', 'Windows', 'Google Workspace', 'Microsoft 365',
                          'Skills and the Norma index, connected with no login, through `gemini-extension.json`; no lifecycle hooks',
                          'Self-Hosted', 'not an installer or capability verified',
                          'fully zero-terminal Arch Studio installation in the panel is not established'):
            with self.subTest(invariant=invariant):
                self.assertIn(invariant, text)
        self.assertNotIn('\u2014', text)
        for invariant in ('only public self-serve edition today',
                          'Arch Studio for Firms is an invitation-only private pilot',
                          'Slack + firm MCP environment', 'commercial enterprise agreement',
                          'no public self-serve Cloud signup', 'hello@alpa.llc',
                          'Existing legacy Hosted MCP preview users should migrate to OSS',
                          'editions.md#plugin-only-workflows-rhino'):
            with self.subTest(invariant=invariant):
                self.assertIn(invariant, text)
        self.assertNotIn('editions.md#choose-one-connection', text)
        self.assertNotIn("service's current onboarding", text)
        self.assertNotIn('Pair this arrangement with Hosted Arch Studio (Cloud)', text)
        self.assertIn('(docs/setups.md)', (ROOT / 'README.md').read_text())


if __name__ == '__main__':
    unittest.main()
