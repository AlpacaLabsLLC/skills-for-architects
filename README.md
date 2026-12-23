<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/arch-studio-typemark-white.png">
  <img src="assets/brand/arch-studio-typemark.png" alt="Arch Studio" width="650">
</picture>
<br>
<br>

**[Arch Studio AI](https://architecturestudio.ai)**

<br>

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/AlpacaLabsLLC/skills-for-architects)](https://github.com/AlpacaLabsLLC/skills-for-architects/releases)
[![Claude Code: plugin](https://img.shields.io/badge/Claude_Code-plugin-blue)](https://code.claude.com/docs)
[![Codex: plugin](https://img.shields.io/badge/Codex-plugin-blue)](https://developers.openai.com/codex/)
[![Gemini CLI: extension](https://img.shields.io/badge/Gemini_CLI-extension-blue)](https://geminicli.com/docs/extensions/)
[![Google Antigravity: plugin](https://img.shields.io/badge/Google_Antigravity-plugin-blue)](https://antigravity.google)
[![skills: 67](https://img.shields.io/badge/skills-67-blue)](./skills/README.md)
[![website: architecturestudio.ai](https://img.shields.io/badge/website-architecturestudio.ai-blue)](https://architecturestudio.ai)
[![Last commit](https://img.shields.io/github/last-commit/AlpacaLabsLLC/skills-for-architects)](https://github.com/AlpacaLabsLLC/skills-for-architects/commits/main)

**Current release: 1.5.7**

</div>

Arch Studio is a framework that helps an architecture studio build its own AI practice. It helps you decide how AI is governed in your studio, which practice areas it covers, what it remembers, and which tools it uses, then carries those decisions into [Claude Code](https://code.claude.com/docs), [Codex](https://developers.openai.com/codex/), [Gemini CLI](https://geminicli.com), or [Google Antigravity](https://antigravity.google).

- **Open source (individual)**: Free, MIT-licensed plugin with 67 skills and local files you own, with no Arch Studio account required. [Install Arch Studio OSS](#install) in Claude Code, Codex, Gemini CLI, or Google Antigravity.
- **Arch Studio for Firms (private pilot)**: Invitation-only Slack + firm MCP environment, hosted by ALPA as a single tenant or Self-Hosted in your firm's cloud under a commercial enterprise agreement. Contact `hello@alpa.llc` or compare [editions](#editions).

## Contents

- [How it works](#how-it-works)
- [Editions](#editions)
- [Commercial services](#commercial-services)
- [Install](#install)
- [The basic workflow](#the-basic-workflow)
- [What's inside](#whats-inside)
- [Make it yours](#make-it-yours)
- [Philosophy](#philosophy)
- [When something goes wrong](#when-something-goes-wrong)
- [Updating and what's new](#updating-and-whats-new)
- [Contributing](#contributing)
- [Data, privacy and telemetry](#data-privacy-and-telemetry)
- [License](#license)

## How it works

New to AI-assisted practice? Start with ALPA's [Three-Track AI Reading and Teaching Guide](https://alpa.llc/docs/ai-reading-and-teaching-guide/), then use the standalone [Lever House practice repository](https://github.com/AlpacaLabsLLC/arch-studio-demos): Tier 1 [`01-fundamentals/`](https://github.com/AlpacaLabsLLC/arch-studio-demos/tree/main/01-fundamentals) builds core habits, and Tier 2 [`02-aec-workflows/`](https://github.com/AlpacaLabsLLC/arch-studio-demos/tree/main/02-aec-workflows) applies them to AEC tasks. Run `/as:learn` on Claude Code or `$learn` on Codex for the guided six-module sandbox course.

Before a studio can trust AI with real work, it has to make a few decisions. Arch Studio gives each one a place to live and keeps the assistant inside it.

- **Governance: who approves what.** Adopt your own AI-use policy or start from the default one. The assistant works within it. It shows a work plan before larger jobs, offers findings to your records instead of writing them on its own, and marks building-code, zoning and specification output for professional review. The architect still signs off.
- **Practice areas: where AI helps.** Skills are grouped by [practice area](docs/practice-clusters.md), from due diligence and programming to specifications and FF&E. Use the areas that fit your practice and ignore the rest.
- **Memory: what the studio remembers.** Studio settings, project facts, decisions, documents, tasks and time live in plain files in folders you own, so the next session can pick up where the last one ended.
- **Tooling: what the assistant can use.** Start with the 67 bundled skills as working references. Then write your own with `/as:skill-maker`. Your skills live in your studio or project folder, and plugin updates never overwrite them.

Run `/as:studio` to set up the governance and memory side: your AI-use policy, naming and filing rules, units, jurisdiction and project phases. It shows exactly what it will create and writes nothing until you approve. Then register projects. From there, each request goes to the skill that owns it, within the rules you set. You can also skip setup and try a skill on a single task first.

## Editions

**Arch Studio OSS (Individual / Local)** is the only public self-serve edition today. **Arch Studio for Firms (Private Pilot - Hosted or Self-Hosted)** is available by invitation.

- **Arch Studio OSS** (this repository) is a free, MIT-licensed plugin for solo architects and technical leads. Install it in your own local AI harness (Claude Code, Codex, Gemini CLI, Antigravity, Cursor, Claude Desktop, or Rhino 9) and bring your own assistant subscription. Workspace files and records stay in folders you own; no Arch Studio account is required. Your assistant and any connectors follow their own permissions and provider terms ([data governance](docs/data-governance.md)).
- **Arch Studio for Firms** is a shared Slack + firm MCP environment in private pilot: a managed single-tenant deployment hosted by ALPA, or Self-Hosted (BYOC) in the firm's own cloud under a commercial enterprise agreement. Contact `hello@alpa.llc` for invitations and planning. Document workflows and enterprise deployment packaging are part of pilot evaluation and the enterprise roadmap. Anthropic's hosted document container (`docx`, `pdf`, `xlsx`, `pptx` and the Files API) and Managed Agents are potential provider capabilities, not generally available Arch Studio features. The dated [Google Cloud / Vertex AI comparison](docs/firm-deployment.md#google-cloud-and-vertex-ai-parity) guides enterprise planning, not a shipped adapter.

There is no public self-serve Cloud signup at `architecturestudio.ai`. Individual users should install the free OSS plugin; existing legacy Hosted MCP preview users should migrate to OSS. The preview is not a paid team tier. Use the OSS plugin or the legacy hosted connection on a given assistant, not both. See [editions](docs/editions.md) for deployment and data boundaries.

## Commercial services

Arch Studio OSS is open source under the MIT license. If your studio wants help working through these decisions, writing its own skills, planning a firm pilot, training, or support, email ALPA at `hello@alpa.llc`.

Choose a [recommended setup](docs/setups.md): zero-CLI, CLI / IDE, or CLI with agent orchestration, on macOS or Windows.

## Install

One plugin, `as` (Arch Studio), with the same skills on every host. Install it in each assistant you use.

### Claude Code

```bash
claude plugin marketplace add AlpacaLabsLLC/skills-for-architects
claude plugin install as@skills-for-architects
claude
```

### Codex

```bash
codex plugin marketplace add AlpacaLabsLLC/skills-for-architects
codex plugin add as@skills-for-architects
codex
```

### Gemini CLI

```bash
gemini extensions install https://github.com/AlpacaLabsLLC/skills-for-architects
gemini extensions list
gemini skills list --all
```

Skills are discovered from `skills/` automatically. This installation route was verified on Gemini CLI 0.73.0 with Arch Studio 1.5.5; this revision has not been tested in Gemini. Ask Gemini to use the `start` skill by name; `/as:<skill>` and `$<skill>` are the other hosts' syntax. The extension is skills-only on Gemini: no bundled Norma MCP connection or Arch Studio lifecycle hooks. The seven role files remain readable instructions; native execution is unverified ([agent limits](docs/agents.md)). The project, Rhino, disclaimer and daily update/telemetry hooks remain Claude Code-only.

### Google Antigravity

```bash
agy plugin install https://github.com/AlpacaLabsLLC/skills-for-architects
agy plugin list
```

The 1.5.5 installation route was verified on Antigravity CLI 1.5.31 (`agy`): `plugin install` imports the repository through `gemini-extension.json` (`Source: gemini-cli`) into `~/.gemini/config/plugins/as`, reporting 69 skills and 7 agent definitions at that release. This revision contains 67 skills and 7 agent definitions and has not been tested in Antigravity. Ask Antigravity to use a skill by name (such as `start`); `/as:<skill>` and `$<skill>` are Claude Code and Codex syntax. The imported plugin includes no bundled Norma MCP connection and no Arch Studio lifecycle hooks (no automatic project check, daily update check, or telemetry ping). In `agy plugin validate`, the files in `rules/` are skipped as active rules because they lack Antigravity `trigger` frontmatter (skills still reference them as files). Antigravity also truncates `skills/rhino-model/SKILL.md`, loading only the first 24,000 of 35,975 bytes, so the full `rhino-model` procedure is not loaded or verified on Antigravity. Native execution of the 7 imported agent definitions is unverified ([agent limits](docs/agents.md)). The project, Rhino, disclaimer, and daily update/telemetry hooks remain Claude Code-only.

### Claude Desktop

Open **Customize → Plugins → + → Add marketplace**, choose a repository source, enter `AlpacaLabsLLC/skills-for-architects`, and install **Arch Studio**. Workspace, hook, and subagent behavior depends on the Claude surface and permissions your organization enables; the workflow below is tested with Claude Code.

### Rhino 9

The Rhino skills run in Rhino 9 on macOS and Windows, from Rhino's AI panel or a connected terminal agent. They need the installed plugin. See [Rhino 9 setup, tested routes and limits](docs/rhino.md); Rhino is not needed for other skills.

### Check that it works

Type `/as:start` in Claude Code, or `$start` in Codex (use the exact name your assistant shows). It explains what is included, asks about your work, and offers local studio setup or your first custom skill. Nothing is written until you choose a task and approve its destination and files. You can also run `/as:studio` to set up or open a studio. Using the skills without setup creates no workspace files; a skill creates only the output you ask for.

New to AI assistants? Start the six-module course with `/as:learn` (Codex: `$learn`).

For teams, the invitation-only [Arch Studio for Firms pilot](#editions) is scoped separately; local firm rollouts use the free OSS plugin. Existing legacy Hosted MCP preview users should migrate to OSS. The preview delivers instructions, cannot reach local files, and should not be connected alongside the OSS plugin in the same assistant. The Rhino skills that run helper scripts (`rhino-agent-team`, `rhino-batch-image-export`, `rhino-thinline`, `rhino-axon`, `rhino-bom`, and `rhino-model`'s requirements check) are plugin-only for now, so every teammate in a Rhino team installs the plugin on the same release ([firm deployment](docs/firm-deployment.md#rhino-agent-teams)). See [release delivery](docs/release-delivery.md).

## The basic workflow

1. **start**: Run `/as:start` to see what is included, ask about setup or help, and choose a first task.
2. **studio**: Run `/as:studio` to record your studio's policy, conventions and projects, or skip setup and go straight to a task. Skills work either way. Describe what you need in plain words and the skill that owns it takes it; for larger jobs, ask your assistant to show the steps and outputs before starting.
3. **Research skills**: Site, zoning, property, product, and EPD skills fetch original sources and cite them. For example, **nyc-property-report** gathers landmarks, permits, violations, ownership, housing, and BSA records into one report.
4. **Specification skills**: **spec-writer**, **epd-to-spec**, **product-cut-sheet** and others prepare documents from the research. Anything regulatory is marked for professional review.
5. **Record skills**: **project**, **receive**, **meeting-minutes**, **tasklist** and **timetracker** keep facts, documents, decisions, tasks, and time in your project folder. They offer what to save rather than writing silently, and time is logged only in amounts you confirm.
6. **skill-maker**: When your firm repeats a procedure, run `/as:skill-maker` to turn it into a studio or project skill.

**Already have projects?** Skills work in the layout a project has, including earlier task lists; nothing is converted unless you accept it. New projects start with `PROJECT.md`, `DOCUMENTS.csv` and `TASKS.csv`; time, invoice and change logs start on first use. `PROJECT.md` can name the official copy. In Claude Code, a session starting inside a project gets a short read-only check of recent decisions, open tasks and unregistered files. In Codex, ask the `project` skill for the check.

Not sure what is available? `/as:start` answers that too. `/as:studio` stays the place for studio administration. Optional [default preferences](skills/studio/references/assistant-preference.md) make your assistant use Arch Studio by default for architecture and project work; they need a supported target, an exact diff, and your approval.

**Host syntax.** Claude Code uses `/as:<skill>`; Codex uses `$<skill>`. `as` is the plugin namespace. Use the exact name your assistant shows.

## What's inside

67 skills across 10 practice clusters, 7 on-demand agent definitions, 29 tools, 6 studio templates, 5 knowledge files, 10 rules, and 6 hooks. Everything installs together. The full catalog, with inputs and outputs, is in [skills/README.md](./skills/README.md).

### Skills

**Getting started and studio**
- **start**: Explains what is included, helps with setup and support, and offers a first task (plugin only; with the hosted MCP, `as_connect` is the card)
- **studio**: Set up or open a studio and register projects
- **learn**: Six-module, resumable course using the synthetic Lever House, 14th Floor Commercial Fit-Out (390 Park Ave, NYC) project
- **skill-maker**: Create or update your own studio or project skills
- **studio-feedback**: Prepare a bug report or feature request for you to review and send

**Project records**
- **project**: Set up a project and keep its facts and decisions
- **receive**: File received and authored documents, keeping original filenames
- **meeting-minutes**: Minutes from notes or transcripts, decisions kept separate from discussion
- **discovery-research**: Research papers, open-source projects, apps and articles with a source ledger and cited findings
- **site-visit-report**: Site-visit records: what was seen, what was reported, and follow-ups
- **tasklist**: Project or studio task list (`TASKS.csv`)
- **timetracker**: Logs only time you confirm (`TIME.csv`)

**Proposals, agreements and invoices**
- **proposal**: Prepare and register proposals; protects terms once issued
- **agreement**: Keep agreement scope on hand and check work against it
- **invoice**: Append-only invoice ledger from billing facts you supply

**Construction administration**
- **change-order**: Contractor change quotes and the change register: checked arithmetic, approval evidence, unapproved billing flagged
- **payment-certificate**: Contractor payment applications checked against the Schedule of Values, approved changes and prior certificates
- **schedule-audit**: Contractor schedule update against its baseline, with plain questions for the OAC meeting
- **rfi-submittal**: RFI and submittal logs: deadlines, cross-references, status drift and hidden changes

**Professional practice**
- **architecture-knowledge**: Plain explanations of US practice terms: phases, CD sets, AIA contracts, CSI/NCS

**NYC due diligence**
- **nyc-landmarks**: Landmark and historic-district check (LPC)
- **nyc-dob-permits**: DOB permits and job filings
- **nyc-dob-violations**: DOB and ECB violations
- **nyc-acris**: Deeds, mortgages, liens, and sales (ACRIS)
- **nyc-hpd**: HPD violations, complaints, and registration
- **nyc-bsa**: BSA variances and special permits
- **nyc-property-report**: All of the above in one report

**Site planning**
- **environmental-analysis**: Climate, sun, flood, seismic, soil, and topography
- **mobility-analysis**: Transit, walking, cycling, and airport access
- **demographics-analysis**: Population, income, age, housing, and jobs
- **site-history**: Neighborhood context, landmarks, and planned development

**Zoning**
- **zoning-analysis-nyc**: NYC FAR, height, setbacks, and uses for a lot

**Programming**
- **workplace-programmer**: Office programs from headcount and work style
- **occupancy-calculator**: Building-code occupant loads, egress, and plumbing fixtures

**Specifications**
- **spec-writer**: Project Manual sections, with review markers
- **epd-to-spec**: EPD submittal requirements and GWP limits for a specification section

**Sustainability**
- **epd-research**: Find EPDs by material or category
- **epd-parser**: Pull GWP and other impacts from an EPD PDF
- **epd-compare**: Compare EPDs side by side, including LEED eligibility

**FF&E and materials**

The optional bundled [Norma index](./docs/norma-index.md) is a public index of furniture and other FF&E products. Connect it once, with no account or password: `claude mcp login plugin:as:norma` in Claude Code, `codex mcp login norma` in Codex. Product-research and product-match use it when connected; ffe-spec-book suggests it when an item has no product. Every skill works without it; see the guide to turn it off or handle a connection you added yourself.

- **product-research**: Find products from a design brief
- **product-match**: Find similar products from an image, name, or description
- **product-pair**: Suggest pieces that go with a product
- **product-url-clip**: Save a product page as evidence without adopting it
- **product-spec-bulk-fetch**: Pull specs from a list of product URLs
- **product-spec-pdf-parser**: Pull specs from product PDFs and price books
- **product-data-import**: Turn product information into schedule-ready rows
- **product-data-cleanup**: Normalize casing, dimensions, units, and materials
- **product-enrich**: Tag products by category, color, material, and style
- **product-image-processor**: Download, resize, and remove backgrounds from product images
- **product-library**: Your firm's reusable product library
- **product-audit**: Check products or a schedule against their sources
- **product-cut-sheet**: One-product cut sheet from a PDF or URL
- **ffe-spec-book**: Assemble cut sheets into an FF&E book
- **master-schedule**: Adopt, revise, and reconcile the project FF&E schedule
- **drawing-quantity-extract**: Count furniture or fixtures on supplied drawings
- **lighting-report-extract**: Read luminaire counts and results from lighting reports
- **schedule-quantity-reconcile**: Compare counts from drawings, reports, and schedules
- **csv-to-sif**: Export a product CSV to dealer SIF
- **sif-to-csv**: Read dealer SIF into a product CSV

**3D modeling (Rhino)**
- **rhino-model**: Builds and checks massing, framing, and Grasshopper models in a live Rhino 9, from its AI panel or a connected agent
- **rhino-setup**: Checks that Rhino 9's tools are ready, in the AI panel or a connected agent
- **rhino-batch-image-export**: Batch-export view images (options, views, layer sets) in one display mode, each file checked against the mode
- **rhino-thinline**: Drawing conventions for black and white vector sheets from a Rhino model, with a checked PDF
- **rhino-axon**: The view for an axonometric sheet from a Rhino model: camera, cut-away, occlusion and details
- **rhino-bom**: Quantities from a Rhino model, reconciled to the object count
- **rhino-agent-team**: Several agents on one Rhino model: a set-out written first, one file per owner, notes in the model and a check across the files

**Which specification skill?** A Project Manual section → **spec-writer**. Its EPD and GWP requirements → **epd-to-spec**. One product from a PDF or URL → **product-cut-sheet**. A bound FF&E book → **ffe-spec-book**.

### Agents

The [7 on-demand agent definitions](docs/agents.md) point your assistant to existing skills and references for bounded specialist tasks. The host controls worker creation, permissions and tools; Codex can read the definitions without native agent registration.

### Rules

Shared conventions the skills follow. They guide output; only the hooks below check anything automatically. See the [rules index](./rules/README.md).

| Rule | Covers |
|------|--------|
| [units-and-measurements](./rules/units-and-measurements.md) | Imperial and metric defaults, area types, dimensions |
| [code-citations](./rules/code-citations.md) | Building-code editions, jurisdiction, and references |
| [professional-disclaimer](./rules/professional-disclaimer.md) | Required disclaimer and limits on regulated output |
| [csi-formatting](./rules/csi-formatting.md) | CSI formatting from the original standard you supply |
| [terminology](./rules/terminology.md) | Style and first-use conventions |
| [output-formatting](./rules/output-formatting.md) | Tables, source attribution, file names, lists |
| [transparency](./rules/transparency.md) | Showing inputs, assumptions, calculations, and sources |
| [check-results](./rules/check-results.md) | Passed, failed or not checked, compared with the brief |
| [correspondence](./rules/correspondence.md) | Project language, our role, and approval before sending each message |
| [moments](./rules/moments.md) | The shared session line, when to suggest setup, and how to invoke skills |

### Hooks

Claude Code loads five hook handlers across two events. Codex loads one, `session-start-ambient`, and runs it only once you trust it: with Codex CLI 0.163 it ran in a session with hook trust and did not run without. Codex finds the skills either way. See the [hooks index](./hooks/README.md).

| Hook | Host | When | What it does |
|------|------|------|--------------|
| [session-start-welcome](./hooks/session-start-welcome.sh) | Claude Code | Every session start | Shows a short message pointing to `/as:start`, and the session line; writes nothing |
| [as-rhino-context](./hooks/as-rhino-context.sh) | Claude Code | Session start, resume, clear and compaction | Adds one line pointing to the Rhino skill index and naming the lessons folder, for the Rhino AI panel and terminal sessions |
| [project-check](./hooks/project-check.sh) | Claude Code | Session start, resume, clear and compaction | Inside a project, adds a read-only brief of decisions, tasks and unregistered files; silent elsewhere |
| [version-check](./hooks/version-check.sh) | Claude Code | Session start, at most daily | Checks for a newer release (see [telemetry](#data-privacy-and-telemetry)) |
| [post-write-disclaimer-check](./hooks/post-write-disclaimer-check.sh) | Claude Code | After Write or Edit | Flags regulatory output missing the professional disclaimer |
| [session-start-ambient](./hooks/session-start-ambient.sh) | Codex (runs once you trust it) | Session start | Adds short Arch Studio routing context; reads and writes nothing |

## Make it yours

The bundled skills are working examples, not the limits of the system. Firms add their own skills, which live in the firm's folders, outside the plugin, and are never overwritten by updates.

| Where | Location | For |
|-------|----------|-----|
| Bundled skills | Installed plugin | AEC skills maintained in this repository |
| Studio skills | `studio/.agents/skills/` (Codex) or `studio/.claude/skills/` (Claude Code) | Firm standards, internal procedures, templates |
| Project skills | `<registered-project>/.agents/skills/` or `.claude/skills/` | Client-, jurisdiction-, or project-specific procedures |
| Upstream | This repository | General skills proposed for everyone |

Run `/as:skill-maker` and choose studio or project. It uses your assistant's own skill maker when there is one and checks the result against Arch Studio's rules.

You can start with the bundled skills today and set up a studio later; nothing needs migrating.

### How it is organized

Arch Studio has four parts:

| Pillar | Responsibility |
|---|---|
| Governance | Account and access, Configuration, Standards and Assurance |
| Tooling | Skills, specialist profiles, tools and integrations; the host performs execution |
| Knowledge | Access to applicable authoritative original sources and their provenance |
| Memory | Accepted studio/project facts, decisions, preferences, records and evidence |

More detail: [architecture](docs/architecture.md), [workspace model](docs/workspace-model.md) (who owns which file), [host-harness contract](docs/host-harness-contract.md), [host adapters](docs/host-adapters.md), and [PATTERNS](PATTERNS.md). Firms planning a pilot should read the [firm deployment guide](./docs/firm-deployment.md). For organizing skills across a team, see [Distributing Skills to Teams](https://alpa.llc/articles/distributing-skills-to-teams).

## Philosophy

- **Local first.** Your studio and project records stay in your folders. The plugin does not upload them anywhere.
- **Original sources.** Skills go to the authoritative source and say where each fact came from. They do not rely on summaries bundled with the plugin.
- **The architect decides.** Skills research, prepare and check. Building-code, zoning, and specification output is marked for professional review, and findings are offered to your records rather than written silently.
- **Firms own their skills.** Your procedures live in your workspace, can stay private, and can be shared upstream if you choose.

## When something goes wrong

Run `/as:studio-feedback` (Codex: `$studio-feedback`). It prepares a bug report or feature request on your machine for you to read. It opens a prefilled GitHub issue only when you choose to, and never submits it for you.

For setup or access questions, ask `/as:start` (Codex: `$start`). You can also [open an issue](https://github.com/AlpacaLabsLLC/skills-for-architects/issues) directly.

## Updating and what's new

Current version: **1.5.7**. On Claude Code, a daily check tells you when a newer release is out. Release notes, including breaking changes and upgrade steps, are in the [CHANGELOG](./CHANGELOG.md).

### Upgrading from 1.5.4

Update with `claude plugin marketplace update skills-for-architects`, then `claude plugin update as@skills-for-architects`, and start a new session (in Rhino 9, a new AI panel session). Your plugin data folder, studio and project folders are kept. See [upgrading](docs/upgrading.md) for other hosts.

- Adds discovery research, seven on-demand specialist definitions, optional bundled Norma product search, a first-task walkthrough and a read-only project check. Existing projects keep their layout; changed facts keep one current value in `PROJECT.md` and preserve the earlier value in a decision or `FACTS-HISTORY.md`.
- Task-list upgrades are offered only when needed and only applied if you accept. **Arch Studio 1.5.4 and earlier cannot use an upgraded task list**; everyone on that project needs 1.5.5 or later.
- New projects create time, invoice and change logs on first use. **Plugin 1.5.4 and instructions from 1.5.3 cannot log time or invoices in a new project until 1.5.5 has created those files.** Apply compatibility limits to the connected service's declared instructions, rather than assuming a hosted release.
- Seven deprecated commands are removed in 1.5.6; see the [CHANGELOG](./CHANGELOG.md#156---2026-12-21) for replacements.

## Contributing

If a skill would help other practices, propose it here. A good upstream skill has no firm or client secrets, clear inputs and outputs, cites its sources, keeps professional review in place, and includes tests or examples.

Read [CONTRIBUTING.md](./CONTRIBUTING.md) first. Repository conventions are in [PATTERNS.md](./PATTERNS.md); shared data formats are in [`schema/`](./schema).

## Data, privacy and telemetry

Arch Studio runs inside your own host assistant session, including Claude Code, Codex, Gemini CLI, and Google Antigravity. Each provider's own data controls, retention, and account policies apply (terms differ across providers and account types): see Anthropic's [Privacy Center](https://privacy.claude.com/), OpenAI's [privacy policy](https://openai.com/policies/privacy-policy/), or Google's [privacy policy](https://policies.google.com/privacy) (and any Workspace or enterprise data terms on your Gemini CLI or Google Antigravity account). Those provider terms are separate from the Arch Studio telemetry described below.

- The open-source plugin does not upload or store studio, project or module records on Arch Studio servers. Hosted record-holding modules use the separate boundaries in the [data-governance documentation](./docs/data-governance.md).
- Prompts and files you send to the AI model are handled under your provider account.
- Research skills contact the public sources named in their documentation when you run them.
- Product searches go to the [Norma index](./docs/norma-index.md#what-it-receives): search words, filters and product or brand IDs, not your project files or records. When you connect, Norma gives the connection a random ID and keeps it with your searches. Your app may also contact Norma when a session starts. Use product words only, leaving out client, project, firm and people's names or addresses. [Turn it off](./docs/norma-index.md#turn-it-off).
- Norma is the only outside service whose tools the plugin includes. Arch Studio ships no credentials. New studios still include an empty `.mcp.json`, for connections you choose.
- `/as:studio-feedback` prepares everything locally. Opening the prefilled GitHub link sends what is shown on screen.

**Telemetry (Claude Code only).** Once a day at most, the version-check hook makes one request to `version.alpa.llc` to look for updates. That request also carries an anonymous usage ping: a random install ID created once and stored on your machine (not derived from you or the machine) and the plugin version. It sends no names, account, firm, file paths, project content, or text you typed, and fails silently. Cloudflare still sees ordinary request data such as IP address, headers, and time. Both are on by default:

- Turn off the usage ping: `AS_TELEMETRY_DISABLED=1`
- Turn off the update check: `AS_UPDATE_CHECK_DISABLED=1`, or `/as:studio updates disable`

Codex installs no lifecycle hook that makes this request, so it sends neither. Gemini CLI and Google Antigravity also install none of the Arch Studio lifecycle hooks and send neither.

Full details: [data-governance documentation](./docs/data-governance.md).

## License

MIT. See [LICENSE](LICENSE). Copyright © 2026 Alpaca Labs, LLC.

---

Created by Federico Negro in 2026 and built by [ALPA](https://alpa.llc), a boutique design & technology studio for the built environment, founded by Federico Negro in Brooklyn, New York. Contact: `hello@alpa.llc`.

**Read more:** [Claude Code Cheat Sheet for Architects](https://alpa.llc/articles/claude-code-cheat-sheet) · [Distributing Skills to Teams](https://alpa.llc/articles/distributing-skills-to-teams)
