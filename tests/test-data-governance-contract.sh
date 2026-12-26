#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

python3 - <<'PY'
from pathlib import Path
import re

paths = (
    "README.md",
    "docs/data-governance.md",
    "docs/release-delivery.md",
    "docs/architecture.md",
)
surfaces = {path: Path(path).read_text(encoding="utf-8") for path in paths}
policy_path = "docs/data-governance.md"

# These are the disclosures users need to make informed choices.
required = (
    "The open-source plugin does not upload studio, project or module records to Arch Studio.",
    "on your machine or in your chosen local, network or synchronized folder",
    "your chosen AI host follow that provider's terms",
    "third-party sync folder",
    "https://mcp.normaindex.com",
    "connects by itself",
    "fixed public word `anonymous`, the same for every user",
    "code that changes every day",
    "limits requests per IP address",
    "no account or password",
    "Product searches go to Norma.",
    "search terms, filters, and product or brand IDs",
    "standard request metadata such as IP address and time",
    "sends no project files or records to Norma",
    "no random connection ID",
    "not linked to your name, email or assistant account",
    "keeps its searches under that ID",
    "180 days",
    "disconnecting does not delete past searches",
    "Search records have no fixed retention period",
    "https://normaindex.com/privacy",
    "norma-index.md#turn-it-off",
    "version.alpa.llc",
    "at most once every 24 hours",
    "AS_UPDATE_CHECK_DISABLED=1",
    "/as:studio updates disable",
    "anonymous usage ping, on by default",
    "random install ID created once and stored locally, plus the plugin version",
    "no names, accounts, firm details, file paths, project content or user text",
    "AS_TELEMETRY_DISABLED=1",
    "Cloudflare processes standard request metadata",
    "The Codex package does not install that lifecycle hook",
    "Research skills fetch public sources",
    "Opening the URL immediately sends its displayed query parameters to GitHub",
    "empty `mcpServers` object",
    "Norma belongs to the plugin and is never written to the studio's `.mcp.json`",
    "https://architecturestudio.ai/privacy",
    "separate, signed-in team service",
    "only when your firm requests a save to a hosted module",
    "isolated by firm and accessible only to verified firm members",
    "including when a module is turned off",
    "right to request deletion and a full, portable export",
    "Deletion does not instantly remove recovery history or cached responses",
    "never for model training, general product improvement, corpus building or cross-firm analysis",
    "A failed hosted save is reported rather than silently redirected",
    "Skills show you proposed record changes before applying them",
    "ask for approval when your request has not already authorized the change",
    "never automatically converts existing project files or uploads them",
)

forbidden = (
    (r"\b[0-9a-f]{40}(?:[0-9a-f]{24})?\b", "internal commit or digest"),
    (r"accepted private-source policy|private policy owner|policy owner|bounded (?:public-plugin )?projection", "internal policy provenance"),
    (r"pending owner and legal approval|pinned owner bytes", "internal approval boilerplate"),
    (r"\b(?:all|every) (?:backup |provider-managed )?cop(?:y|ies)\b", "all-copy deletion claim"),
    (r"\b(?:fully|completely|immediately|permanently|irreversibly) (?:deleted|erased|removed)\b", "absolute deletion"),
    (r"\b(?:all data|records|files|backups) (?:is|are) (?:stored|kept|located) only in\b", "region guarantee"),
    (r"\binference region is pinned\b", "inference region guarantee"),
    (r"\b(?:ALPA|a provider|the provider) (?:is|acts as|serves as) (?:a |the )?(?:data )?(?:controller|processor|subprocessor)\b", "invented legal role"),
    (r"\b(?:are|is|may be|can be|will be) used (?:for|to) [^.\n]*(?:model training|(?:general )?product improvement|corpus building|cross-firm analysis)\b", "forbidden record use"),
    (r"\bthe open-source plugin (?:may|can|will) upload\b", "local upload permission"),
    (r"\ba hosted operation (?:may|can|will) silently fall back\b", "silent fallback permission"),
)


def validate(candidate):
    policy = candidate[policy_path]
    for statement in required:
        assert statement in policy, f"missing privacy disclosure: {statement}"
    assert "The open-source plugin does not upload or store studio, project or module records on Arch Studio servers." in candidate["README.md"]
    for path, text in candidate.items():
        for pattern, claim in forbidden:
            match = re.search(pattern, text, re.IGNORECASE)
            assert match is None, f"{path}: {claim}: {match.group(0)}"


validate(surfaces)

# Verify that disclosure omissions and unsupported promises cannot pass.
mutations = [(f"missing {statement}", surfaces[policy_path].replace(statement, "", 1))
             for statement in required]
mutations += [(claim, surfaces[policy_path] + "\n" + text) for claim, text in (
    ("commit leak", "Internal source: " + "a" * 40),
    ("digest leak", "Internal digest: " + "f" * 64),
    ("policy jargon", "The private policy owner approves this."),
    ("all-copy deletion", "All copies are deleted."),
    ("absolute deletion", "Records are permanently erased."),
    ("region guarantee", "All data is stored only in one region."),
    ("inference guarantee", "The inference region is pinned."),
    ("legal role", "ALPA acts as a data controller."),
    ("training", "Records may be used for model training."),
    ("product improvement", "Records may be used for general product improvement."),
    ("local upload", "The open-source plugin may upload records."),
    ("silent fallback", "A hosted operation may silently fall back."),
)]
for name, changed in mutations:
    candidate = dict(surfaces)
    candidate[policy_path] = changed
    try:
        validate(candidate)
    except AssertionError:
        continue
    raise AssertionError(f"mutation survived: {name}")
print(f"✓ external privacy disclosures verified; {len(mutations)} omission/overclaim mutations rejected")
PY
