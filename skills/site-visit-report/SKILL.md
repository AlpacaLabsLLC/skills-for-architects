---
name: site-visit-report
description: "Prepare a sourced site-visit record separating direct observations, participant reports, interpretations, limitations and proposed follow-ups."
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Bash
  - AskUserQuestion
---

# /as:site-visit-report

Before acting, read the [host contract](../../docs/host-harness-contract.md), this component's [declaration](host-contract.json) (`skill:site-visit-report`), and applicable [workspace semantics](../../docs/workspace-model.md). Load only the required modes from the [shared catalog](../../corpus/host-contracts.json).

<!-- architecture-studio:harness-compatibility -->
Use the [host adapter](../../docs/host-adapters.md) and available native tools or ordinary task-specific scripts. Apply the receive-owned [document rules](../../docs/records/documents.md) directly; no installed library, nested skill invocation, runner or executable reconstruction is required. Resolve context before durable work. Existing exact authorization persists; ask only for material missing information or missing permission.

Own authored event documents of kind `site-visit`. Use the [site template](templates/site-visit-report.md). Keep direct observations, participant-reported information, interpretations, issues and proposed actions separate; give stable item labels. Record participants, date, visit scope and access/visibility/weather/testing/equipment/document limits. Inaccessible or concealed work is Not observed, never no issue observed. Do not fabricate photo identity, location, dates or certainty about concealed conditions.

Resolve the project and authorized notes/photos. Distinguish visit, source and created dates. Inspect available photos before describing their content; a filename or caption alone is not visual evidence. Link registered attachments by ID and actual resolved path. This record does not certify code, life-safety, structural, MEP, accessibility, environmental or contractual compliance; route substantive conclusions to the relevant specialist/professional workflow.

## Construction-phase visits

A visit made during construction is the architect's periodic observation of the Work (AIA B101 §3.6.2; find the original through the [source catalog](../../corpus/sources/catalog.json), and read the project's executed agreement for the actual terms). Hold this boundary in every such report:

- **What the visit is for.** To become generally familiar with the progress and quality of the portion of the Work completed, and to determine in general whether the Work observed is being performed in a way that indicates it will conform to the Contract Documents when fully completed. It is not an exhaustive or continuous inspection. Say what was observed, where and when; never state or imply that unobserved Work conforms.
- **What the report records.** Progress, and observed deviations from the Contract Documents, the contractor's most recent schedule, and defects and deficiencies, each cited to the drawing, specification section or schedule activity it is measured against.
- **What the report never does.** It never directs or advises on the contractor's construction means, methods, techniques, sequences or procedures, and never on jobsite safety precautions and programs. Those are the contractor's alone. Write the observed condition and the requirement it departs from, not how to fix it: "anchor spacing at grid C observed at about 900 mm; detail 5/A-501 shows 600 mm", not "add anchors" or "re-shore before pouring". Do not write stop-work or corrective instructions. An apparent safety hazard is reported at once to the contractor's superintendent and the owner as an observation, and recorded as reported.
- **What the report does not decide.** Rejecting Work, requiring testing, certifying payment and changing the contract are the architect's separate decisions. The report offers them as follow-ups and hands a cost or time consequence to [change-order](../change-order/SKILL.md).

## Running field-deviation and punch list (optional)

Use this mode when the user asks to track deviations or punch-list items across visits. It adds the template's **Open Items** table; a visit without it is unchanged.

- **Stable item ID.** Each item gets a permanent ID in the project's own style, or `FD-001` for a field deviation and `PL-001` for a punch-list item. An ID is never reused or renumbered, including after the item is resolved.
- **Each item has** location (level, room or grid), trade, the observed condition with the Contract Document it departs from, the date first recorded, status `open` or `resolved`, and a link to its photograph by registered ID and resolved path.
- **Carry forward.** Start from the latest registered site-visit report for the project. Copy every open item with its ID, first-recorded date and earlier photographs unchanged. Add what was observed today. An item not looked at today stays `open` and says "Not observed this visit"; it is never dropped and never resolved by silence.
- **Resolve only on observation.** Mark an item `resolved` only when its correction was directly observed on this visit, with the date and a new photograph. A participant's statement that it was fixed is reported information: the item stays `open`.
- The list records observed non-conformance. It is not an instruction to the contractor on how to correct the Work, and it is not a list of all defects: Work not listed is not thereby accepted.

## Before changing records

Before persistent changes, follow the [native mutation sequence](../../docs/workspace-model.md#native-mutation-sequence): **Inspect → Prepare → Verify preparation → Apply → Verify result → Complete**. Inspect pending work first. Finish and verify preparation before the first canonical write: separately reread every saved original and prepared file, check its complete actual bytes, establish durable saving, and inspect actual permissions, ownership and ACLs. Merely writing recovery files does not finish verification. Apply only that verified group of files. Mark complete only after fresh readback validates the entire affected result and its relationships. Read-only requests and inline drafts need no publication sequence.

Saving a report affects the complete site-visit document plus DOCUMENTS.csv and any explicitly authorized attachment registrations. Prepare and verify that full set before writing the first member. Notes/photos remain source read guards; no project-fact, task or decision promotion belongs to this publication set.

Prepare the report, then resolve confirmed coordinates and register through `documents.register`, kind `site-visit`. An explicit revision is a new document with `supersedes`; preserve old bytes. For client/authority-facing or regulated-conclusion reports, apply the existing [disclaimer procedure](../../rules/professional-disclaimer.md) when applicable, including the required terminal `<!-- architecture-studio:requires-disclaimer -->` marker; do not invent a universal disclaimer for an internal administrative draft.

Reopen the actual report and inspect requested presentation. Only after saving, offer selected project-fact/decision/task promotions with exact item IDs. Report approval alone is not promotion approval. Keep observations, reports and interpretations in their original epistemic category. No silent mutation of PROJECT.md, TASKS.csv or decision records.

`site_visit.prepare` means the authored preparation procedure above; it may produce an inline draft without a workspace write. Persistence uses the shared native document contract, restricted here to kind `site-visit` and authorized attachments. A saved record does not authorize its proposed actions or promote facts/decisions automatically.
