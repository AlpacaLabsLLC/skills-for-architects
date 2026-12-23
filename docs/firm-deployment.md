# Firm deployment guide

The current OSS candidate is **1.5.7**. A candidate version does not establish publication; approve and distribute the verified release through the [release guide](release-delivery.md).

The free, MIT-licensed **Arch Studio OSS** plugin supports local firm rollouts and is the only public self-serve edition today. **Arch Studio for Firms** is an invitation-only private pilot: a managed single-tenant Slack + firm MCP environment hosted by ALPA, or Self-Hosted (BYOC) in the firm's cloud under a commercial enterprise agreement. See [editions](editions.md) for availability and contact `hello@alpa.llc` for pilot planning. Project records remain local when using the OSS plugin. Assign a technology owner before firm distribution and keep local studio workspaces in firm-controlled storage. The [release guide](release-delivery.md) separates candidate, host acceptance and publication.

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
- For accidental disclosure, compromised credentials, or incorrect regulated output, stop the affected workflow, preserve relevant local evidence, rotate credentials where applicable, and follow the firm's incident and professional-review procedures. The OSS plugin does not upload project records to ALPA. For firm pilot storage and planned document processing, see [Arch Studio for Firms](#arch-studio-cloud-managed-single-tenant) and [data governance](./data-governance.md#arch-studio-cloud-managed-single-tenant). Legacy Hosted MCP preview saves follow the separate [hosted data practices](./data-governance.md#hosted-arch-studio).

## Distribution, rollback, and support

Firms install approved plugin releases from the documented marketplace, the same way individuals do. Skills are harness-native: the connected host performs them with its own tools. Individual users of the legacy Hosted MCP preview should migrate to the free OSS plugin; the preview is not a paid team tier. Distribute private firm skills through firm-controlled tooling into the relevant host skill root. The 1.5 series uses fresh current-format setup; there is no historical register converter. Retain user-file backups independently of plugin versions; selecting another plugin release never restores or downgrades records.

### Rhino agent teams

`rhino-agent-team`, `rhino-batch-image-export`, `rhino-thinline`, `rhino-axon`, `rhino-bom`, and `rhino-model`'s requirements check run helper scripts from the installed plugin inside each person's Rhino, so they are plugin-only for now ([Rhino skill helpers](host-harness-contract.md#rhino-skill-helpers)).

- **Every machine installs the `as` plugin:** `claude plugin marketplace add AlpacaLabsLLC/skills-for-architects`, then `claude plugin install as@skills-for-architects`. For the Rhino AI panel, keep the default user scope.
- **Shared project settings (Claude Code):** commit the marketplace and the enabled plugin in the project's `.claude/settings.json`, under `extraKnownMarketplaces` (`"skills-for-architects": {"source": {"source": "github", "repo": "AlpacaLabsLLC/skills-for-architects"}}`) and `enabledPlugins` (`"as@skills-for-architects": true`). Claude Code registers the marketplace after each teammate trusts the folder; enabling the plugin there does not install it, so each teammate still runs the install.
- **Same release before a team session:** `claude plugin marketplace update skills-for-architects`, then `claude plugin update as@skills-for-architects` on every machine. Each file records the plugin version and a fingerprint of the helpers that wrote it (including `rhino-model`'s check scripts), and the team check refuses to call the model settled until every owner matches the coordinator.

Arch Studio issues belong in `$studio-feedback` on Codex or `/as:studio-feedback` on Claude Code after the outbound fields are reviewed. Account, billing, AI model and retention questions belong with OpenAI or Anthropic and the firm's host administrator. Storage, sync, access, and backup incidents belong with the firm's provider and internal owners.

<a id="arch-studio-cloud-managed-single-tenant"></a>

## Arch Studio for Firms (Private Pilot - Hosted)

The hosted option for **Arch Studio for Firms** is an invitation-only private pilot of a single-tenant Slack + firm MCP environment managed by ALPA. Contact `hello@alpa.llc`; there is no public self-serve Cloud signup at `architecturestudio.ai`. The following describes pilot scope and planning boundaries, not generally available features:

- **Studio environment:** Storage, Norma materials index access, media tools, firm skills, and architectural ontology are scoped with the firm during pilot planning. Project records and artifacts saved into the managed workspace reside in the firm's single-tenant environment.
- **Inference and authentication:** Inference credentials and provider terms are agreed for the pilot. Slack and external-tool OAuth do not provide Anthropic inference access.
- **Document toolchain roadmap:** Anthropic's hosted document container (pre-built `docx`, `pdf`, `xlsx`, and `pptx` Agent Skills plus custom skills) and the Files API are potential provider capabilities for document workflows under pilot evaluation, not generally available Arch Studio features. Provider processing, output collection, deletion, and Zero Data Retention (ZDR) eligibility must be assessed before use ([data governance](./data-governance.md#arch-studio-cloud-managed-single-tenant)).
- **Autonomous runs roadmap:** Anthropic Managed Agents is a potential future runtime option; it is not a generally available Arch Studio capability.

The legacy Hosted MCP preview delivers instructions and stores records only on an explicit hosted-module save ([data governance](./data-governance.md)). Existing preview users should migrate to OSS. Firm pilot MCP infrastructure is scoped separately.

## Self-Hosted enterprise deployment (BYOC)

For enterprises that require deployment inside their own cloud account or VPC (for example, Google Cloud or AWS), **Arch Studio for Firms - Self-Hosted (BYOC)** is the private-pilot enterprise path under a commercial enterprise agreement. Deployment and delivery packaging are scoped as an enterprise roadmap engagement rather than a self-serve download; contact `hello@alpa.llc` for invitations and availability.

The planned delivery package consists of a **signed container image** plus a minimal infrastructure template covering:

- **Compute:** Container runtime hosting the single-tenant Arch Studio environment.
- **Postgres:** Relational database for persistent state and studio records.
- **Private object storage:** Bucket storage for project artifacts, uploads, and media.
- **Secret Manager:** Managed storage for Anthropic API keys, Slack tokens, and external tool credentials.
- **Outbound-only HTTPS:** Network egress only; Slack Socket Mode requires zero inbound firewall ports.

### Google Cloud and Vertex AI parity

Verified 2026-12-19 against `platform.claude.com`. This dated provider comparison guides enterprise cloud planning; it does not establish a shipped Arch Studio adapter or document runtime. Google Cloud offers two distinct ways to run Claude models, with feature differences relevant to planned document and agent workflows:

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
