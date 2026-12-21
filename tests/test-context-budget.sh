#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
from pathlib import Path
import json
import shutil
import subprocess
import tempfile

with tempfile.TemporaryDirectory(prefix='as-context-budget-') as temporary:
    root = Path(temporary)
    (root / 'scripts').mkdir()
    (root / 'tests').mkdir()
    for relative in ('scripts/audit-skill-context.sh', 'tests/test-context-audit.sh'):
        shutil.copy2(relative, root / relative)

    def check(lengths, expected, diagnostic=''):
        shutil.rmtree(root / 'skills', ignore_errors=True)
        for index, length in enumerate(lengths):
            name = 'occupancy-calculator' if index == 0 else 'fixture-' + str(index)
            directory = root / 'skills' / name
            directory.mkdir(parents=True)
            (directory / 'SKILL.md').write_text(
                '---\nname: ' + name + '\ndescription: ' + json.dumps('a' * length)
                + '\n---\n# Fixture\n', encoding='utf-8')
        result = subprocess.run(['bash', str(root / 'tests/test-context-audit.sh')],
                                text=True, capture_output=True)
        assert result.returncode == expected, result.stdout + result.stderr
        assert diagnostic in result.stderr, result.stderr

    check([220] * 54 + [120], 0)  # Both exact boundaries are accepted.
    check([221], 1, 'description exceeds 220 characters: occupancy-calculator')
    check([220] * 54 + [121], 1, 'description total exceeds 12000 characters: 12001')
print('context budget boundary and rejection checks: ok')
PY
