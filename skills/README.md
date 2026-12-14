# Tooling catalog

Arch Studio skills install together in one flat catalog. The links below use `/as:<skill>` as a naming convention; use the exact entry point discovered by the current host, including any plugin namespace it requires. These groups describe what the skills do; they are not separate plugins or installation packages.

The [generated capability catalog](../docs/capabilities.md) provides task-first discovery for the R2 critical paths from the shared component registry. This full catalog retains every skill.

## Firm operations

| Skill | Description |
|-------|-------------|
| [`/as:start`](./start) | Show the Arch Studio card: release, setup checklist, practice areas and prompts to try |
| [`/as:support`](./support) | Arch Studio onboarding, access and memory guidance, and evidence-bound troubleshooting |
| [`/as:studio`](./studio) | Set up and inspect the studio and register projects |
| [`/as:tool-catalog`](./tool-catalog) | Show the available skills |
| [`/as:learn`](./learn) | Guided, resumable introduction to Codex and Claude Code for architects (use `$learn` on Codex) |
| [`/as:skill-maker`](./skill-maker) | Create or update governed studio, project or catalog skills using native host authoring |
| [`/as:studio-feedback`](./studio-feedback) | Prepare a reviewed bug report or feature request without automatic submission |

## Project management

### Project Records

Project records form a linked graph of plain files. `/as:project` is the setup and memory interface: `PROJECT.md` owns sourced facts and registered decision documents own durable reasoning. Meetings and site reports preserve source context, the canonically resolved project or studio `TASKS.csv` owns action history, work plans read those records, and `TIME.csv` records only user-confirmed durations.

| Skill | Description |
|-------|-------------|
| [`/as:project`](./project) | Initialize a project, maintain sourced facts, and manage durable decisions |
| [`/as:receive`](./receive) | Register supplied and authored documents in DOCUMENTS.csv with verified identity, coordinates and history |
| [`/as:workplan`](./workplan) | Plan repository, operational, or AEC delivery work before acting |
| [`/as:meeting-minutes`](./meeting-minutes) | Create source-linked meeting records with explicit promotion handoffs |
| [`/as:site-visit-report`](./site-visit-report) | Record field observations, reported information, limitations, and follow-up candidates |
| [`/as:tasklist`](./tasklist) | Maintain project tasks or an opted-in studio portfolio register |
| [`/as:timetracker`](./timetracker) | Reconstruct activity and append only user-confirmed time |
| [`/as:proposal`](./proposal) | Maintain project-local proposals with protected issued terms and flexible lifecycle records |
| [`/as:agreement`](./agreement) | Maintain sourced agreement context and check work against its scope |
| [`/as:invoice`](./invoice) | Record user-directed invoices with cap warnings and gap detection |

### Professional practice knowledge

| Skill | Description |
|-------|-------------|
| [`/as:architecture-knowledge`](./architecture-knowledge) | Source-backed US practice terminology: “What is a CD set?”, AIA relationships, and CSI/NCS context |

## Practice and design

### Due diligence

| Skill | Description |
|-------|-------------|
| [`/as:nyc-landmarks`](./nyc-landmarks) | LPC landmark and historic district check |
| [`/as:nyc-dob-permits`](./nyc-dob-permits) | DOB permit and filing history |
| [`/as:nyc-dob-violations`](./nyc-dob-violations) | DOB and ECB violations |
| [`/as:nyc-acris`](./nyc-acris) | ACRIS property transaction records |
| [`/as:nyc-hpd`](./nyc-hpd) | HPD violations, complaints, and registration |
| [`/as:nyc-bsa`](./nyc-bsa) | BSA variances and special permits |
| [`/as:nyc-property-report`](./nyc-property-report) | Combined NYC property report |

### Site and zoning

| Skill | Description |
|-------|-------------|
| [`/as:environmental-analysis`](./environmental-analysis) | Climate, wind, sun, flood, seismic, and soil research |
| [`/as:mobility-analysis`](./mobility-analysis) | Transit, walkability, cycling, and pedestrian infrastructure |
| [`/as:demographics-analysis`](./demographics-analysis) | Population, income, age, housing, and employment |
| [`/as:site-history`](./site-history) | Neighborhood context, landmarks, activity, and planned development |
| [`/as:zoning-analysis-nyc`](./zoning-analysis-nyc) | NYC FAR, height, setback, and use analysis |
| [`/as:zoning-envelope`](./zoning-envelope) | Self-contained interactive 3D zoning envelope |

### Research

| Skill | Description |
|-------|-------------|
| [`/as:discovery-research`](./discovery-research) | Provenance-tracked discovery folder from a scope: papers, open-source projects, apps and articles, with a cited source ledger |

### Programming and specifications

| Skill | Description |
|-------|-------------|
| [`/as:workplace-programmer`](./workplace-programmer) | Workplace programs from headcount and work style |
| [`/as:occupancy-calculator`](./occupancy-calculator) | IBC occupancy loads, egress, exits, and plumbing fixtures |
| [`/as:spec-writer`](./spec-writer) | Project Manual specification sections with review markers |

### Sustainability

| Skill | Description |
|-------|-------------|
| [`/as:epd-parser`](./epd-parser) | Extract environmental data from EPD PDFs |
| [`/as:epd-research`](./epd-research) | Research EPD registries by material or category |
| [`/as:epd-compare`](./epd-compare) | Compare environmental impacts and LEED eligibility |
| [`/as:epd-to-spec`](./epd-to-spec) | Project Manual EPD submittal requirements and sourced GWP limits |

### FF&E and materials

Explicitly adopted FF&E schedules use immutable item/schedule records; workbooks are pinned views. The optional reusable library remains `product-library.csv`; optional EPD persistence uses `epd-library.csv`. See [record ownership](../studio/ffe/README.md) and [`schema/`](../schema).

| Skill | Description |
|-------|-------------|
| [`/as:master-schedule`](./master-schedule) | Adopt/revise/reconcile schedules; keep library maintenance with product-library |
| [`/as:product-library`](./product-library) | Own reusable CSV products with previews, guarded saves and retry recovery |
| [`/as:product-url-clip`](./product-url-clip) | Retain supplied URL evidence and inspect durable capture history without adopting products |
| [`/as:product-research`](./product-research) | Find products from a design brief |
| [`/as:product-spec-bulk-fetch`](./product-spec-bulk-fetch) | Extract specifications from product URLs at scale |
| [`/as:product-spec-pdf-parser`](./product-spec-pdf-parser) | Extract specifications from catalogs, price books, and sheets |
| [`/as:drawing-quantity-extract`](./drawing-quantity-extract) | Count drawing instances with position-level evidence and coverage gaps |
| [`/as:schedule-quantity-reconcile`](./schedule-quantity-reconcile) | Compare sourced quantities within matching scopes without changing records |
| [`/as:lighting-report-extract`](./lighting-report-extract) | Extract reported lighting results with exact surface and page identities |
| [`/as:product-data-cleanup`](./product-data-cleanup) | Normalize product categories, dimensions, materials, and language |
| [`/as:product-data-import`](./product-data-import) | Turn product lists into formatted FF&E schedules |
| [`/as:product-enrich`](./product-enrich) | Tag products with categories, colors, materials, and styles |
| [`/as:product-match`](./product-match) | Find similar products from an image, name, or description |
| [`/as:product-pair`](./product-pair) | Suggest complementary products |
| [`/as:product-image-processor`](./product-image-processor) | Download, resize, and remove product-image backgrounds |
| [`/as:product-audit`](./product-audit) | Review fresh or saved product evidence, discrepancies and unknowns |
| [`/as:product-cut-sheet`](./product-cut-sheet) | Source-faithful single-product PDF/URL cut sheet or FF&E entry |
| [`/as:ffe-spec-book`](./ffe-spec-book) | Assemble an ordered FF&E specification book with itemized receipts |
| [`/as:csv-to-sif`](./csv-to-sif) | Convert canonical product CSV to SIF |
| [`/as:sif-to-csv`](./sif-to-csv) | Convert SIF into the canonical product CSV schema |

### Presentations

| Skill | Description |
|-------|-------------|
| [`/as:slide-deck-generator`](./slide-deck-generator) | Create self-contained HTML slide decks |
| [`/as:color-palette-generator`](./color-palette-generator) | Create palettes with WCAG contrast checks |
| [`/as:resize-images`](./resize-images) | Resize images for web, social, slides, and print |

### 3D / BIM modeling

| Skill | Description |
|-------|-------------|
| [`/as:rhino-setup`](./rhino-setup) | Connect and verify Rhino 9, from its AI panel or a connected agent |
| [`/as:rhino-model`](./rhino-model) | Plan, build and check massing, framing and parametric Grasshopper models in a live Rhino 9, from its AI panel or a connected agent |
| [`/as:rhino-batch-image-export`](./rhino-batch-image-export) | Batch-export view images (options, views, layer sets) in one display mode, each file checked against the mode |
| [`/as:rhino-thinline`](./rhino-thinline) | Drawing conventions for black and white vector sheets from a Rhino model, with a checked PDF |
| [`/as:rhino-axon`](./rhino-axon) | The view for an axonometric sheet from a Rhino model: camera, cut-away, occlusion, details |
| [`/as:rhino-bom`](./rhino-bom) | Quantities from a Rhino model, reconciled to the object count |
| [`/as:rhino-agent-team`](./rhino-agent-team) | Several agents on one Rhino model: a set-out written first, one file per owner, notes in the model and a check across the files |

## Individual skill documentation

Each directory contains an authoritative `SKILL.md`, any needed human-facing guide, and its owned procedures, scripts, schemas or templates; external knowledge is routed through the source catalog. Create or update studio or project capabilities with `/as:skill-maker`; to contribute a built-in skill, read [CONTRIBUTING.md](../CONTRIBUTING.md).

Practice discovery is generated from the [ten maintained cluster manifests](../docs/practice-clusters.md).
See the [category authoring contract](../docs/category-authoring.md) for shared ownership;
public skill names and invocation syntax remain unchanged.
