---
name: connect-mcp
description: "Connect a user-supplied MCP server in your assistant, keep credentials local and out of git, and verify live tool discovery before use."
---

# /as:connect-mcp

Connect one user-supplied Model Context Protocol (MCP) server to the selected assistant. ACC, pyRevit, Bluebeam and internal studio servers are examples of user requests, not bundled integrations, endorsements or verified compatibility claims. Do not install a server merely because its name appears here.

Read the [host contract](../../docs/host-harness-contract.md), [declaration](host-contract.json) (`skill:connect-mcp`), [host adapters](../../docs/host-adapters.md) and applicable modes in the [shared catalog](../../corpus/host-contracts.json). Use available native host tools; no Arch Studio runtime is required. This skill owns connection configuration only, not project records.

## Establish the target

Identify the assistant and installed version, operating system, user versus project scope, server name, publisher documentation and the exact supplied endpoint or launch command. Inspect existing registrations first; preserve other servers and avoid duplicates. Distinguish a local stdio process (executable, arguments, working directory and local dependencies) from a remote HTTP server (endpoint and supported authentication, such as OAuth). Never infer transport from a product name. Installing or running third-party software requires authorization covering that exact software and scope.

For studio use, resolve the current owning studio through the [context contract](../project/references/context-resolution.md). On every invocation and before resumed policy-dependent actions, read STUDIO.md's current Firm policy reference and the complete referenced policy. Preserve the actual revision read in requested evidence. If the configured policy is unreadable, pause affected actions and request access; if sources conflict, name them and pause only the affected action. Reconcile changed policy before applying prepared configuration. No configured policy or a recorded decline leaves existing governance in force without another setup interview. Standalone use needs no studio creation and reports that no studio policy was resolved. Never copy policy text or private locators into a public skill.

## Prepare a secret-free configuration preview

Before any edit, show the exact destination, scope, transport, server identity, redacted configuration diff or command, restart needs and verification action. Preserve existing authorization; obtain only missing approval of this concrete change. Use the [native mutation sequence](../../docs/workspace-model.md#native-mutation-sequence) for configuration files: retain originals and access metadata, verify preparation, guard against stale writes, apply and freshly read back the complete result. Backups and previews must not disclose existing credentials.

Never request tokens or API keys in chat. Have the user enter credentials locally through the host's supported OAuth flow, credential store or environment mechanism. Never place secrets in command arguments, shell history, logs, screenshots, skill files, committed `.mcp.json` or other repo files. Environment references are not uniformly supported: verify the selected host's actual interpolation behavior before use. Keep any necessary credential file outside the repository with restricted access; never print its values.

Inspect `.gitignore` and actual tracked status before writing local configuration. Verify exclusions with `git check-ignore` and check `git ls-files` for the exact path; an ignore entry does not protect an already tracked file. Do not put secrets into any repo file even if ignored. A shared `.mcp.json` may contain only non-secret endpoints, commands and supported environment references. Preview any `.gitignore` change too. If a credential is already tracked or exposed, stop the affected edit, report without repeating it and have the user revoke or rotate it; deleting it from the latest file does not remove git history.

## Use the selected host's supported route

Retrieve the applicable original host documentation and inspect the installed host's help before choosing syntax. These are navigation routes, not pre-authorized commands or cross-host configuration converters:

| Host | Configuration route | Check in the actual host |
|---|---|---|
| Claude Code | `claude mcp add`; project `.mcp.json` only when project scope is intended; prefer user/local scope for private settings. Consult [Claude MCP docs](https://code.claude.com/docs/en/mcp). | `claude mcp list` and the session's `/mcp` status and discovered tools. |
| Codex | `codex mcp add` or the user's `.codex/config.toml` under their home directory (`$HOME/.codex/config.toml` in POSIX shell notation); preserve TOML structure and other servers. Consult [Codex MCP docs](https://developers.openai.com/codex/mcp/). | Inspect `codex mcp --help` for supported status/login operations, then the live session's MCP status and tool discovery. |
| Gemini CLI | Use its own MCP add/settings route from [Gemini MCP docs](https://geminicli.com/docs/tools/mcp-server/); inspect `gemini mcp --help`. | Session `/mcp` status and discovered tools. Arch Studio's Gemini extension already includes the Norma index, with no login; it has no lifecycle hooks. |
| Google Antigravity | Use the installed app's MCP management/custom-server configuration from [Antigravity MCP docs](https://antigravity.google/docs/mcp). Locate its actual configuration through the app; never invent a path or assume Claude/Codex syntax. | Refresh the selected server in the app and inspect live status and discovered tools. If unavailable, report the precise user action and leave verification pending. |

On Windows, confirm the shell, executable path and quoting, including any package-runner wrapper required by that host. On macOS, confirm the process environment seen by the app. A desktop app may not inherit a terminal's environment. Do not apply another platform's paths or commands blindly. A remote OAuth login is a user action; never collect its token or infer success from an opened browser.

## Verify and finish

Reload or restart only as required by the selected host, then observe the server's live connection status and actual tool discovery. A config entry, successful add command, reachable URL or completed login alone does not prove connected. Never claim connected without an actual host check. List the tool names actually discovered; distinguish an authenticated connection with no tools from a usable tool connection. A server providing only resources or prompts is reported as such, not as tool discovery success.

Where permitted, run one harmless read-only tool against an explicitly authorized target. Do not use a write tool as a smoke test. Report connection status, discovered tools, any read-only result, host/version, configuration scope and remaining actions without secrets. If host access, authentication or discovery is unavailable or fails, report configured but unverified, authentication pending, or failed as observed; never fabricate a passing check.

Optionally offer a handoff to [/as:skill-maker](../skill-maker/SKILL.md) for a thin local studio skill using the observed tool names, purpose and permissions. Scaffold only when requested; keep credentials and private policy text out. That owner resolves the local destination and governance. Keep this server separate from Arch Studio's bundled [Norma index](../../docs/norma-index.md): do not replace Norma, alter plugin server manifests or claim the third-party server is maintained by Arch Studio.
