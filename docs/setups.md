# Recommended Arch Studio setups

Choose the tier that fits your work, then check the host and file access you actually have. These are setup choices for macOS and Windows, not a promise that every host has identical capabilities. [Host adapters](host-adapters.md), [editions](editions.md) and [data governance](data-governance.md) describe the boundaries.

## 1. Zero-CLI: everyday user

Start with Claude Desktop or ChatGPT and connect Hosted Arch Studio through the service's current onboarding at [architecturestudio.ai](https://architecturestudio.ai). Connect the optional [Norma MCP](norma-index.md) separately for product research. Use your app's supported connector interface and authentication flow; availability depends on your account and administrator settings. This route needs no terminal or IDE setup on either macOS or Windows.

Hosted Arch Studio delivers instructions. Your assistant supplies the tools and permissions to act on them. It cannot reach local project folders through the hosted service. Use supported uploads or an explicitly authorized document connector, and verify actual access before asking it to change a record. Hosted and OSS catalogs can differ.

Rhino 9's AI panel is the in-model option on both systems. Ask it to check the connection before modeling. The [tested Rhino routes](rhino.md) use Claude Code and the installed OSS plugin; the script-backed Rhino skills require that plugin. A fully zero-terminal Arch Studio installation in the panel is not established by those tests. If you need those skills, have your technology owner perform the documented installation first; hosted MCP alone does not supply their helpers. Rhino is optional for all other work.

## 2. CLI / IDE: coder and local-file studio work

Use Cursor or VS Code as your editor, alongside Claude Code, Codex or Gemini CLI, or evaluate Google Antigravity as your host. Install Arch Studio OSS using the [documented host installation](../README.md#install). Work from the real project folder so your assistant can inspect PDFs, spreadsheets, scripts and git diffs through its available tools. PDF extraction, workbook editing and rendering depend on host capabilities and local dependencies; installation alone does not verify them.

| Host | What this repository establishes | What to verify locally |
|---|---|---|
| Claude Code | Plugin skills, bundled Norma configuration and Claude Code lifecycle hooks | Permissions, Norma authentication, available file tools and any helper dependencies |
| Codex | Plugin skills and bundled Norma configuration; one trust-gated `session-start-ambient` hook; none of the Claude Code `project-check`, Rhino, disclaimer or update hooks | Actual skill discovery, Norma authentication and task-specific file access |
| Gemini CLI | Skills discovered through `gemini-extension.json`; skills-only, no bundled Norma MCP or lifecycle hooks | Discovery on your installed version; use web research where Norma connection is unverified |
| Google Antigravity | Portable skill instructions can be evaluated with the host's own supported interfaces; this repo does not establish native Arch Studio plugin installation or execution parity | Current skill loading, MCP setup, permissions and a representative task before adoption |

Cursor and VS Code are editor choices, not evidence that an assistant plugin has loaded. Verify the assistant itself. For a user-supplied third-party server, use [connect-mcp](../skills/connect-mcp/) to preview configuration, keep credentials local and check live tool discovery. No third-party server is bundled or endorsed by that procedure.

On macOS, use the host's documented installation and confirm the app sees the required executables and environment. On Windows, follow the host's supported Windows or WSL route; those environments have different paths and credentials. The [Rhino guide](rhino.md) documents Git for Windows and its tested Windows paths. Do not copy macOS launch commands into PowerShell or treat WSL tests as native Windows proof.

Keep git available for reviewable diffs and recovery. Pick a non-production folder for your first task, inspect the resulting files and verify the output before using it on a live project.

## 3. CLI + Agent Orchestration: coder and agent team

Use Arch Studio as the portable skills, rules and MCP layer inside an orchestrator, such as Orca as a local multi-agent workbench or an always-on studio coordinator. The orchestrator owns scheduling, worker creation, permissions and messaging. Arch Studio's [role definitions](agents.md) are instructions, not running workers or permission grants; installing them does not establish an orchestrator integration.

On macOS or Windows, first establish a working tier 2 host in the environment where each worker runs. Check the orchestrator's current platform support separately. Give each worker a bounded task and exclusive file ownership; designate an integrator and avoid concurrent writes to canonical studio and project records. Follow the [firm deployment guide](firm-deployment.md) for shared access, version alignment and recovery.

Pair this arrangement with Hosted Arch Studio (Cloud) for shared firm skill delivery. Self-Hosted is a deployment option to discuss with the service owner, not an installer or capability verified by this OSS repository. Confirm availability, authentication, shared-skill delivery and operational ownership before choosing it. Do not register duplicate OSS and hosted skill catalogs in a worker; the [Rhino helper exception](editions.md#choose-one-connection) still applies.

Test a small coordinated task with actual worker-creation evidence, inspect the integrated result and retain the tested host versions. Repository contract tests do not establish live multi-agent reliability on either operating system.

## Google Workspace and Microsoft 365 studios

All three tiers can work with a Google Workspace or Microsoft 365 studio. Choose the assistant and storage access your firm approves; the office suite does not dictate the AI host. Drive and SharePoint/OneDrive access require the relevant host connector or an authorized synchronized local folder. Verify read, edit and recovery behavior for the exact document before relying on it. A connected account does not imply access to every file or support for editing native cloud documents.

In the zero-CLI tier, use only the app's observed uploads and connectors. In the local-file tiers, a synchronized folder can provide local files, subject to the provider's permissions and conflict behavior. Keep one writer for each canonical record. No Google Workspace or Microsoft 365 connector is bundled merely by installing Arch Studio; administer credentials and sharing separately under the [data governance rules](data-governance.md).
