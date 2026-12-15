# Rhino 9

The Rhino skills run in Rhino 9 on macOS and Windows. There are two ways in, with the same skills in both. Install the plugin [in Claude Code](../README.md#install), at user scope (the default), for either. On Windows, also install [Git for Windows](https://git-scm.com/downloads/win): Claude Code runs the plugin's hooks in Git Bash, and without it the panel never gets the startup line that points it to the Rhino skills ([hooks reference](https://code.claude.com/docs/en/hooks#exec-form-and-shell-form)). No Python is needed on the computer.

## Way 1: from Rhino's AI panel

For working in Rhino with an agent beside you.

1. Open a model in Rhino 9 and start a new AI panel session. The panel reads your user settings, so it runs the plugin's startup hook, which points it to the Rhino skills.
2. Name the skill or Arch Studio, for example "Use Arch Studio rhino-setup to check the connection", then "Use /as:rhino-model to model a 12 by 16 ft shed with a gable roof".

Tested in Rhino 9's AI panel with Claude Code, once each, on pre-release builds. On macOS (build `173b1e1`), `rhino-setup` passed and `rhino-model` built a 12 by 16 ft gable shed. On Windows 11 (10.0.26200) with Rhino 9.1.26315, all five Rhino skills that drive a document (`rhino-setup`, `rhino-model`, `rhino-batch-image-export`, `rhino-bom` and `rhino-axon`) ran in the panel on an earlier build, with the skill index opened by hand before the startup-hook fix; on build `584e284`, a new panel session found the skills through the startup line and `rhino-setup`'s connection check passed. The terminal results are under Way 2. These are single runs, not reliability measurements.

## Way 2: from your terminal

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

**Both ways:** macOS and Windows, with Git for Windows on Windows. Claude Code has been run both ways in, in single runs on pre-release builds. **Codex** works from the terminal once its `rhino` server pre-approves Rhino's tools (once, on macOS): in `~/.codex/config.toml`, under `[mcp_servers.rhino]`, add `default_tools_approval_mode = "approve"`. That run (Codex CLI 0.163, build `6e86f3f`) covered `rhino-setup`'s smoke test and a 12 by 16 ft gable shed whose requirements check passed, against a headless document's own Rhino MCP server rather than `MCPConnect`'s router entry. Without the line, `codex exec` still reads the document with `get_context` but refuses `run_python`, so no skill script runs. The AI panel has been tested with Claude Code only; a plugin installed in Codex is not loaded by the panel (read from McNeel's plugin, not tested). A custom agent prompt or an extra MCP server set in Rhino's AI settings can override the plugin's startup line; if the panel does not find the Arch Studio skills, reset those settings. The skills that run helper scripts need the installed plugin and are not available through hosted MCP. `rhino-axon` and `rhino-thinline` draw one sheet per document; a second sheet goes in another document that holds the model. Known limits are in the [CHANGELOG](../CHANGELOG.md).

## Teams and the hosted MCP

Install the plugin or connect the hosted MCP, not both ([editions](editions.md)). The exception is Rhino: the Rhino skills that run helper scripts (`rhino-agent-team`, `rhino-batch-image-export`, `rhino-thinline`, `rhino-axon`, `rhino-bom`, and `rhino-model`'s requirements check) are plugin-only for now, so every teammate in a Rhino team installs the plugin, on the same release ([firm deployment](firm-deployment.md#rhino-agent-teams)).
