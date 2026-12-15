# Firm deployment guide

Arch Studio v1.5.5 supplies governed workflows through plugin and hosted instruction delivery. Project records remain local. Assign a technology owner before firm distribution and keep the studio workspace in firm-controlled storage. The [release guide](release-delivery.md) separates candidate, host acceptance and publication.

## Pilot ownership

- Name an owner who approves private studio skills, plugin updates, shared rules, and rollback decisions.
- Test updates in a non-production studio before changing the firm-wide installation.
- Keep firm skills in private source control when they encode confidential procedures. Contribute upstream only after removing client, project, credential, and proprietary content.
- Document the supported host, Codex or Claude Code version, operating systems, and local dependencies used by the pilot. Repository tests do not establish parity for every host surface or operating system.

## Records and collaboration

- Treat `STUDIO.md`, each `PROJECT.md`, and canonical task or time registers as one-writer records. Do not have two agent sessions edit the same canonical record concurrently.
- Document operations check expected local revisions and preserve recoverable write state for cooperating writers. Network and synchronized folders retain their provider's conflict, sharing, retention and recovery behavior; these checks are not distributed locking or automatic conflict resolution.
- Back up the studio before structural changes. Recovery means restoring user-owned files through the firm's backup or source-control process; plugin reinstall does not restore records.
- Restrict filesystem access to the people and systems authorized for the underlying projects.

## Data, secrets, and incidents

- Apply the firm's active OpenAI or Anthropic account, retention, and administrator controls to prompts and files. See [data governance](./data-governance.md).
- Keep credentials out of Markdown, CSV, skill bodies, and source control. Connector authentication is administered separately; the empty studio `.mcp.json` does not configure a provider.
- The plugin includes the Norma index for product search. Decide whether to allow it, and [turn it off](./norma-index.md#turn-it-off) before the pilot if not.
- Define retention and deletion rules for studio records, generated outputs, logs, and backups before the pilot.
- For accidental disclosure, compromised credentials, or incorrect regulated output, stop the affected workflow, preserve relevant local evidence, rotate credentials where applicable, and follow the firm's incident and professional-review procedures. ALPA does not receive or administer the firm's project records.

## Distribution, rollback, and support

Firms install approved plugin releases from the documented marketplace, the same way individuals do. Skills and hosted MCP workflows are harness-native: the connected host performs them with its own tools and needs no local Arch Studio package or installer, except the plugin-only Rhino skills below. Distribute private firm skills through firm-controlled tooling into the relevant host skill root. The 1.5 series uses fresh current-format setup; there is no historical register converter. Retain user-file backups independently of plugin versions; selecting another plugin release never restores or downgrades records.

### Rhino agent teams

`rhino-agent-team`, `rhino-batch-image-export`, `rhino-thinline`, `rhino-axon`, `rhino-bom`, and `rhino-model`'s requirements check run helper scripts from the installed plugin inside each person's Rhino, so they are plugin-only for now ([Rhino skill helpers](host-harness-contract.md#rhino-skill-helpers)).

- **Every machine installs the `as` plugin:** `claude plugin marketplace add AlpacaLabsLLC/skills-for-architects`, then `claude plugin install as@skills-for-architects`. For the Rhino AI panel, keep the default user scope.
- **Shared project settings (Claude Code):** commit the marketplace and the enabled plugin in the project's `.claude/settings.json`, under `extraKnownMarketplaces` (`"skills-for-architects": {"source": {"source": "github", "repo": "AlpacaLabsLLC/skills-for-architects"}}`) and `enabledPlugins` (`"as@skills-for-architects": true`). Claude Code registers the marketplace after each teammate trusts the folder; enabling the plugin there does not install it, so each teammate still runs the install.
- **Same release before a team session:** `claude plugin marketplace update skills-for-architects`, then `claude plugin update as@skills-for-architects` on every machine. Each file records the plugin version and a fingerprint of the helpers that wrote it (including `rhino-model`'s check scripts), and the team check refuses to call the model settled until every owner matches the coordinator.

Arch Studio issues belong in `$studio-feedback` on Codex or `/as:studio-feedback` on Claude Code after the outbound fields are reviewed. Account, billing, AI model and retention questions belong with OpenAI or Anthropic and the firm's host administrator. Storage, sync, access, and backup incidents belong with the firm's provider and internal owners.
