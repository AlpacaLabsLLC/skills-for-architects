#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
from pathlib import Path
studio = Path('skills/studio/SKILL.md').read_text()
hook = Path('hooks/version-check.sh').read_text()
for route in ('disable', 'enable', 'status'):
    assert '/as:studio updates ' + route in studio
for token in ('ARCHITECTURE_STUDIO_STATE_DIR', '$HOME/.claude',
              '.architecture-studio-update-check-disabled', 'AS_UPDATE_CHECK_DISABLED'):
    assert token in studio and token in hook, token
for contract in ('remove only that marker', 'verify absence', 'verify it exists',
                 'without writing or making network requests',
                 'do not run the hook', 'update notices remain disabled',
                 'do not change anonymous usage telemetry', 'no lifecycle hook'):
    assert contract in studio, contract
assert '/as:studio updates disable' in Path('docs/data-governance.md').read_text()
print('studio update route contract: ok')
PY
