# Arch Studio editions

**Arch Studio OSS (Individual / Local)** is the only public self-serve edition today. **Arch Studio for Firms (Private Pilot — Hosted or Self-Hosted)** is available by invitation. These deployment paths share Arch Studio's practice guidance, but have different runtime and data boundaries.

| Edition | Best for | Where it runs | Assistant and inference | Availability |
|---|---|---|---|---|
| **Arch Studio OSS (Individual / Local)** | Solo architects and technical leads | Your own local AI harness | Bring your own assistant subscription | Free, MIT-licensed plugin (`skills-for-architects`); public self-serve |
| **Arch Studio for Firms — Hosted** | Firms piloting a shared Slack + firm MCP environment | Managed single-tenant environment hosted by ALPA | Inference and integrations agreed for the pilot | Private pilot by invitation; `hello@alpa.llc` |
| **Arch Studio for Firms — Self-Hosted (BYOC)** | Firms requiring deployment in their own cloud | Firm's cloud account or VPC under a commercial enterprise agreement | Provider capabilities assessed during enterprise planning | Private pilot by invitation; `hello@alpa.llc` |

## Arch Studio OSS (Individual / Local)

This repository is the free, MIT-licensed plugin for solo architects and technical leads running inside their own local AI harness: Claude Code, Codex, Gemini CLI, Antigravity, Cursor, Claude Desktop, or Rhino 9. Install it directly in the assistants you use and bring your own assistant subscription. No Arch Studio account is required.

All 67 skills, 7 on-demand agent definitions, hooks, and project records live in folders you own. All workspace files stay local; the plugin does not upload project records to Arch Studio. Your assistant's processing and any connectors you choose follow their providers' terms and your permissions ([data governance](data-governance.md)). Hook, agent, and connector behavior depends on the host assistant (for example, Gemini CLI and Google Antigravity install without bundled Arch Studio lifecycle hooks or the Norma MCP connection).

## Arch Studio for Firms (Private Pilot — Hosted or Self-Hosted)

Arch Studio for Firms is an invitation-only private pilot for a shared Slack + firm MCP environment. Contact `hello@alpa.llc` to discuss scope and availability. There is no public self-serve Cloud signup at `architecturestudio.ai`.

- **Hosted:** ALPA manages a dedicated, single-tenant environment for the firm.
- **Self-Hosted (BYOC):** Deployment in the firm's own cloud account or VPC is arranged under a commercial enterprise agreement. Packaging, infrastructure, inference, integrations, and support are scoped during pilot planning; there is no public self-serve enterprise download.

Document workflows and enterprise cloud deployment are part of private-pilot planning and the enterprise roadmap. Anthropic's hosted document container (`docx`, `pdf`, `xlsx`, `pptx` Agent Skills and the Files API) and Managed Agents are potential provider capabilities for that roadmap, not generally available Arch Studio features. OSS document workflows use the tools available in your local assistant and workspace.

For enterprise cloud planning, the Google Cloud / Claude parity note verified on 2026-12-19 distinguishes classic Google-managed Vertex AI (`:rawPredict`) from Anthropic-managed Claude Models on Google Cloud. The former lacks Code Execution, Agent Skills, the Files API, the MCP connector, web fetch, programmatic tool calling, and Claude Managed Agents; the latter supports those listed capabilities, subject to documented platform exceptions. This is provider planning guidance, not a shipped Arch Studio adapter claim. See the dated [comparison and infrastructure checklist](firm-deployment.md#self-hosted-enterprise-deployment-byoc), and re-verify provider support during procurement.

## Legacy Hosted MCP preview

Individual users should install the free MIT OSS plugin. Existing legacy Hosted MCP preview users should migrate to OSS; the preview is not a paid team tier. Use the OSS plugin or the legacy hosted connection on a given assistant, not both. Firm pilot MCP infrastructure is scoped separately as part of the firm's environment.

## Plugin-only workflows (Rhino)

The Rhino skills that run helper scripts (`rhino-agent-team`, `rhino-batch-image-export`, `rhino-thinline`, `rhino-axon`, `rhino-bom`, and `rhino-model`'s requirements check) are plugin-only for now. For those workflows, every teammate in a Rhino team installs the OSS plugin on the same release ([firm deployment](firm-deployment.md#rhino-agent-teams)).

## Commercial services

For firm pilot invitations, commercial enterprise agreements, custom studio setup, your own skills, training, or advisory, email ALPA at `hello@alpa.llc`. Arch Studio OSS remains free and open source under the MIT license.
