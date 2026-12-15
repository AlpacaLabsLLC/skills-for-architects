"""Validate CLI inventory; descriptive suffixes are not components."""
import json
from pathlib import Path
import re
import sys


def expected_inventory(root):
    components = json.loads((root / 'corpus/components.json').read_text())['components']
    return {
        'Skills': {c['id'].split(':', 1)[1] for c in components if c['category'] == 'skills'},
        'Agents': {c['id'].split(':', 1)[1] for c in components if c['category'] == 'agents'},
        'Hooks': set(json.loads((root / 'hooks/claude-hooks.json').read_text())['hooks']),
        'MCP servers': set(json.loads((root / 'mcp/plugin-servers.json').read_text())['mcpServers']),
    }


def validate(text, expected):
    for label, names in expected.items():
        lines = [line for line in text.splitlines() if re.match(r'^  ' + re.escape(label) + r'\b', line)]
        if len(lines) != 1:
            raise ValueError(f'{label}: expected exactly one inventory row')
        match = re.fullmatch(r'  ' + re.escape(label) + r' \((\d+)\)(?:  (.*))?', lines[0])
        if not match or int(match[1]) != len(names):
            raise ValueError(f'{label}: wrong or malformed count')
        payload = match[2] or ''
        # Current CLI appends a parenthesized description after two spaces.
        payload = re.sub(r'  \([^\r\n]*\)$', '', payload)
        if not payload and label == 'MCP servers':
            continue  # Older CLI prints only MCP count; this never proves a connection.
        entries = payload.split(', ')
        if len(entries) != len(names) or set(entries) != names:
            raise ValueError(f'{label}: missing, duplicate or unexpected component names')


if __name__ == '__main__':
    validate(sys.stdin.read(), expected_inventory(Path(__file__).resolve().parents[1]))
    print('PASS: installed skill/agent names, hook events and MCP inventory')
