# On-demand agent definitions

**Upcoming OSS 1.5.5:** seven Markdown role definitions, not seven running agents. Shipped 1.5.4 removed the former pack; this is a new bounded set, not a restoration of its coordinator or retired roles. The definitions point a harness to the right skills, procedures, tools and references for one assignment. They do not install a runtime, provide credentials or enforce permissions.

## Catalog

| Definition | Scope |
|---|---|
| [site-researcher](../agents/site-researcher.md) | Research a specified site and return a source-backed due-diligence brief. Use on demand for site context or NYC property records, not legal clearance. |
| [zoning-analyst](../agents/zoning-analyst.md) | Prepare a bounded NYC zoning analysis from applicable original sources. Use on demand for zoning questions, never permitting approval. |
| [space-programmer](../agents/space-programmer.md) | Translate a brief into a checked space program. Use on demand for workplace areas and occupancy assumptions, not unrequested design decisions. |
| [materials-researcher](../agents/materials-researcher.md) | Research products and environmental declarations for a specified selection. Use on demand for evidence and comparisons, not purchasing. |
| [document-specialist](../agents/document-specialist.md) | Prepare and check a requested architecture document or FF&E package. Use on demand with supplied evidence and an explicit output destination. |
| [rhino-modeler](../agents/rhino-modeler.md) | Build or check one authorized Rhino modeling deliverable. Use on demand for Rhino 9 geometry and sheets, not autonomous team management. |
| [project-records-specialist](../agents/project-records-specialist.md) | Maintain explicitly requested project records in their existing layout. Use on demand for tasks, documents and confirmed time, not always-on administration. |

The canonical inventory is [corpus/components.json](../corpus/components.json): category `agents`, IDs `agent:<name>`, paths `agents/<name>.md`, execution `instructions`, and dependency IDs pointing to the owning skills. Skills total 69; the new definitions are counted separately. There is no standalone workflows category or installable workflows directory. Skill compositions and their typed handoffs remain in their owning skills; CI workflows are unrelated.

## Installation and discovery

The definitions travel with the full 1.5.5 plugin package under `agents/`; no separate agent pack, daemon, host settings change or MCP connection is needed. Public install commands in the [README](../README.md#install) install the published release, not this unreleased candidate. Maintainers review the exact candidate package before release.

- **Claude Code:** `agents/*.md` is its plugin-agent layout. After installing/reloading a release containing these files, inspect the host’s agent listing and use the exact registered name it shows (which may be namespaced). Ask for the relevant specialist for one bounded job; verify the host’s creation receipt before saying it ran. File presence and static validation do not prove native registration or execution.
- **Codex:** the plugin manifest registers skills, not these Markdown files as native agents. No Codex agent registration is claimed. Ask the assistant to read the selected installed `agents/<name>.md` and use its linked skills directly. A host adapter may supply that same file as instructions to a permitted native worker only after verifying actual delegation support. Do not invent a spawn command or copy Claude settings into Codex.
- **Other surfaces, including Claude Desktop:** native agent discovery and delegation are unverified and may be unavailable. Use the readable definition and skills directly if file access exists. If the package cannot be read, report that limitation rather than claiming the role is installed.
- **Gemini CLI 0.73.0:** extension installation lists the seven `agents/*.md` files for consent. This is not verified native registration or execution; the extension compatibility claim covers skill discovery only. Read a selected role as instructions and use its linked skills directly. No model turn or delegation acceptance test was run.
- **Google Antigravity CLI 1.5.31:** `agy plugin install` imports the repository through `gemini-extension.json` (`Source: gemini-cli`) and reports the seven `agents/*.md` definitions as imported. This is not verified native execution or delegation; read a selected role as instructions and use its linked skills directly. No model turn or delegation acceptance test was run.
- **Hosted MCP:** this OSS addition does not promise hosted delivery or parity. New resource root `agents/` must be reviewed by the hosted maintainer before packaging; discover only resources the service actually exposes.

Do not copy the files into user configuration automatically. Resolve links relative to the installed definition, retain its package revision for the assignment, and keep output in the approved user workspace, never the plugin cache.

## Assignment and return contract

The main host keeps the conversation and approval boundary. No standing manager, autonomous queue, recursive delegation or cross-worker loop is installed. Each worker receives:

1. One outcome and stop condition, with exact input sources and unresolved facts.
2. Selected role and skill paths at the same package revision.
3. Authorized target/output paths and exclusive write ownership, or an explicit read-only scope.
4. Available host tools and permissions, including forbidden actions and remaining approval gates.
5. Required checks, professional-review needs and the return route to the requester.

The worker reads the chosen skill, its adjacent host contract and applicable references. The host must expose and authorize each required capability in the worker itself; access in the parent is not proof of access in a child. Omitted tool/model frontmatter is intentional: definitions do not hardcode host-specific tool identifiers, select a paid model or widen permissions. The host must apply its own least-privilege controls; prose alone is not a sandbox.

On completion or a blocker, return the requested artifact or proposed change, exact paths and sources, checks actually performed, passed/failed/not-checked status, uncertainties and next step. Do not claim a write, send, spawn or check from instructions alone. Ask unresolved human questions through the requester, not independent external messaging. Record writes and external actions still require the owning skill’s guarantees and applicable authorization. Without delegation, perform permitted work directly and describe it as direct work; missing required tools stop only the affected operation, not honest partial reporting.

## Definition schema and authoring

Each file has YAML frontmatter with exactly two nonempty string fields: `name` (lowercase hyphenated basename) and `description` (scope and when to select it). Markdown headings are `Assignment`, `Skills and procedures`, `Tool prerequisites and unsupported hosts`, and `Deliverable and stop condition`. Links are package-relative; domain instructions stay in the linked skills. The registry owns dependencies, not a second role JSON catalog. Each adjacent `<name>.host-contract.json` is indexed in `corpus/host-contracts.json`: it owns only the answer/selection mode, owns no canonical records, and preserves inherited scope. Domain execution still selects the owning skill’s modes; these declarations do not grant tools or delegate recursively.

Run `bash tests/test-agent-definitions.sh` and the repository lint/contracts. Tests validate inventory, frontmatter, links, safety contract coverage and an exported package outside Git. They are not live host/delegation acceptance. Test actual discovery, one bounded assignment and missing-tool behavior on each supported host before claiming that route verified.
