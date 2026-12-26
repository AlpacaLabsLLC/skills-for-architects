#!/usr/bin/env bash
set -euo pipefail
trap 'printf "release contract failed at line %s: %s\n" "$LINENO" "$BASH_COMMAND" >&2' ERR

cd "$(dirname "$0")/.."

python3 - <<'PY'
import json
import re
from pathlib import Path

plugin = json.loads(Path('.claude-plugin/plugin.json').read_text())
codex_plugin = json.loads(Path('.codex-plugin/plugin.json').read_text())
gemini_extension = json.loads(Path('gemini-extension.json').read_text())
marketplace = json.loads(Path('.claude-plugin/marketplace.json').read_text())
assert plugin['version'] == '1.5.8'
assert codex_plugin['version'] == plugin['version']
assert gemini_extension['version'] == plugin['version']
assert gemini_extension['name'] == plugin['name'] == 'as'
assert set(gemini_extension) == {'name', 'version', 'description', 'mcpServers'}
# Gemini auto-discovers hooks/hooks.json: keep Claude hooks explicit and isolated.
assert plugin['hooks'] == './hooks/claude-hooks.json'
assert Path(plugin['hooks']).is_file()
assert not Path('hooks/hooks.json').exists()
assert marketplace['metadata']['version'] == plugin['version']
assert '**Current release: 1.5.8**' in Path('README.md').read_text()
assert re.findall(r'^Current version: \*\*([^*]+)\*\*\.',
                  Path('README.md').read_text(), re.MULTILINE) == [plugin['version']]
assert '**1.5.8**' in Path('docs/firm-deployment.md').read_text()
changelog = Path('CHANGELOG.md').read_text()
unreleased, rest = changelog.split('## [Unreleased]', 1)[1].split('## [1.5.8] - 2026-12-26', 1)
assert not unreleased.strip(), 'Unreleased must be empty in the release candidate'
candidate, rest = rest.split('## [1.5.7]', 1)
for phrase in ('connects by itself', 'Authorization: Bearer anonymous', 'Norma in Gemini CLI and Google Antigravity CLI',
               'docs/norma-index.md#turn-it-off'):
    assert phrase in candidate, phrase
assert not any(dash in candidate for dash in ('\u2013', '\u2014'))
previous = rest.split('## [1.5.6]', 1)[0]
for phrase in ('Lever House', 'arch-studio-demos', 'ai-reading-and-teaching-guide',
               'free MIT OSS', 'private firm pilots'):
    assert phrase in previous, phrase
assert not any(dash in previous for dash in ('\u2013', '\u2014'))
for path in ('README.md', 'skills/learn/SKILL.md'):
    text = Path(path).read_text()
    for url in ('https://github.com/AlpacaLabsLLC/arch-studio-demos',
                'https://github.com/AlpacaLabsLLC/arch-studio-demos/tree/main/01-fundamentals',
                'https://github.com/AlpacaLabsLLC/arch-studio-demos/tree/main/02-aec-workflows',
                'https://alpa.llc/docs/ai-reading-and-teaching-guide/'):
        assert url in text, (path, url)
assert plugin['description'].startswith('Arch Studio —')
assert marketplace['plugins'][0]['description'].startswith('Arch Studio —')
components = json.loads(Path('corpus/components.json').read_text())['components']
skills = {item['id'] for item in components if item['category'] == 'skills'}
assert len(skills) == 67
assert sum(item['category'] == 'tools' for item in components) == 29
assert sum(item['category'] == 'agents' for item in components) == 7
assert any(item['id'] == 'tool:discovery-sources' for item in components)
assert len(list(Path('clusters').glob('*.json'))) == 10
assert 'skill:discovery-research' in Path('clusters/project-management.json').read_text()
assert 'skill:ffe-spec-book' in skills and 'skill:spec-book' not in skills
assert not Path('skills/spec-book').exists()
assert '67 skills' in Path('rules/terminology.md').read_text()
PY

grep -q '^## \[Unreleased\]$' CHANGELOG.md
grep -q '^## \[1\.5\.8\] - 2026-12-26$' CHANGELOG.md
grep -q '^## \[1\.5\.7\]$' CHANGELOG.md
grep -q '^## \[1\.5\.6\] - 2026-12-21$' CHANGELOG.md
grep -q '^## \[1\.5\.5\] - 2026-12-15$' CHANGELOG.md
grep -q '^## \[1\.5\.4\] - 2026-11-25$' CHANGELOG.md
grep -q '^## \[1\.5\.3\] - 2026-11-11$' CHANGELOG.md
grep -q '^## \[1\.5\.2\] - 2026-10-14$' CHANGELOG.md
grep -Fq '[@dajiaohuang](https://github.com/dajiaohuang) implemented the context audit fix' CHANGELOG.md
grep -q '^## \[1\.5\.1\.2\] - 2026-09-30$' CHANGELOG.md
grep -q '^## \[1\.5\.1\.1\] - 2026-09-29$' CHANGELOG.md
grep -q '^## \[1\.5\.1\] - 2026-09-24$' CHANGELOG.md
grep -Eq '^## \[1\.5\.0\] - (Unreleased|[0-9]{4}-[0-9]{2}-[0-9]{2})$' CHANGELOG.md
grep -q '^## \[1\.4\.5\] - 2026-09-03$' CHANGELOG.md
grep -q '^## \[1\.4\.4\] - 2026-08-25$' CHANGELOG.md
grep -Fq 'Thanks to [@Namine4](https://github.com/Namine4) for the original report and [@grigor-p](https://github.com/grigor-p) for extending the diagnosis and confirming the workaround.' CHANGELOG.md
grep -q '^## \[1\.4\.3\] - 2026-08-13$' CHANGELOG.md
grep -q '^## \[1\.4\.2\] - 2026-08-10$' CHANGELOG.md
grep -q '^## \[1\.4\.1\] - 2026-07-29$' CHANGELOG.md
grep -q '^## \[1\.4\.0\] - 2026-07-26$' CHANGELOG.md
grep -q 'sequential `major.minor.patch` release scheme' CHANGELOG.md
grep -q '^\[Unreleased\]: .*compare/v1\.5\.8\.\.\.HEAD$' CHANGELOG.md
grep -q '^\[1\.5\.8\]: .*compare/v1\.5\.7\.\.\.v1\.5\.8$' CHANGELOG.md
grep -q '^\[1\.5\.7\]: .*compare/v1\.5\.6\.\.\.v1\.5\.7$' CHANGELOG.md
grep -q '^\[1\.5\.5\]: .*compare/v1\.5\.4\.\.\.v1\.5\.5$' CHANGELOG.md
grep -q '^\[1\.5\.4\]: .*compare/v1\.5\.3\.\.\.v1\.5\.4$' CHANGELOG.md
grep -q '^\[1\.5\.3\]: .*compare/v1\.5\.2\.\.\.v1\.5\.3$' CHANGELOG.md
grep -q '^\[1\.5\.2\]: .*compare/v1\.5\.1\.2\.\.\.v1\.5\.2$' CHANGELOG.md
grep -q '^\[1\.5\.1\.2\]: .*compare/v1\.5\.1\.1\.\.\.v1\.5\.1\.2$' CHANGELOG.md
grep -q '^\[1\.5\.1\.1\]: .*compare/v1\.5\.1\.\.\.v1\.5\.1\.1$' CHANGELOG.md
grep -q '^\[1\.5\.1\]: .*compare/v1\.5\.0\.\.\.v1\.5\.1$' CHANGELOG.md
grep -q '^\[1\.5\.0\]: .*compare/v1\.4\.5\.\.\.v1\.5\.0$' CHANGELOG.md
grep -q '^\[1\.4\.5\]: .*releases/tag/v1\.4\.5$' CHANGELOG.md
grep -q '^\[1\.4\.4\]: .*releases/tag/v1\.4\.4$' CHANGELOG.md
grep -q '^\[1\.4\.3\]: .*releases/tag/v1\.4\.3$' CHANGELOG.md
grep -q '^\[1\.4\.2\]: .*releases/tag/v1\.4\.2$' CHANGELOG.md
grep -q '^\[1\.4\.1\]: .*releases/tag/v1\.4\.1$' CHANGELOG.md
grep -q '^\[1\.4\.0\]: .*releases/tag/v1\.4\.0$' CHANGELOG.md
# Active guidance follows current owners; historical release notes remain history.
python3 - <<'PY'
from pathlib import Path
readme = Path('README.md').read_text()
for target in ('docs/architecture.md', 'docs/host-harness-contract.md', 'docs/workspace-model.md'):
    assert target in readme, target
    assert Path(target).is_file()
assert 'as@skills-for-architects' in readme
assert '/as:project migrate' not in readme, 'Active README must not prescribe retired conversion'
assert not Path('agents/README.md').exists()

active = {
    path: Path(path).read_text()
    for path in ('README.md', 'PATTERNS.md', 'docs/architecture.md', 'rules/terminology.md')
}
pillar = 'Governance, Tooling, Knowledge and Memory'
assert all(pillar in text for path, text in active.items() if path != 'README.md')
assert '| Governance | The product control plane' in active['docs/architecture.md']
for responsibility in ('Account and access', 'Configuration', 'Standards', 'Assurance'):
    assert responsibility in active['docs/architecture.md'], responsibility
for path, text in active.items():
    assert 'Studio, Tooling, Knowledge and Memory' not in text, path
PY

python3 - <<'PY'
import re
import subprocess
from pathlib import Path, PurePosixPath

PROTECTED_PLANS = {
    "docs/plans/2026-08-19-001-feat-us-architecture-knowledge-plan.md",
    "docs/plans/commercial-records/design.md",
}
TEMPORARY_NAME = re.compile(
    r"(?:^|[-_. ])(?:draft|tmp|temp|copy|wip)(?:[-_. ]|$)|(?:^| )2$",
    re.IGNORECASE,
)


def metadata_from_frontmatter(text: str):
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return None
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise AssertionError("unterminated YAML frontmatter") from exc
    metadata: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" in line and not line.startswith((" ", "\t")):
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip()
    return metadata


def validate_plan(path: str, text: str) -> None:
    pure_path = PurePosixPath(path)
    assert pure_path.parts[:2] == ("docs", "plans"), f"plan is outside docs/plans: {path}"
    assert not TEMPORARY_NAME.search(pure_path.stem), f"temporary plan filename: {path}"
    assert text.startswith(("---\n", "# ")), f"plan lacks metadata or a title: {path}"

    metadata = metadata_from_frontmatter(text)
    if metadata is not None:
        assert metadata.get("artifact_contract") == "ce-unified-plan/v1", f"invalid plan contract: {path}"
        assert metadata.get("artifact_readiness") == "implementation-ready", f"unready unified plan: {path}"
        assert metadata.get("execution") in {"code", "knowledge-work"}, f"invalid execution mode: {path}"
        return

    assert re.search(r"^\*\*Status:\*\*\s*[^·\n]+\s*·\s*\*\*Target:\*\*\s*[^\n]+$", text, re.MULTILINE), (
        f"legacy design artifact lacks Status and Target metadata: {path}"
    )


tracked = subprocess.check_output(
    ["git", "ls-files", "--", ":(glob)docs/plans/**/*.md"], text=True
).splitlines()
assert PROTECTED_PLANS.issubset(tracked), "protected durable plans must remain tracked"
for plan_path in tracked:
    validate_plan(plan_path, Path(plan_path).read_text(encoding="utf-8"))

for bad_path, bad_text in (
    ("docs/plans/example-draft.md", "# Draft\n\n**Status:** proposed · **Target:** later\n"),
    (
        "docs/plans/unready.md",
        "---\nartifact_contract: ce-unified-plan/v1\nartifact_readiness: requirements-only\nexecution: code\n---\n\n# Unready\n",
    ),
):
    try:
        validate_plan(bad_path, bad_text)
    except AssertionError:
        pass
    else:
        raise AssertionError(f"release-plan validator accepted known unready artifact: {bad_path}")
PY

python3 - <<'PY'
from pathlib import Path

text = Path("CHANGELOG.md").read_text()
release = text.split("## [1.5.0] - ", 1)[1].split("## [1.4.5]", 1)[0]
assert "### Breaking" in release
assert "Harness-native execution" in release
assert "External-source navigation" in release
assert "New document model" in release
assert "Fifteen skills" in release
assert "no skill step points at a `.py` or `.sh` file" in release

PY

python3 - <<'PY'
from pathlib import Path

text = Path("CHANGELOG.md").read_text()
release = text.split("## [1.4.0] - 2026-07-26", 1)[1].split("## [1.3.0]", 1)[0]
expected = [
    "### Breaking",
    "### Migration",
    "### Architecture and extensibility",
    "### Data boundaries and onboarding",
    "### Project workflow and memory",
    "### Learning and extension tooling",
    "### Fixes and optimization",
]
for heading in expected:
    assert release.count(heading) == 1, heading
assert "### Added" not in release
assert "### Changed" not in release
assert "welcome and update-check preferences remain in place" in release
PY

python3 - <<'PY'
import json
from pathlib import Path

plugin = json.loads(Path(".claude-plugin/plugin.json").read_text())
marketplace = json.loads(Path(".claude-plugin/marketplace.json").read_text())
assert plugin["name"] == "as"
assert marketplace["name"] == "skills-for-architects"
assert len(marketplace["plugins"]) == 1
assert marketplace["plugins"][0]["name"] == "as"
assert marketplace["plugins"][0]["source"] == "./"
PY
! rg -n '^name: (skills|feedback)$' skills/*/SKILL.md
! grep -q 'claude "/studio"' README.md
! grep -Eqi 'download (the )?`?skills/?`?|copy.*repository.*skills/' README.md
! rg -n '2\.0\.0|2\.1\.0' .claude-plugin .codex-plugin README.md CHANGELOG.md skills hooks

echo "✓ v1.5 release contract documents its current package identities, authority links and preserved release history"

# Public-only documentation merged after 1.5.5 must survive the next export.
python3 - <<'PY'
import hashlib
from pathlib import Path

read = lambda path: Path(path).read_text(encoding='utf-8')
for path in ('README.md', 'docs/setups.md', 'docs/architecture.md', 'docs/editions.md',
             'docs/firm-deployment.md', 'docs/data-governance.md', 'docs/agents.md',
             'docs/plans/commercial-records/design.md'):
    assert '\u2014' not in read(path), path
editions = read('docs/editions.md')
for phrase in ('**Arch Studio OSS (Individual / Local)**',
               '**Arch Studio for Firms (Private Pilot - Hosted or Self-Hosted)**',
               'only public self-serve edition today', 'Private pilot by invitation',
               'commercial enterprise agreement', 'hello@alpa.llc',
               'no public self-serve Cloud signup', 'Existing legacy Hosted MCP preview users should migrate to OSS',
               'not generally available Arch Studio features', 'verified on 2026-12-19'):
    assert phrase in editions, phrase
assert len([line for line in editions.splitlines() if line.startswith('| **Arch Studio')]) == 2
for retired in ('**Cloud**', '## Arch Studio Cloud (teams)', 'Get started at **[architecturestudio.ai]'):
    assert retired not in editions, retired
readme = read('README.md')
for phrase in ('**Arch Studio OSS (Individual / Local)**',
               '**Arch Studio for Firms (Private Pilot - Hosted or Self-Hosted)**',
               'only public self-serve edition today', 'no public self-serve Cloud signup',
               'commercial enterprise agreement', 'not generally available Arch Studio features',
               'Existing legacy Hosted MCP preview users should migrate to OSS'):
    assert phrase in readme, phrase
assert 'Arch Studio is structured across three tiers' not in readme
assert 'Get started with Cloud at' not in readme
assert 'All 67 skills' in read('docs/editions.md')
assert './CHANGELOG.md#156---2026-12-21' in read('README.md')
assert '## Deployment tiers and runtime boundaries' in read('docs/architecture.md')
assert '### Google Cloud and Vertex AI parity' in read('docs/firm-deployment.md')
assert 'Google Cloud IAM credentials' in read('docs/firm-deployment.md')
assert 'agy plugin install https://github.com/AlpacaLabsLLC/skills-for-architects' in read('README.md')
rhino_bytes = len(Path('skills/rhino-model/SKILL.md').read_bytes())
assert f'first 24,000 of {rhino_bytes:,} bytes' in read('README.md')
assert 'https://policies.google.com/privacy' in read('README.md')
assert '260819-CLA-SAMPLE-CIVIC-SCHOOL' in read('docs/plans/commercial-records/design.md')
assert 'projects/internal/sample-tools' in read('docs/plans/commercial-records/design.md')
assert hashlib.sha256(Path('assets/brand/github-social-preview.png').read_bytes()).hexdigest() == '4f73c81c68bc241a3516415b4f78c13cca155e5e5425d1b9ce64cfad4b68984b'
PY
