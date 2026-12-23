#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

LEARN="skills/learn/SKILL.md"
LEARN_README="skills/learn/README.md"

grep -Fq '$learn' "$LEARN"
grep -Fq '/as:learn' "$LEARN"
grep -Fq '## Host branch — establish this first' "$LEARN"
grep -Fq 'AGENTS.md` on Codex or `CLAUDE.md` on Claude Code' "$LEARN"
grep -Fq '.agents/skills/site-report/SKILL.md' "$LEARN"
grep -Fq '.claude/skills/site-report/SKILL.md' "$LEARN"
grep -Fq 'start a new chat or session' "$LEARN"
grep -Fq 'do not invoke `/clear`' "$LEARN"

python3 - <<'PY'
from pathlib import Path

for path in (
    Path('skills/learn/SKILL.md'),
    Path('skills/learn/README.md'),
    Path('README.md'),
    Path('CHANGELOG.md'),
):
    text = path.read_text(encoding='utf-8').lower()
    for forbidden in (
        'course remains claude code-specific',
        'claude-only activation',
        'claude code-only activation',
    ):
        assert forbidden not in text, f'{path}: {forbidden}'
PY

python3 - <<'PY'
import json
from pathlib import Path
c={x['id']:x for x in json.loads(Path('corpus/components.json').read_text())['components']}
assert c['skill:learn']['path']=='skills/learn/SKILL.md'
assert 'corpus/components.json' in Path('skills/start/SKILL.md').read_text()
PY
grep -Fq '$learn' "$LEARN_README"

python3 - <<'PY'
import csv
import io
import json
from collections import Counter
from pathlib import Path

root = Path('skills/learn/sandbox/lever-house')
expected = {
    'site-visit-jun12.txt', 'RE_ RE_ RE_ quick question.txt', 'Scan_001.txt',
    'notes final FINAL (2).txt', 'program_v2_FINAL_final.csv', 'IMG_4032.txt',
}
assert {p.name for p in root.iterdir()} == expected
name = 'Lever House, 14th Floor Commercial Fit-Out (390 Park Ave, NYC)'
banner = f'[SYNTHETIC TRAINING FIXTURE: {name}. Fictional training scenario set in a historic landmark building. Do not use on real projects.]'
for path in root.iterdir():
    text = path.read_text(encoding='utf-8')
    assert text.splitlines()[0] == banner, path
    assert not any(char in text for char in ('\u2013', '\u2014')), path

rows = list(csv.DictReader(io.StringIO((root / 'program_v2_FINAL_final.csv').read_text().split('\n', 1)[1])))
assert len(rows) == 13
assert sorted(Counter(tuple(row.items()) for row in rows).values()) == [1] * 11 + [2]
assert {row['Area'].split()[-1] for row in rows} == {'sf', 'sm', 'TBD'}
assert {row['Floor'] for row in rows} == {'14'}
memo = (root / 'Scan_001.txt').read_text().lower()
for absent in ('bicycle', 'parking', 'seismic', 'code edition', 'lpc'):
    assert absent not in memo, absent
for trap in ('1,475 sf', '75-person', 'wou1d [sic]', 'illegible', 'not surveyed'):
    assert trap in memo, trap
voice = (root / 'IMG_4032.txt').read_text()
assert 'voice memo transcription' in voice and 'nobody has told the design team' in voice
site = (root / 'site-visit-jun12.txt').read_text()
assert 'remeasure' in site and 'facilities says' in site
meeting = (root / 'notes final FINAL (2).txt').read_text()
assert 'july 23?' in meeting and 'july 30' in meeting and 'confirm' in meeting
email = (root / 'RE_ RE_ RE_ quick question.txt').read_text()
assert email.count('-----Original Message-----') == 3 and 'before the filing' in email

for manifest in ('components', 'capabilities'):
    data = json.loads(Path(f'corpus/{manifest}.json').read_text())
    entries = data[manifest]
    entry = next(item for item in entries if item['id'] == 'skill:learn')
    if manifest == 'components':
        entry = entry['capability']
    assert {path for path in entry['references'] if '/sandbox/' in path} == {str(root / filename) for filename in expected}
    assert all(Path(path).is_file() for path in entry['references'])
print('✓ Lever House resources, synthetic banners and six exercise traps verified')
PY

echo "✓ learn has accurate Codex and Claude Code branches"
