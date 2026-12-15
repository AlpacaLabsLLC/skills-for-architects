#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import json,os,re,subprocess,tempfile
from pathlib import Path
root=Path.cwd()
line=re.search(r'<!-- AS_SESSION_LINE: (.+) -->',(root/'rules/moments.md').read_text()).group(1)
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp); plugin=work/'plugin'; state=work/'state'
    for f in ['.claude-plugin/plugin.json','skills/start/SKILL.md']:
        p=plugin/f;p.parent.mkdir(parents=True,exist_ok=True);p.touch()
    env={**os.environ,'CLAUDE_PLUGIN_ROOT':str(plugin),'ARCHITECTURE_STUDIO_STATE_DIR':str(state)}
    def run(name):
        p=subprocess.run(['sh',str(root/'hooks'/name)],cwd=work,env=env,capture_output=True,text=True,check=True)
        return json.loads(p.stdout)
    first=run('session-start-welcome.sh');second=run('session-start-welcome.sh');ambient=run('session-start-ambient.sh')
    assert first==second, 'Session context must survive subsequent sessions'
    assert all(v['hookSpecificOutput']['additionalContext']==line for v in [first,second,ambient])
    assert 'workplan' not in line, 'The session line must not point to a retiring skill'
    assert not state.exists(),'Discovery must not persist onboarding state'
    (plugin/'skills/start/SKILL.md').unlink()
    missing=run('session-start-welcome.sh')
    assert missing['systemMessage'] != first['systemMessage'], 'Incomplete package must not claim available workflows'
    assert missing['hookSpecificOutput']['additionalContext']==line
start=(root/'skills/start/SKILL.md').read_text(); card=start.split('## 4. Footer')[0]
assert 'What kind of architecture work do you do' in card
assert 'Set up my studio' in card and 'Build my first skill' in card
assert 'single-player local organization' in start
assert 'not permission to create an unseen folder' in start
assert 'Norma MCP' in card and 'how to disable it' in card
assert '](../product-cut-sheet/SKILL.md)' in start and 'allowed-tools:\n  - Read\n  - Glob\n---' in start,'start hands the task over and only reads'
print('PASS: both hooks emit canonical context, repeat without state writes, and incomplete package differs')
PY
