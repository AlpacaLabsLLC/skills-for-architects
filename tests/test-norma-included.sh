#!/usr/bin/env bash
# The plugin's Norma connection and the text about it. Reads files only: no connection, no search, no install.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import json
import re
from pathlib import Path

ADDRESS = 'https://mcp.normaindex.com'
ANONYMOUS = {'Authorization': 'Bearer anonymous'}  # public and the same for everyone, not a credential
read = lambda path: Path(path).read_text(encoding='utf-8')

for manifest in ('.claude-plugin/plugin.json', '.codex-plugin/plugin.json'):
    declared = json.loads(read(manifest))['mcpServers']
    assert declared == './mcp/plugin-servers.json', manifest
    # Claude Code reads headers; Codex drops it silently and reads http_headers. Both are needed for no login.
    assert json.loads(read(declared)) == {'mcpServers': {'norma': {
        'type': 'http', 'url': ADDRESS, 'headers': ANONYMOUS, 'http_headers': ANONYMOUS}}}
# Gemini CLI reads this file; agy plugin install copies the server from it.
assert json.loads(read('gemini-extension.json'))['mcpServers'] == {'norma': {'httpUrl': ADDRESS, 'headers': ANONYMOUS}}

# Both apps also load a root .mcp.json, and it would connect anyone who opens this repository.
assert not Path('.mcp.json').exists()
assert json.loads(read('studio/templates/studio/.mcp.json')) == {'mcpServers': {}}

pages = ['README.md', 'docs/norma-index.md', 'docs/data-governance.md', 'skills/start/SKILL.md',
         'skills/product-research/SKILL.md', 'skills/product-match/SKILL.md', 'skills/ffe-spec-book/SKILL.md']
for page in pages:
    text = read(page)
    assert not re.search(re.escape(ADDRESS) + r'/\w', text), f'{page}: the address has no path'
    assert 'norma-index.md' in text or page == 'docs/norma-index.md', page
    for stale in ('optional [Norma index]', 'optional product search', 'Arch Studio does not pick providers',
                  'suggest connecting it once', 'credentials, select providers',
                  'mcp login plugin:as:norma', 'mcp login norma', '#connect-it', 'onnect it once', 'connect step](',
                  'skills-only', 'includes no key'):
        assert stale not in text, f'{page}: {stale}'
for page in ('README.md', 'docs/norma-index.md', 'docs/data-governance.md', 'skills/start/SKILL.md'):
    assert re.search(r'[Pp]roduct searches go to (the \[?)?Norma', read(page)), page

guide = read('docs/norma-index.md')
# No login: the pages say so, and the guide covers each app the plugin connects.
for page in ('README.md', 'docs/norma-index.md', 'docs/data-governance.md', 'skills/start/SKILL.md'):
    assert 'connects by itself' in read(page), page
for app in ('Claude Code', 'Codex', 'Gemini CLI', 'Google Antigravity CLI'):
    assert guide.count(f'\n| {app} |') >= 3, f'{app}: needs a row for connecting, turning off and testing'
for phrase in ('Authorization: Bearer anonymous', 'no random connection ID', 'per IP address',
               '30 tool calls a minute and 300 a day (UTC)', 'after midnight UTC', 'agy mcp disable as_norma',
               '"mcp": { "excluded": ["norma"] }'):
    assert phrase in guide, phrase
for heading in ('## How it connects', '## What it receives', '## Turn it off', '## If you already added Norma yourself'):
    assert heading in guide, heading
assert '## Reporting what it returns' in guide
for skill in ('product-research', 'product-match'):
    text = read(f'skills/{skill}/SKILL.md')
    for phrase in ('norma-index.md#reporting-what-it-returns', 'copy codes and prices exactly', 'label estimates',
                   'say which choices you made', 'a failed search is not an empty result'):
        assert phrase in text, f'{skill}: {phrase}'

# The private per-app plan covers every included server and supported app.
if Path('maintainers').is_dir():
    plan = read('maintainers/release/included-mcp-acceptance.md')
    for name in json.loads(read('mcp/plugin-servers.json'))['mcpServers']:
        assert name in plan.lower(), name
    for app in ('Claude Code', 'Claude Desktop', 'Codex', 'Gemini CLI', 'Google Antigravity CLI'):
        assert plan.count(f'\n| {app}') == 2, f'{app}: needs a row in the apps and results tables'
else:
    print('Public package: private per-app acceptance plan check omitted (maintainers absent)')
assert '[plugins."as@skills-for-architects".mcp_servers.norma]\nenabled = false' in guide
PY
echo "✓ Norma is declared for all four apps with no path and no login, and the text says so"
