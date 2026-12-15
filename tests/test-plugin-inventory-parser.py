import unittest
from plugin_inventory import validate

EXPECTED = {'Skills': {'alpha', 'beta'}, 'Agents': {'worker'},
            'Hooks': {'SessionStart', 'PostToolUse'}, 'MCP servers': {'norma'}}
PLAIN = "  Skills (2)  alpha, beta\n  Agents (1)  worker\n  Hooks (2)  SessionStart, PostToolUse\n  MCP servers (1)"
CURRENT = PLAIN.replace('PostToolUse', 'PostToolUse  (harness-only — no model context cost)').replace(
    'MCP servers (1)', 'MCP servers (1)  norma  (tool schemas resolved at runtime; not counted)')


class InventoryParser(unittest.TestCase):
    def test_legacy_count_only_mcp(self):
        validate(PLAIN, EXPECTED)

    def test_current_descriptive_suffixes(self):
        validate(CURRENT, EXPECTED)

    def test_names_are_order_independent(self):
        validate(CURRENT.replace('SessionStart, PostToolUse', 'PostToolUse, SessionStart'), EXPECTED)

    def test_wrong_inventory_rejected(self):
        mutations = [
            ('Skills (2)', 'Skills (3)'), ('Agents (1)', 'Agents (0)'),
            ('Hooks (2)', 'Hooks (1)'), ('MCP servers (1)', 'MCP servers (2)'),
            ('alpha, beta', 'alpha, gamma'), ('alpha, beta', 'alpha, alpha'),
            ('worker', 'README'), ('SessionStart, PostToolUse', 'SessionStart, Stop'),
            ('norma  (', 'other  ('), ('worker', 'worker, intruder'),
            ('Hooks (2)', 'Hooks (2junk)'), ('PostToolUse  (', 'PostToolUse evil  ('),
            ('MCP servers (1)', 'MCP servers (1) unexpected'),
        ]
        for before, after in mutations:
            with self.subTest(before=before, after=after), self.assertRaises(ValueError):
                validate(CURRENT.replace(before, after), EXPECTED)

    def test_missing_and_duplicate_rows_rejected(self):
        for line in CURRENT.splitlines():
            with self.subTest(line=line), self.assertRaises(ValueError):
                validate(CURRENT.replace(line, ''), EXPECTED)
            with self.subTest(duplicate=line), self.assertRaises(ValueError):
                validate(CURRENT + '\n' + line, EXPECTED)


if __name__ == '__main__':
    unittest.main()
