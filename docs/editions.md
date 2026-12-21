# Arch Studio editions

Arch Studio is offered across three editions: **OSS** (single-player), **Cloud** (managed teams), and **Self-Hosted** (enterprise / BYOC). Pick the deployment model that matches your studio's team size, tooling, and infrastructure requirements.

| Edition | Best for | Where it runs | AI inference and keys | Document toolchain | Availability |
|---|---|---|---|---|---|
| **Arch Studio OSS** | Individual architects and local setups | Architect's own AI harness (local machine) | Your assistant provider account | Host tools and local workspace | Free, MIT-licensed (this repo) |
| **Arch Studio Cloud** | Firms and multi-person studios | Managed single-tenant studio hosted by ALPA | Bring your own Anthropic API key | Anthropic hosted document container (`docx`, `pdf`, `xlsx`, `pptx` and Files API) | Managed service at [architecturestudio.ai](https://architecturestudio.ai) |
| **Arch Studio Self-Hosted** | Enterprises requiring VPC isolation | Customer cloud or VPC (e.g., Google Cloud or AWS) | Anthropic API or parity-compatible cloud endpoint | Hosted document container when backed by Claude API parity | Enterprise offering / roadmap (`hello@alpa.llc`) |

## Arch Studio OSS (single-player)

This repository is the free, MIT-licensed plugin for individual architects running inside their own AI harness, including Claude Code, Codex, Gemini CLI, Antigravity, Cursor, Claude Desktop, and Rhino 9. Install it directly in the assistants you use. No Arch Studio account is required.

All 67 skills, 7 on-demand agent definitions, hooks, and local project records live in folders you own. Hook, agent, and connector behavior depends on the host assistant and its permissions (for example, Gemini CLI and Google Antigravity install without bundled Arch Studio lifecycle hooks or the Norma MCP connection).

## Arch Studio Cloud (teams)

Get started at **[architecturestudio.ai](https://architecturestudio.ai)**. Arch Studio Cloud is a managed, single-tenant team deployment hosted by ALPA. It provides a Slack-connected studio environment with persistent storage, the Norma materials index, media tools, firm skills, and the architectural ontology so teams share a consistent practice environment without maintaining server infrastructure.

- **Bring your own Anthropic API key:** Teams supply their own Anthropic API key for inference. OAuth connects Slack and external tools, not Anthropic inference.
- **Hosted document container:** Document creation and editing run on Anthropic's hosted document container (pre-built `docx`, `pdf`, `xlsx`, and `pptx` Agent Skills plus custom skills) and the Files API, so the studio environment does not need to maintain custom document toolchains. The container has no outbound network access; external APIs and MCP connections stay in the studio runtime.
- **Autonomous runs:** Anthropic Managed Agents provides the cloud upgrade path for longer autonomous runs.

For teams that prefer to keep individual local assistants and receive shared instructions only, ALPA also offers the **hosted MCP** connection. The hosted MCP distributes instructions while each teammate's assistant works with its own tools, cannot reach local files, and stores records only when a team explicitly saves to a hosted module ([data governance](data-governance.md)). Hosted delivery is updated separately from the OSS plugin, so available skills can differ. Use the OSS plugin or the hosted MCP on a given assistant, not both.

## Arch Studio Self-Hosted (enterprise / BYOC)

For enterprises that must deploy inside their own cloud account or VPC (such as Google Cloud or AWS), Arch Studio Self-Hosted is the bring-your-own-cloud enterprise edition. It is currently offered as an enterprise roadmap deployment; contact `hello@alpa.llc` for pilot planning and availability.

The planned delivery package is a signed container image plus a minimal infrastructure template covering compute, Postgres, private object storage, Secret Manager, and outbound-only HTTPS. Slack Socket Mode requires zero inbound firewall ports.

Inference provider capabilities affect which Arch Studio Cloud features work out of the box. In a verified Google Cloud / Vertex AI parity check (2026-12-19, `platform.claude.com`), classic Google-managed Vertex AI (`:rawPredict`) does **not** support Code Execution (the hosted document container), Agent Skills (`docx`, `pdf`, `xlsx`, `pptx`, or custom skills), the Files API, the MCP connector, web fetch, programmatic tool calling, or Claude Managed Agents. By contrast, Anthropic-managed Claude Models on Google Cloud (GCP Marketplace billing with Google Cloud IAM credentials instead of static API keys) supports those listed capabilities alongside GCP KMS CMEK, HIPAA readiness, and ZDR on request (subject to feature eligibility and documented platform exceptions). See the full comparison matrix and infrastructure checklist in [firm deployment](firm-deployment.md#self-hosted-enterprise-deployment-byoc).

## Plugin-only workflows (Rhino)

The Rhino skills that run helper scripts (`rhino-agent-team`, `rhino-batch-image-export`, `rhino-thinline`, `rhino-axon`, `rhino-bom`, and `rhino-model`'s requirements check) are plugin-only for now. For those workflows, every teammate in a Rhino team installs the OSS plugin on the same release ([firm deployment](firm-deployment.md#rhino-agent-teams)).

## Commercial services

For managed team onboarding, enterprise self-hosted pilots, custom studio setup, your own skills, training, or advisory, email ALPA at `hello@alpa.llc`. Arch Studio OSS remains free and open source under the MIT license.
