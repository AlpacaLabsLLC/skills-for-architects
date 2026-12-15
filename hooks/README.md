# Hooks

Hooks are event-driven automations that run automatically during Codex or Claude Code sessions. Unlike skills (invoked manually) and rules (reference documents), hooks fire on lifecycle events — at session start or after a file is written or edited.

## Available Hooks

| Hook | Event | What it does |
|------|-------|-------------|
| [session-start-ambient](./session-start-ambient.sh) | Codex `SessionStart` (runs once you trust it) | Adds compact Arch Studio routing context to root sessions without reading or writing state |
| [session-start-welcome](./session-start-welcome.sh) | Every session start | Shows a short message pointing to `/as:start`, and the session line; writes nothing |
| [as-rhino-context](./as-rhino-context.sh) | Claude Code `SessionStart` (startup, resume, clear, compact) | Adds one line pointing to the Rhino skill index with this installed version's path |
| [project-check](./project-check.sh) | Claude Code `SessionStart` (startup, resume, clear, compact) | Inside an Arch Studio project, adds a short brief: the project, its correspondence language and our role when recorded, latest decisions, open tasks and unregistered files. Silent anywhere else |
| [post-write-disclaimer-check](./post-write-disclaimer-check.sh) | After Write or Edit | Flags a regulatory output (zoning, occupancy, code analysis) that is missing the professional disclaimer |
| [version-check](./version-check.sh) | Enabled session startup, at most daily | Checks for a newer release and notifies once per version |

Claude Code loads five of these across two events. Codex loads one, `session-start-ambient`, and runs it only once you trust it: with Codex CLI 0.163 it ran in a session with hook trust and did not run without. Codex finds the skills either way.

Gemini CLI loads no Arch Studio lifecycle hooks. Claude hooks use an explicit manifest path so Gemini cannot discover them as `hooks/hooks.json`.

## Installation

None. Claude Code hooks ship via [`claude-hooks.json`](./claude-hooks.json); the Codex-only ambient hook ships via [`codex-hooks.json`](./codex-hooks.json). Both register with their respective plugin package when enabled.

```bash
claude plugin install as@skills-for-architects
```

Run `/hooks` in Claude Code to confirm they're loaded. Disable them by disabling the plugin, or per-session via `/hooks`.

> Versions ≤ 1.1.3 distributed these hooks as a `settings-snippet.json` requiring a manual merge into `~/.claude/settings.json`. If you did that merge, remove those entries — the plugin now registers the same hooks itself, and the old entries point at a path that no longer exists.

## Behavior

The Claude Code hooks surface their output so Claude actually receives it (stderr with exit 0 is shown to no one in Claude Code):

- **session-start-welcome** (SessionStart, every new session) checks the required plugin files, then emits a short visible message, "Arch Studio: run /as:start to see what it can do, or describe your architecture or firm work.", and the session line from `rules/moments.md`. It writes nothing and does not rewrite the user's first response. With a plugin file missing, the message says discovery is incomplete instead.
- **as-rhino-context** (SessionStart) is plain `sh` with `tr` and `sed`, because the Rhino AI panel has no `node`, passes a broken Python environment on macOS, and a Windows PC may have no Python at all. It emits one short `additionalContext` line naming `skills/as-rhino-index.md`, which the model reads by path with `run_python` only when the user names an as-rhino skill or Arch Studio in Rhino. It never blocks; any problem means no output and exit 0.
- **project-check** (SessionStart) is plain `sh` with `awk`, `sed`, `find` and `grep`. It looks for the nearest PROJECT.md with a `Format version` row, at or above the session's folder, and reads that project's records and file names. The brief is at most about 3,000 bytes and goes to the assistant, so project names and task titles reach the model provider as they do when the assistant reads those files. It warns when the folder is not the official copy PROJECT.md names, when registers differ from that copy, when a git copy is behind its remote as of the last fetch, when a git project is in a synced folder, and when files are not downloaded. It never opens a network path named in PROJECT.md. Anything it cannot read is reported as not checked. It writes nothing, uses no network and never blocks. `project-check.sh --text <folder>` prints the same check with the list of files; the `project` skill uses it on request.
- **post-write-disclaimer-check** (PostToolUse) emits JSON `{"decision": "block", "reason": …}` on stdout on findings, which surfaces the reason to Claude so it restores the disclaimer block.
- **version-check** (SessionStart) is on by default. The first session seeds a private local cache silently. Later sessions make at most one two-second request per 24 hours, fail silently, and notify once for each newer version. The same request carries the anonymous usage ping (a random local install ID and the plugin version). Disable the update notice with `AS_UPDATE_CHECK_DISABLED=1` or `/as:studio updates disable`; disable the ping with `AS_TELEMETRY_DISABLED=1`. With both off the hook does no filesystem or network work.

The deterministic preference helper lives with the owning `/as:studio` skill; it is not a hook.

To downgrade the disclaimer hook to advisory-only, replace its JSON emission with a plain `exit 0` at the finding point in the script (the finding then goes unseen).

### post-write-disclaimer-check

Checks written or edited `.md` files for the `<!-- architecture-studio:requires-disclaimer -->` marker that regulatory skills emit. If the marker is present but the canonical disclaimer block is missing (or the marker appears more than once), it emits a `block` decision telling Claude to restore the block from `rules/professional-disclaimer.md`. Marker-driven — silent on files without the marker. Edit provides no full content in its tool input, so the hook always reads the file from disk.


## Customization

Each `.sh` script is a standalone sh or bash file, portable across macOS (BSD sed/grep), Linux and Git Bash on Windows, with no Python, node or jq required. `claude-hooks.json` runs each one through `sh` or `bash` on its quoted path. Claude Code runs hook commands with `sh -c` on macOS and Linux and with Git Bash on Windows, or with PowerShell when Git Bash isn't installed ([hooks reference](https://code.claude.com/docs/en/hooks#exec-form-and-shell-form)); without Git for Windows these hooks don't run, and Claude Code reports them as non-blocking errors. Edit to fit your workflow:

- Downgrade enforcement to advisory: replace the JSON `block` output with `exit 0`
