# Upgrading

## How to update

**Claude Code:** update with `claude plugin marketplace update skills-for-architects`, then `claude plugin update as@skills-for-architects`, and start a new session (in Rhino 9, a new AI panel session). Your plugin data folder, studio and project folders are kept.

**Codex:** update with `codex plugin marketplace upgrade skills-for-architects`, and start a new session. Your other Codex settings are kept. Tested with Codex 0.163.0, updating 1.5.4 to 1.5.5; `codex plugin list` shows the installed version.

## From 1.5.7 to 1.5.8

- **Norma product search connects by itself** in Claude Code, Codex, Gemini CLI and Google Antigravity CLI. If you connected it before, you have nothing to do. If you added Norma yourself, [remove your own connection](norma-index.md#if-you-already-added-norma-yourself): it can hide the plugin's.
- **If you had turned Norma off** in Claude Code or Codex, the same settings still apply. In Gemini CLI and Antigravity it is new; see [how to turn it off](norma-index.md#turn-it-off).

## From 1.5.4 to 1.5.5

- **Your projects stay as they are.** Skills read and extend the layout a project already has, including 8-column task lists and `TASKS.md`. Nothing is converted because you updated or because a skill ran.
- **The task list upgrade is optional.** It adds waiting, deferred and notes. The task skill shows every change first, needs a yes, keeps the original file and can undo it. **Arch Studio 1.5.4 and earlier cannot use an upgraded list,** so everyone on the project needs 1.5.5 or later before you accept it.
- **New projects start with fewer files.** `TIME.csv`, `INVOICES.csv` and `CHANGES.csv` appear on first use. **Plugin 1.5.4 and instructions from 1.5.3 cannot log time or invoices in a new project** until 1.5.5 has created those files.
- **Norma product search is included.** See [what it receives and how to turn it off](norma-index.md). If you already added Norma yourself, see [what happens](norma-index.md#if-you-already-added-norma-yourself).
- **Seven deprecated skills are removed in 1.5.6.** They remained available in 1.5.5. The [CHANGELOG](../CHANGELOG.md) lists what to use instead.

Hosted delivery is versioned separately. Check the connected service’s declared version and capability contract before applying an older-version limit; no current hosted version is asserted here.

## From 1.5.3

1.5.4 removed three things, with no aliases. They are gone in 1.5.5 too:

- The `norma` skill is gone: describe the task or name the skill. Norma is now a separate product index; see [Norma index](norma-index.md).
- Help formerly provided by `norma-support` now belongs to `start` (`/as:start`) in 1.5.6.
- The agents (the Norma worker and seven specialists) are gone: name the skill instead. Every skill runs as before.
