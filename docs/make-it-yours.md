# Make it yours

The bundled skills are working examples, not the limits of the system. Firms add their own skills, which live in the firm's folders, outside the plugin, and are never overwritten by updates.

| Where | Location | For |
|-------|----------|-----|
| Bundled skills | Installed plugin | AEC skills maintained in this repository |
| Studio skills | `studio/.agents/skills/` (Codex) or `studio/.claude/skills/` (Claude Code) | Firm standards, internal procedures, templates |
| Project skills | `<registered-project>/.agents/skills/` or `.claude/skills/` | Client-, jurisdiction-, or project-specific procedures |
| Upstream | This repository | General skills proposed for everyone |

Run `/as:skill-maker` and choose studio or project. It uses your assistant's own skill maker when there is one and checks the result against Arch Studio's rules.

You can start with the bundled skills today and set up a studio later; nothing needs migrating.

## Share a skill with everyone

If a skill would help other practices, propose it here. A good upstream skill has no firm or client secrets, clear inputs and outputs, cites its sources, keeps professional review in place, and includes tests or examples.

Read [CONTRIBUTING.md](../CONTRIBUTING.md) first. Repository conventions are in [PATTERNS.md](../PATTERNS.md); shared data formats are in [`schema/`](../schema).
