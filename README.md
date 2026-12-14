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
[![skills: 69](https://img.shields.io/badge/skills-69-blue)](./skills/README.md)
[![website: architecturestudio.ai](https://img.shields.io/badge/website-architecturestudio.ai-blue)](https://architecturestudio.ai)
[![Last commit](https://img.shields.io/github/last-commit/AlpacaLabsLLC/skills-for-architects)](https://github.com/AlpacaLabsLLC/skills-for-architects/commits/main)

**Current release: 1.5.4**

</div>

Arch Studio is a framework that helps an architecture studio build its own AI practice. It helps you decide how AI is governed in your studio, which practice areas it covers, what it remembers, and which tools it uses, then carries those decisions into [Claude Code](https://code.claude.com/docs) or [Codex](https://developers.openai.com/codex/).

## Contents

- [How it works](#how-it-works)
- [Two editions](#two-editions)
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

Before a studio can trust AI with real work, it has to make a few decisions. Arch Studio gives each one a place to live and keeps the assistant inside it.

- **Governance: who approves what.** Adopt your own AI-use policy or start from the default one. The assistant works within it. It shows a work plan before larger jobs, offers findings to your records instead of writing them on its own, and marks building-code, zoning and specification output for professional review. The architect still signs off.
- **Practice areas: where AI helps.** Skills are grouped by [practice area](docs/practice-clusters.md), from due diligence and programming to specifications and FF&E. Use the areas that fit your practice and ignore the rest.
- **Memory: what the studio remembers.** Studio settings, project facts, decisions, documents, tasks and time live in plain files in folders you own, so the next session can pick up where the last one ended.
- **Tooling: what the assistant can use.** Start with the 69 bundled skills as working references. Then write your own with `/as:skill-maker`. Your skills live in your studio or project folder, and plugin updates never overwrite them.

Run `/as:studio` to set up the governance and memory side: your AI-use policy, naming and filing rules, units, jurisdiction and project phases. It shows exactly what it will create and writes nothing until you approve. Then register projects. From there, each request goes to the skill that owns it, within the rules you set. You can also skip setup and try a skill on a single task first.

## Two editions

- **Arch Studio OSS** (this repository) is the single-user setup. You install the plugin in your own Claude Code or Codex, and your studio and project records stay in local folders. It is free and MIT-licensed.
- **Arch Studio MCP** is the hosted service, for teams. It delivers Arch Studio content to a connected assistant through a signed-in firm account. It is updated separately after each plugin release, so it may be a release behind: it currently serves 1.5.3, with 1.5.3's skills (no Rhino skills or `start`; `norma` and `norma-support` are still there). It also adds hosted modules, such as the Materials Library, whose records only members of that firm can reach. It sends instructions; your assistant still does the work with its own tools, and the service cannot reach your local files. Project records stay local in both editions. Only records you save to a hosted module are held by the service ([data governance](docs/data-governance.md)).

Use one or the other, not both. To ask about Arch Studio MCP, email `hello@alpa.llc`.

## Commercial services

Arch Studio OSS is open source under the MIT license. If your studio wants help working through these decisions, writing its own skills, moving a team to Arch Studio MCP, training, or support, email ALPA at `hello@alpa.llc`.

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

### Claude Desktop

Open **Customize → Plugins → + → Add marketplace**, choose a repository source, enter `AlpacaLabsLLC/skills-for-architects`, and install **Arch Studio**. Workspace, hook, and subagent behavior depends on the Claude surface and permissions your organization enables; the workflow below is tested with Claude Code.

### Rhino 9

The Rhino skills run in Rhino 9 on macOS and Windows. There are two ways in, with the same skills in both. Install the plugin in Claude Code as above, at user scope (the default), for either. On Windows, also install [Git for Windows](https://git-scm.com/downloads/win): Claude Code runs the plugin's hooks in Git Bash, and without it the panel never gets the startup line that points it to the Rhino skills ([hooks reference](https://code.claude.com/docs/en/hooks#exec-form-and-shell-form)). No Python is needed on the computer.

#### Way 1: from Rhino's AI panel

For working in Rhino with an agent beside you.

1. Open a model in Rhino 9 and start a new AI panel session. The panel reads your user settings, so it runs the plugin's startup hook, which points it to the Rhino skills.
2. Name the skill or Arch Studio, for example "Use Arch Studio rhino-setup to check the connection", then "Use /as:rhino-model to model a 12 by 16 ft shed with a gable roof".

Tested in Rhino 9's AI panel with Claude Code, once each, on pre-release builds. On macOS (build `173b1e1`), `rhino-setup` passed and `rhino-model` built a 12 by 16 ft gable shed. On Windows 11 (10.0.26200) with Rhino 9.1.26315, all five Rhino skills that drive a document (`rhino-setup`, `rhino-model`, `rhino-batch-image-export`, `rhino-bom` and `rhino-axon`) ran in the panel on an earlier build, with the skill index opened by hand before the startup-hook fix; on build `584e284`, a new panel session found the skills through the startup line and `rhino-setup`'s connection check passed. The terminal results are under Way 2. These are single runs, not reliability measurements.

#### Way 2: from your terminal

For automation and agent teams: Claude Code, or another agent, connected to Rhino 9 through its built-in Rhino MCP server. Nothing else needs installing in Rhino.

1. Add the `rhino` server to your agent **one way, not both**, or it is registered twice:
   - **Either** in Rhino 9, run `MCPConnect` and choose Install next to your agent (Claude Code, Codex, Cursor, Gemini CLI, Windsurf or OpenCode). It adds a `rhino` server to that agent's user settings.
   - **Or**, for Claude Code, add it from a terminal:
     - macOS (Terminal): `claude mcp add --scope user rhino -e RHINO_MCP_DEFAULT_VERSION=9 -- "$HOME/Library/Application Support/McNeel/Rhinoceros/ai/bin/rhino-mcp-router"`
     - Windows (PowerShell): `claude mcp add --scope user rhino -e RHINO_MCP_DEFAULT_VERSION=9 -- "$env:APPDATA\McNeel\Rhinoceros\ai\bin\rhino-mcp-router.exe"`

   This Windows path (`%APPDATA%\McNeel\Rhinoceros\ai\bin`) worked in a terminal run on a pre-release build (`576e603`). `MCPConnect` writes the right path on either system.

   `RHINO_MCP_DEFAULT_VERSION=9` sets the connection's default version to 9, the version it uses when it has to start a Rhino itself because no Rhino 9 server is running. `MCPConnect`'s entry leaves it out by default; its Advanced options list a Default version setting. To set it for every agent instead, in PowerShell: `[Environment]::SetEnvironmentVariable("RHINO_MCP_DEFAULT_VERSION", "9", "User")`, then start a new terminal.
2. Open the model in Rhino 9 and start its MCP server with `MCPStart`, or turn on "Load MCP server at startup" in Rhino's AI settings. The agent then works on that document.
3. In a terminal, `claude mcp list` should show `rhino` as connected. Start a new session and name the skill, for example "Use /as:rhino-setup to check the connection". In Claude Code the skills load as plugin skills; the startup hook still names their lessons folder.

Tested once on Rhino 9.0.26300 for Mac with Claude Code, on a pre-release build (`ebfaf34`): from a clean install and the entry above without `RHINO_MCP_DEFAULT_VERSION` (the plugin loaded with `--plugin-dir` under the tester's normal login, and Rhino's MCP server started on a document with no window instead of with `MCPStart`), the agent ran `rhino-setup`, modeled a 12 by 16 ft gable shed whose requirements check passed, and exported an axonometric sheet whose sheet and PDF checks passed. On that Mac, which also had Rhino 8 and its MCP package, the agent's first call started Rhino 8 instead of using the Rhino 9 server. On Windows 11 (10.0.26200) with Rhino 9.1.26315, on a pre-release build (`584e284`), the Windows entry above, with `RHINO_MCP_DEFAULT_VERSION=9`, started Rhino 9 by itself when no Rhino was running, and this way in ran `rhino-setup`, `rhino-model` (also with a layout active), `rhino-batch-image-export`, `rhino-bom` and `rhino-axon`, each passing once, and lessons were saved by `rhino-model` (one) and `rhino-axon` (two). `rhino-thinline` and `rhino-agent-team` also ran headless on Windows, so all seven Rhino skills have run on Windows, in single runs on pre-release builds. Not yet tested on macOS: the entry with `RHINO_MCP_DEFAULT_VERSION=9` and a model started with `MCPStart` in a visible window; on either system: agents other than Claude Code and Codex, and Codex through `MCPConnect`'s router entry.

**Agent teams** (`rhino-agent-team`) need one agent per owner file, each with that file open in Rhino 9 and Rhino's `run_python` tool, and every machine on the same plugin release. On macOS, neither way in has been run with a team yet; on Windows, `rhino-agent-team` ran headless. The team's measured runs used a test harness with documents opened without a window.

**Both ways:** macOS and Windows, with Git for Windows on Windows. Claude Code has been run both ways in, in single runs on pre-release builds. **Codex** works from the terminal once its `rhino` server pre-approves Rhino's tools (once, on macOS): in `~/.codex/config.toml`, under `[mcp_servers.rhino]`, add `default_tools_approval_mode = "approve"`. That run (Codex CLI 0.163, build `6e86f3f`) covered `rhino-setup`'s smoke test and a 12 by 16 ft gable shed whose requirements check passed, against a headless document's own Rhino MCP server rather than `MCPConnect`'s router entry. Without the line, `codex exec` still reads the document with `get_context` but refuses `run_python`, so no skill script runs. The AI panel has been tested with Claude Code only; a plugin installed in Codex is not loaded by the panel (read from McNeel's plugin, not tested). A custom agent prompt or an extra MCP server set in Rhino's AI settings can override the plugin's startup line; if the panel does not find the Arch Studio skills, reset those settings. The skills that run helper scripts need the installed plugin and are not available through hosted MCP. `rhino-axon` and `rhino-thinline` draw one sheet per document; a second sheet goes in another document that holds the model. Known limits are in the [CHANGELOG](./CHANGELOG.md).

### Check that it works

Type `/as:studio` in Claude Code, or `$studio` in Codex. It offers four paths: set up a studio, use the skills without setup, open an existing studio, or learn on a fictional practice project. Nothing is created (no studio, project, ALPA account, cloud store, or git repository) until you approve an exact local folder. Using the skills without setup creates no workspace files; a skill creates only the output you ask for.

New to AI assistants? Start the six-module course with `/as:learn` (Codex: `$learn`).

For teams, Arch Studio MCP is connected rather than installed; see [Two editions](#two-editions). Install the plugin or connect the MCP, not both: the MCP delivers instructions only, does not run skills, and cannot reach your local files. The exception is Rhino: the Rhino skills that run helper scripts (`rhino-agent-team`, `rhino-batch-image-export`, `rhino-thinline`, `rhino-axon`, `rhino-bom`, and `rhino-model`'s requirements check) are plugin-only for now, so every teammate in a Rhino team installs the plugin, on the same release ([firm deployment](docs/firm-deployment.md#rhino-agent-teams)). See [release delivery](docs/release-delivery.md).

## The basic workflow

1. **start** — Run `/as:start` to see the Arch Studio card: what is installed and connected, and prompts to try.
2. **studio** — Run `/as:studio` to record your studio's policy, conventions and projects, or skip setup and go straight to a task. Skills work either way. Describe what you need in plain words and the skill that owns it takes it; for larger jobs, **workplan** shows you a work plan (steps, skills, and outputs) before starting.
3. **Research skills** — Site, zoning, property, product, and EPD skills fetch original sources and cite them. For example, **nyc-property-report** gathers landmarks, permits, violations, ownership, housing, and BSA records into one report.
4. **Specification and presentation skills** — **spec-writer**, **epd-to-spec**, **product-cut-sheet**, **slide-deck-generator** and others prepare documents from the research. Anything regulatory is marked for professional review.
5. **Record skills** — **project**, **receive**, **meeting-minutes**, **tasklist** and **timetracker** keep facts, documents, decisions, tasks, and time in your project folder. They offer what to save rather than writing silently, and time is logged only in amounts you confirm.
6. **skill-maker** — When your firm repeats a procedure, run `/as:skill-maker` to turn it into a studio or project skill.

Not sure what is available? `/as:tool-catalog` lists every skill on your host. `/as:studio` stays the place for studio administration. Optional [default preferences](skills/studio/references/assistant-preference.md) make your assistant use Arch Studio by default for architecture and project work; they need a supported target, an exact diff, and your approval.

**Host syntax.** Claude Code uses `/as:<skill>`; Codex uses `$<skill>`. `as` is the plugin namespace. Use the exact name your assistant shows.

## What's inside

69 skills, 8 rules, and 5 hooks. Everything installs together. The full catalog, with inputs and outputs, is in [skills/README.md](./skills/README.md).

### Skills

**Getting started and studio**
- **start** — Shows the Arch Studio card: release, what is set up, and prompts to try (plugin only; with the hosted MCP, `as_connect` is the card)
- **support** — Help with setup, access, memory, and troubleshooting
- **studio** — Set up or open a studio and register projects
- **tool-catalog** — Lists the skills available on your host
- **learn** — Six-module, resumable course using a sample museum project
- **skill-maker** — Create or update your own studio or project skills
- **studio-feedback** — Prepare a bug report or feature request for you to review and send

**Project records**
- **project** — Set up a project and keep its facts and decisions
- **receive** — File received and authored documents, keeping original filenames
- **workplan** — Prepare a work plan before larger work starts
- **meeting-minutes** — Minutes from notes or transcripts, decisions kept separate from discussion
- **site-visit-report** — Site-visit records: what was seen, what was reported, and follow-ups
- **tasklist** — Project or studio task list (`TASKS.csv`)
- **timetracker** — Logs only time you confirm (`TIME.csv`)

**Proposals, agreements and invoices**
- **proposal** — Prepare and register proposals; protects terms once issued
- **agreement** — Keep agreement scope on hand and check work against it
- **invoice** — Append-only invoice ledger from billing facts you supply

**Professional practice**
- **architecture-knowledge** — Plain explanations of US practice terms: phases, CD sets, AIA contracts, CSI/NCS

**Research**
- **discovery-research** — Papers, open-source projects, apps and articles on a scope, with every claim traced to a source ledger

**NYC due diligence**
- **nyc-landmarks** — Landmark and historic-district check (LPC)
- **nyc-dob-permits** — DOB permits and job filings
- **nyc-dob-violations** — DOB and ECB violations
- **nyc-acris** — Deeds, mortgages, liens, and sales (ACRIS)
- **nyc-hpd** — HPD violations, complaints, and registration
- **nyc-bsa** — BSA variances and special permits
- **nyc-property-report** — All of the above in one report

**Site planning**
- **environmental-analysis** — Climate, sun, flood, seismic, soil, and topography
- **mobility-analysis** — Transit, walking, cycling, and airport access
- **demographics-analysis** — Population, income, age, housing, and jobs
- **site-history** — Neighborhood context, landmarks, and planned development

**Zoning**
- **zoning-analysis-nyc** — NYC FAR, height, setbacks, and uses for a lot
- **zoning-envelope** — Interactive 3D view of the buildable envelope

**Programming**
- **workplace-programmer** — Office programs from headcount and work style
- **occupancy-calculator** — Building-code occupant loads, egress, and plumbing fixtures

**Specifications**
- **spec-writer** — Project Manual sections, with review markers
- **epd-to-spec** — EPD submittal requirements and GWP limits for a specification section

**Sustainability**
- **epd-research** — Find EPDs by material or category
- **epd-parser** — Pull GWP and other impacts from an EPD PDF
- **epd-compare** — Compare EPDs side by side, including LEED eligibility

**FF&E and materials**

For product search, connect the optional [Norma index](https://normaindex.com) MCP (`https://mcp.normaindex.com`, no login); product-research and product-match use it when it is connected, ffe-spec-book suggests it when an item has no product, and all three work without it. Setup: [docs/norma-index.md](./docs/norma-index.md).

- **product-research** — Find products from a design brief
- **product-match** — Find similar products from an image, name, or description
- **product-pair** — Suggest pieces that go with a product
- **product-url-clip** — Save a product page as evidence without adopting it
- **product-spec-bulk-fetch** — Pull specs from a list of product URLs
- **product-spec-pdf-parser** — Pull specs from product PDFs and price books
- **product-data-import** — Turn product information into schedule-ready rows
- **product-data-cleanup** — Normalize casing, dimensions, units, and materials
- **product-enrich** — Tag products by category, color, material, and style
- **product-image-processor** — Download, resize, and remove backgrounds from product images
- **product-library** — Your firm's reusable product library
- **product-audit** — Check products or a schedule against their sources
- **product-cut-sheet** — One-product cut sheet from a PDF or URL
- **ffe-spec-book** — Assemble cut sheets into an FF&E book
- **master-schedule** — Adopt, revise, and reconcile the project FF&E schedule
- **drawing-quantity-extract** — Count furniture or fixtures on supplied drawings
- **lighting-report-extract** — Read luminaire counts and results from lighting reports
- **schedule-quantity-reconcile** — Compare counts from drawings, reports, and schedules
- **csv-to-sif** — Export a product CSV to dealer SIF
- **sif-to-csv** — Read dealer SIF into a product CSV

**Presentations**
- **slide-deck-generator** — Self-contained HTML slide decks
- **color-palette-generator** — Color palettes with contrast checks
- **resize-images** — Resize images for web, social, slides, and print

**3D modeling (Rhino)**
- **rhino-model** — Builds and checks massing, framing, and Grasshopper models in a live Rhino 9, from its AI panel or a connected agent
- **rhino-setup** — Checks that Rhino 9's tools are ready, in the AI panel or a connected agent
- **rhino-batch-image-export** — Batch-export view images (options, views, layer sets) in one display mode, each file checked against the mode
- **rhino-thinline** — Drawing conventions for black and white vector sheets from a Rhino model, with a checked PDF
- **rhino-axon** — The view for an axonometric sheet from a Rhino model: camera, cut-away, occlusion and details
- **rhino-bom** — Quantities from a Rhino model, reconciled to the object count
- **rhino-agent-team** — Several agents on one Rhino model: a set-out written first, one file per owner, notes in the model and a check across the files

**Which specification skill?** A Project Manual section → **spec-writer**. Its EPD and GWP requirements → **epd-to-spec**. One product from a PDF or URL → **product-cut-sheet**. A bound FF&E book → **ffe-spec-book**.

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
| [moments](./rules/moments.md) | The shared session line, when to suggest setup, and how to invoke skills |

### Hooks

Claude Code loads four hook handlers across two events. Codex loads one, `session-start-ambient`, and runs it only once you trust it: with Codex CLI 0.163 it ran in a session with hook trust and did not run without. Codex finds the skills either way. See the [hooks index](./hooks/README.md).

| Hook | Host | When | What it does |
|------|------|------|--------------|
| [session-start-welcome](./hooks/session-start-welcome.sh) | Claude Code | Every session start | Shows a short message pointing to `/as:start`, and the session line; writes nothing |
| [as-rhino-context](./hooks/as-rhino-context.sh) | Claude Code | Session start, resume, clear and compaction | Adds one line pointing to the Rhino skill index and naming the lessons folder, for the Rhino AI panel and terminal sessions |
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

For setup or access questions, ask `/as:support`. You can also [open an issue](https://github.com/AlpacaLabsLLC/skills-for-architects/issues) directly.

## Updating and what's new

Current version: **1.5.4**. On Claude Code, a daily check tells you when a newer release is out. Release notes, including breaking changes and upgrade steps, are in the [CHANGELOG](./CHANGELOG.md).

### Upgrading from 1.5.3

Update with `claude plugin marketplace update skills-for-architects`, then `claude plugin update as@skills-for-architects`, and start a new session (in Rhino 9, a new AI panel session). Your plugin data folder, studio and project folders are kept. This release removes three things, with no aliases:

- The `norma` skill is gone: describe the task or name the skill; `workplan` plans larger jobs. Norma is now a separate product index; connect it for product search as in [docs/norma-index.md](./docs/norma-index.md).
- The `norma-support` skill is now `support` (`/as:support`).
- The agents (the Norma worker and seven specialists) are gone: name the skill instead. Every skill runs as before.

## Contributing

If a skill would help other practices, propose it here. A good upstream skill has no firm or client secrets, clear inputs and outputs, cites its sources, keeps professional review in place, and includes tests or examples.

Read [CONTRIBUTING.md](./CONTRIBUTING.md) first. Repository conventions are in [PATTERNS.md](./PATTERNS.md); shared data formats are in [`schema/`](./schema).

## Data, privacy and telemetry

Arch Studio runs inside your own Claude Code or Codex session. Your AI model provider's data controls, retention, and account policies apply: see Anthropic's [Privacy Center](https://privacy.claude.com/) or OpenAI's [privacy policy](https://openai.com/policies/privacy-policy/).

- The open-source plugin does not upload or store studio, project or module records on Arch Studio servers. Hosted record-holding modules use the separate boundaries in the [data-governance documentation](./docs/data-governance.md).
- Prompts and files you send to the AI model are handled under your provider account.
- Research skills contact the public sources named in their documentation when you run them.
- New studios include an empty `.mcp.json`. Arch Studio does not pick providers, set up logins, or ship credentials.
- `/as:studio-feedback` prepares everything locally. Opening the prefilled GitHub link sends what is shown on screen.

**Telemetry (Claude Code only).** Once a day at most, the version-check hook makes one request to `version.alpa.llc` to look for updates. That request also carries an anonymous usage ping: a random install ID created once and stored on your machine (not derived from you or the machine) and the plugin version. It sends no names, account, firm, file paths, project content, or text you typed, and fails silently. Cloudflare still sees ordinary request data such as IP address, headers, and time. Both are on by default:

- Turn off the usage ping: `AS_TELEMETRY_DISABLED=1`
- Turn off the update check: `AS_UPDATE_CHECK_DISABLED=1`, or `/as:studio updates disable`

Codex installs no lifecycle hook that makes this request, so it sends neither.

Full details: [data-governance documentation](./docs/data-governance.md).

## License

MIT. See [LICENSE](LICENSE). Copyright © 2026 Alpaca Labs, LLC.

---

Created by Federico Negro in 2026 and built by [ALPA](https://alpa.llc), a boutique design & technology studio for the built environment, founded by Federico Negro in Brooklyn, New York. Contact: `hello@alpa.llc`.

**Read more:** [Claude Code Cheat Sheet for Architects](https://alpa.llc/articles/claude-code-cheat-sheet) · [Distributing Skills to Teams](https://alpa.llc/articles/distributing-skills-to-teams)
