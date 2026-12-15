# Terminology

This rule governs style and first-use, not factual definitions. For neutral professional-practice terms, AIA document-family orientation, document purpose, and source boundaries, use [architecture-knowledge](../skills/architecture-knowledge/SKILL.md) and its applicable original-source routes. No local definitions are a reference authority.

## Product name

The product is **Arch Studio** in every sentence, on every channel. Do not use "Architecture Studio" or "AS" as the product name in prose. Identifiers keep their technical form: the plugin `as@skills-for-architects`, commands `/as:<skill>` and `$<skill>`, tools `as_<name>`, the `.as-folder.json` record, the `as` monogram, repository and folder names. Release labels read "Arch Studio 1.5". The word "Studio" alone means the user's workspace, never the product.

**Why:** three names for one product read as three products. Lint rejects the two retired forms outside identifiers and the license text.

## Pillar names

Use **Governance, Tooling, Knowledge and Memory** for the four pillars. Governance is the product control plane and has four responsibility areas: **Account and access**, **Configuration**, **Standards**, and **Assurance**. Their definitions and folder mapping live in [product architecture](../docs/architecture.md). Tooling includes skills, agents, tools and integrations; execution describes the host activity, not a pillar. Keep technical field names such as `execution` unchanged. `corpus/` is a directory containing both source navigation and capability discovery, not a synonym for Knowledge.

## Skill, workflow and tool

- A **skill** is one bounded capability with an outcome, domain constraints, interfaces, evidence and verification criteria. It may contain an ordered procedure when the order itself is required. Hosts expose native skill invocation; MCP delivers the skill through an `as_<name>` entry point. The canonical catalog currently contains 69 skills. Skill catalogs and release notes count these capabilities, not their internal steps.
- A product **tool** means a server-side deterministic operation, planned for 1.6 or later; 1.5.4 does not add these operations. Current MCP skill entry points such as `as_<skill>` deliver instructions; existing status, resource and validation utilities retain their separate contracts. Native host tools, `allowed-tools`, helper paths under `tools/` and persisted `tools-only` identifiers retain their technical meanings and names.
- A **workflow** describes a composition of skills with explicit handoffs, not a separate installed OSS category. Keep its procedures in the owning skills. Do not advertise an independent workflow count or use "workflow" as a plain synonym for "skill". The getting-started workflow is an example sequence, not another package artifact.
- An **agent definition** is a Markdown role that points a host to skills, prerequisites and references for a bounded on-demand assignment. It is not a running agent or a permission grant. The 1.5.5 candidate includes seven; shipped 1.5.4 includes none. See [agent definitions](../docs/agents.md).
- **"Workflow instructions"** is the MCP delivery mechanism for any skill (see [host-harness contract](../docs/host-harness-contract.md)); it does not imply composition. Release-ledger and catalog fields named `workflows` (for example `counts.workflows`) count entries at this delivery layer, which today happens to equal the skill count. Do not present that field as the composed-Workflows feature count, or the reverse.

**Why:** the release ledger, PATTERNS.md's own prose, and the site's Workflows feature page each use "workflow" for a different thing, with no cross-reference between them. A release-notes author or a reader cannot tell which is meant without checking three separate places, and every ambiguous use so far has produced a wrong published number.

## Specification deliverable names

These are Arch Studio routing terms, not definitions of professional standards:

- **Project Manual section:** design/performance, submittal and execution requirements; `spec-writer` owns the section and `epd-to-spec` owns its EPD/GWP requirements.
- **Product cut sheet / FF&E spec book entry:** source-faithful facts for one selected product from a supplied PDF or URL; `product-cut-sheet` owns the entry.
- **FF&E specification book:** the agreed ordered set of product entries; `ffe-spec-book` owns assembly and package receipts.

When “specification” or “spec book” is ambiguous, resolve the requested deliverable from its inputs and purpose before choosing a skill. Persisted document kind `spec-book` and its template/receipt identities remain unchanged.

## Architecture vocabulary

Arch Studio's readers are architects. When a word has a drawing, document or practice meaning, use it in that sense; for a software or writing sense, choose another word.

| Term | Reserved meaning | For the other sense, write |
|---|---|---|
| draft, drafting | Drawing; also a draft of a text ("a draft proposal", "draft minutes") | prepare or write when describing what a skill does. Never use "draft" to label a category of skills or where it could read as drawing. Persisted status `draft` stays an identifier. |
| plan | Floor, site or roof plan (drawing) | work plan (document kind `plan`); subscription plan |
| code | Building, fire, energy or zoning code | building code on first use; scripts or software code; client code |
| model | 3D/BIM or physical model | AI model; record format (the `Document model` setting) |
| section | Drawing section, or a Project Manual (CSI) section | heading or part of a file; PROJECT.md heading |
| set | Drawing or document set issued together (CD set) | group of files |
| schedule | FF&E, room, door or finish schedule; project time schedule when named as such | name the kind: FF&E schedule, project schedule, .sif file |
| program, programming | Architectural or space program | space programming in catalogs and manifests; software, script, effort |
| phase, stage | Professional-service phase: predesign, SD, DD, CD, procurement, construction, closeout | step, for procedures |
| spec, specification | Project Manual specification | product data; cut sheet; FF&E spec book |
| elevation | Elevation drawing | ground elevation (height above datum) |
| architecture | The built discipline | product or system architecture |

**Phase and stage.** US practice says phase and UK practice says stage; both are correct. In user-facing prose prefer "phase" and, where it helps, note that UK practice says "stage". Stored fields, identifiers, schema keys and folder paths keep their names: the document coordinates `phase` and `stage`, the stage vocabulary values (`1-sd`, `2-dd`, `3-cd` and so on) and the `{phase}/{stage}/{scope}` path template are unchanged. When prose refers to a stored coordinate, name it as a field (`stage`) so it is not read as the professional term.

**Draft.** Keep "draft" where it means a draft of a text. In skill descriptions, prefer "prepare".

Identifiers (skill names, document kinds, column names, folder names, status values) keep their technical form; describe them in prose with a word that does not collide with the reserved meaning. Correct professional usage is never rewritten: "Project Manual section", "FF&E schedule", "CD set", "area takeoff" and "submittal" are correct.

## Word choice

Use precise language appropriate to the reader and preserve the user’s project vocabulary. Retrieve original definitions when a professional term’s meaning affects the requested conclusion. Style preferences do not establish technical equivalence or a regulatory definition.

## First use

- Define an abbreviation on first use, then use it consistently.
- Do not assume the reader knows an abbreviation.
- Domain-specific abbreviations such as FAR, FOS, FOT, NSF, USF, and RSF must always be defined on first use.
- Preserve a user-supplied term when it is the name of a project record, product, or organization.

## Style

- Prefer clear generic names over informal shorthand unless the user requests the shorthand.
- Identify proprietary names as supplied; do not silently treat a brand name as a generic requirement.
- Capitalize proprietary names and lowercase their generic equivalents.
- Do not turn generic terminology into a project fact, a contract interpretation, a regulatory conclusion, or a permission to act.

## Numeric Style

- Spell out one through nine in prose; use numerals for 10 and above
- Always use numerals in tables, dimensions, and technical data
- Use numerals with units: "4 SF", "6 LF", "3 stories"
