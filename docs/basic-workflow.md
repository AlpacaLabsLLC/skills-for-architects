# How Arch Studio works

Before a studio can trust AI with real work, it has to make a few decisions. Arch Studio gives each one a place to live and keeps the assistant inside it.

- **Governance: who approves what.** Adopt your own AI-use policy or start from the default one. The assistant works within it. It is asked to show the steps and outputs before larger jobs, offers findings to your records instead of writing them on its own, and marks building-code, zoning and specification output for professional review. The architect still signs off.
- **Practice areas: where AI helps.** Skills are grouped by [practice area](practice-clusters.md), from due diligence and programming to specifications and FF&E. Use the areas that fit your practice and ignore the rest.
- **Memory: what the studio remembers.** Studio settings, project facts, decisions, documents, tasks and time live in plain files in folders you own, so the next session can pick up where the last one ended.
- **Tooling: what the assistant can use.** Start with the 69 bundled skills as working references. Then write your own with `/as:skill-maker`. Your skills live in your studio or project folder, and plugin updates never overwrite them.

Run `/as:studio` to set up the governance and memory side: your AI-use policy, naming and filing rules, units, jurisdiction and project phases. It shows exactly what it will create and writes nothing until you approve. Setup creates no ALPA account, cloud storage or Git repository. Then register projects. From there, each request goes to the skill that owns it, within the rules you set. You can also skip setup and try a skill on a single task first.

Optional [on-demand specialists](agents.md) use these same skills for a bounded assignment. The host owns delegation and permissions; without delegation, use the skill directly. This guide describes a sequence of work, not a separately installed Workflows category.

## The basic workflow

1. **start** — Run `/as:start` to see the Arch Studio card: what is installed and connected, and prompts to try. It asks about your work and offers a personal first task: set up your local studio or build your first custom skill. You can skip setup.
2. **studio** — Run `/as:studio` to record your studio's policy, conventions and projects, or skip setup and go straight to a task. Skills work either way. Describe what you need in plain words and the skill that owns it takes it; for larger jobs, ask to see the steps and outputs before it starts.
3. **Research skills** — Site, zoning, property, product, and EPD skills fetch original sources and cite them. For example, **nyc-property-report** gathers landmarks, permits, violations, ownership, housing, and BSA records into one report.
4. **Specification skills** — **spec-writer**, **epd-to-spec**, **product-cut-sheet** and others prepare documents from the research. Anything regulatory is marked for professional review.
5. **Record skills** — **project**, **receive**, **meeting-minutes**, **tasklist** and **timetracker** keep facts, documents, decisions, tasks, and time in your project folder. They offer what to save rather than writing silently, and time is logged only in amounts you confirm.
6. **skill-maker** — When your firm repeats a procedure, run `/as:skill-maker` to turn it into a studio or project skill.

Not sure what is available? Ask `/as:start` what Arch Studio can do. `/as:studio` stays the place for studio administration. Optional [default preferences](../skills/studio/references/assistant-preference.md) make your assistant use Arch Studio by default for architecture and project work; they need a supported target, an exact diff, and your approval.

**Host syntax.** Claude Code uses `/as:<skill>`; Codex uses `$<skill>`. `as` is the plugin namespace. Use the exact name your assistant shows.

**Which specification skill?** A Project Manual section → **spec-writer**. Its EPD and GWP requirements → **epd-to-spec**. One product from a PDF or URL → **product-cut-sheet**. A bound FF&E book → **ffe-spec-book**.

## Philosophy

- **Local first.** Your studio and project records stay in your folders. The plugin does not upload them anywhere.
- **Original sources.** Skills go to the authoritative source and say where each fact came from. They do not rely on summaries bundled with the plugin.
- **The architect decides.** Skills research, prepare and check. Building-code, zoning, and specification output is marked for professional review, and findings are offered to your records rather than written silently.
- **Firms own their skills.** Your procedures live in your workspace, can stay private, and can be shared upstream if you choose.
