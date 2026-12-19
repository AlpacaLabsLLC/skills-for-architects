# Firm deployment guide

Arch Studio v1.5.5 supports local firm rollouts through the OSS plugin and hosted MCP instruction delivery, alongside managed single-tenant team deployments (**Arch Studio Cloud**) and an enterprise bring-your-own-cloud path (**Arch Studio Self-Hosted**). See [editions](editions.md) for the three-tier ladder. Project records remain local when using the OSS plugin or hosted MCP. Assign a technology owner before firm distribution and keep local studio workspaces in firm-controlled storage. The [release guide](release-delivery.md) separates candidate, host acceptance and publication.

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
- For accidental disclosure, compromised credentials, or incorrect regulated output, stop the affected workflow, preserve relevant local evidence, rotate credentials where applicable, and follow the firm's incident and professional-review procedures. When using the OSS plugin or hosted MCP instruction delivery, ALPA does not receive or administer the firm's project records. For managed single-tenant storage and Anthropic document processing, see [Arch Studio Cloud](#arch-studio-cloud-managed-single-tenant) and [data governance](./data-governance.md#arch-studio-cloud-managed-single-tenant).

## Distribution, rollback, and support

Firms install approved plugin releases from the documented marketplace, the same way individuals do. Skills and hosted MCP workflows are harness-native: the connected host performs them with its own tools and needs no local Arch Studio package or installer, except the plugin-only Rhino skills below. Distribute private firm skills through firm-controlled tooling into the relevant host skill root. The 1.5 series uses fresh current-format setup; there is no historical register converter. Retain user-file backups independently of plugin versions; selecting another plugin release never restores or downgrades records.

### Rhino agent teams

`rhino-agent-team`, `rhino-batch-image-export`, `rhino-thinline`, `rhino-axon`, `rhino-bom`, and `rhino-model`'s requirements check run helper scripts from the installed plugin inside each person's Rhino, so they are plugin-only for now ([Rhino skill helpers](host-harness-contract.md#rhino-skill-helpers)).

- **Every machine installs the `as` plugin:** `claude plugin marketplace add AlpacaLabsLLC/skills-for-architects`, then `claude plugin install as@skills-for-architects`. For the Rhino AI panel, keep the default user scope.
- **Shared project settings (Claude Code):** commit the marketplace and the enabled plugin in the project's `.claude/settings.json`, under `extraKnownMarketplaces` (`"skills-for-architects": {"source": {"source": "github", "repo": "AlpacaLabsLLC/skills-for-architects"}}`) and `enabledPlugins` (`"as@skills-for-architects": true`). Claude Code registers the marketplace after each teammate trusts the folder; enabling the plugin there does not install it, so each teammate still runs the install.
- **Same release before a team session:** `claude plugin marketplace update skills-for-architects`, then `claude plugin update as@skills-for-architects` on every machine. Each file records the plugin version and a fingerprint of the helpers that wrote it (including `rhino-model`'s check scripts), and the team check refuses to call the model settled until every owner matches the coordinator.

Arch Studio issues belong in `$studio-feedback` on Codex or `/as:studio-feedback` on Claude Code after the outbound fields are reviewed. Account, billing, AI model and retention questions belong with OpenAI or Anthropic and the firm's host administrator. Storage, sync, access, and backup incidents belong with the firm's provider and internal owners.

## Arch Studio Cloud (managed single-tenant)

For firms that want a shared, Slack-connected studio environment without operating infrastructure, **Arch Studio Cloud** runs as a single-tenant team deployment hosted by ALPA at [architecturestudio.ai](https://architecturestudio.ai).

- **Included studio environment:** Slack connectivity, persistent storage (database and private object storage dedicated to the firm's single-tenant environment), the Norma materials index, media tools, firm skills, and the architectural ontology. Unlike the OSS plugin and hosted MCP modes, project records and artifacts saved into the managed Cloud workspace are stored in that single-tenant environment.
- **Inference keys and OAuth:** Teams bring their own **Anthropic API key** for inference. OAuth connects Slack and external tools, not Anthropic inference.
- **Document toolchain boundary:** Document creation and editing use Anthropic's hosted document container (pre-built `docx`, `pdf`, `xlsx`, and `pptx` Agent Skills plus custom skills) and the Files API rather than custom document toolchains maintained inside the studio container. The hosted document container has no outbound network access, so external APIs and MCP connections remain in the studio runtime. Files in the Files API should be deleted after the studio runtime collects the outputs, and Zero Data Retention (ZDR) eligibility depends on Anthropic's current feature terms ([data governance](./data-governance.md#arch-studio-cloud-managed-single-tenant)).
- **Autonomous runs:** Anthropic Managed Agents provides the cloud upgrade path for longer autonomous runs.

For teams connecting individual assistants instead of a Slack-connected studio environment, the hosted MCP delivers instructions only and stores records only when a team explicitly saves to a hosted module ([data governance](./data-governance.md)).

## Self-Hosted enterprise deployment (BYOC)

For enterprises that require deployment inside their own cloud account or VPC (for example, Google Cloud or AWS), **Arch Studio Self-Hosted** is the bring-your-own-cloud enterprise path. It is offered as an enterprise roadmap engagement rather than a self-serve download; contact `hello@alpa.llc` for pilots and availability.

The planned delivery package consists of a **signed container image** plus a minimal infrastructure template covering:

- **Compute:** Container runtime hosting the single-tenant Arch Studio environment.
- **Postgres:** Relational database for persistent state and studio records.
- **Private object storage:** Bucket storage for project artifacts, uploads, and media.
- **Secret Manager:** Managed storage for Anthropic API keys, Slack tokens, and external tool credentials.
- **Outbound-only HTTPS:** Network egress only; Slack Socket Mode requires zero inbound firewall ports.

### Google Cloud and Vertex AI parity

Verified 2026-12-19 against `platform.claude.com`. Self-Hosted deployments on Google Cloud have two distinct ways to run Claude models, with major feature differences affecting Arch Studio's document container and agent runtime:

| Capability | Claude Models on Google Cloud (Google managed / classic Vertex AI `:rawPredict`) | Claude Models on Google Cloud (Anthropic managed: GCP Marketplace billing + Google Cloud IAM credentials) |
|---|---|---|
| Core Messages API | Supported | Supported |
| Prompt caching | Supported | Supported |
| Thinking | Supported | Supported |
| Client tools | Supported | Supported |
| Web search | Supported | Supported |
| Citations | Supported | Supported |
| Structured outputs | Supported | Supported |
| Code Execution (hosted document container) | Not supported | Supported |
| Agent Skills (`docx`, `pdf`, `xlsx`, `pptx`, custom skills) | Not supported | Supported |
| Files API | Not supported | Supported |
| MCP connector | Not supported | Supported |
| Web fetch | Not supported | Supported |
| Programmatic tool calling | Not supported | Supported |
| Claude Managed Agents | Not supported | Supported |
| Billing and IAM | Google Cloud billing and IAM | GCP Marketplace billing and Google Cloud IAM credentials (instead of static API keys) |
| Enterprise controls | Standard Google Cloud controls | GCP KMS CMEK, HIPAA readiness, ZDR on request (subject to feature eligibility) |

Classic Google-managed Vertex AI supports core reasoning and client-tool workflows, but it does not support the hosted document container (pre-built `docx`, `pdf`, `xlsx`, `pptx` or custom Agent Skills), Files API, MCP connector, web fetch, programmatic tool calling, or Claude Managed Agents. Anthropic-managed Claude Models on Google Cloud keeps billing and IAM inside Google Cloud (using Google Cloud IAM credentials rather than static API keys) and matches the listed Claude API, document container, programmatic tool calling, and Managed Agents capabilities, subject to documented platform exceptions. Re-verify current parity and exceptions on `platform.claude.com` during enterprise procurement.
