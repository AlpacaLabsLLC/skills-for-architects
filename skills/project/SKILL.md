---
name: project
description: "Initialize or inspect a project, maintain sourced current facts and record durable decisions. Use for project context or remember-this requests; other record types retain their owners."
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Bash
  - AskUserQuestion
---

# /as:project

Before acting, read the [host contract](../../docs/host-harness-contract.md), this component's [declaration](host-contract.json) (`skill:project`), and applicable [workspace semantics](../../docs/workspace-model.md). Load only the required modes from the [shared catalog](../../corpus/host-contracts.json).

<!-- architecture-studio:harness-compatibility -->
Use the [host adapter](../../docs/host-adapters.md) for native invocation. Apply the [setup rules](../../docs/records/setup.md) and the [rules for vocabulary, facts and decisions](../../docs/records/facts-and-decisions.md) with the host’s own tools and ordinary task-specific scripts. Operation names identify semantic scope, not function calls or a dispatcher. No Arch Studio runner, executable download or reconstructed helper is required. Resolve canonical context before existing-workspace edits; fresh setup validates its explicit target and ancestor boundary instead. Existing exact authorization persists; ask only for material missing information or missing permission.

Own `PROJECT.md` current facts, replaced facts in `FACTS-HISTORY.md`, and documents of kind `decision`. The agreement skill owns only its bounded Agreement section in `PROJECT.md`; studio owns synchronized registered status. Decision reasoning is not duplicated into the fact manifest.

## Before changing records

Before persistent changes, follow the [native mutation sequence](../../docs/workspace-model.md#native-mutation-sequence): **Inspect → Prepare → Verify preparation → Apply → Verify result → Complete**. Inspect pending work first. Finish and verify preparation before the first canonical write: separately reread every saved original and prepared file, check its complete actual bytes, establish durable saving, and inspect actual permissions, ownership and ACLs. Merely writing recovery files does not finish verification. Apply only that verified group of files. Mark complete only after fresh readback validates the entire affected result and its relationships. Read-only requests and inline drafts need no publication sequence.

Fresh setup prepares the entire declared project tree with retained identities. A new fact affects PROJECT.md only. Replacing a fact affects PROJECT.md and either FACTS-HISTORY.md or the decision that replaced it. A decision registration affects the complete decision document plus DOCUMENTS.csv. Used-vocabulary renames include the manifest, every relocated document/referring file and its register changes; determine the complete set before applying any part. Studio-owned synchronized status includes both manifests.

## Fresh setup

Use `project.init` after confirming the exact target, immutable Project ID, display name, Type, advisory Kind/Status, client and client code, Created date and where the official copy lives. Also ask for the correspondence language and our role; either may be left out until known. Display name and Folder ID are distinct from Project ID. Ask for the firm's phases, scopes, originators and applicable stage vocabulary (the stored `stage` coordinate holds design and delivery phases such as SD, DD or CD); defaults are proposals, not external normative codes. Standalone projects carry their template/stages in PROJECT.md; registered projects use STUDIO.md's template/stages. A valid standalone project remains valid and does not require studio creation.

**The first setup reply is the preview.** Propose one concrete value for every required input: Project ID, client code, phases, scopes, originators, stages, official record and the files to be created. Do not give examples such as "e.g." or a format question in place of a value, and do not promise a later preview. Ask only for what cannot be proposed, such as correspondence language and our role, which may be left out. A go-ahead approves the values shown, together with any answers or changes the user gives in it, written as given; do not ask again. Never write a value the user has neither seen nor given.

The new shape is Format version 3, Document model 1. Preview the exact generated files; setup creates PROJECT.md, empty DOCUMENTS.csv and TASKS.csv, host instructions/skill roots and immutable folder identity, with no prose scaffold folders. TIME.csv, INVOICES.csv and CHANGES.csv appear on first use. Arch Studio 1.5.4, and hosted while it delivers 1.5.3, cannot log time or invoices in a new project until 1.5.5 or later has created those files. Setup does not initialize Git, accounts or storage. Warn before setting up a project that is, or will be, a git repository in a synced folder ([how to tell](../../docs/records/setup.md#projectinit)).

A project that already exists keeps its layout. Read and extend it under the [layout rules](../../docs/workspace-model.md#layouts-a-project-already-has); do not add missing identity, registers or columns on the way past. The only conversion is the [task upgrade](../../docs/records/upgrade.md), which the task skill owns and the user must accept. Inside a studio, studio orchestrates initialization and registration without recursive routing.

`project.status` reports identity and document verification; statuses and project Kind are advisory, not permission gates. Follow the receive-owned native document verification specification for the document findings; a missing capability is reported separately from observed identity. `project.check` is the short version: the project, its latest decisions, open tasks and unregistered files. Run it when the user asks where the project stands or whether everything is filed, and offer it at the end of work that produced files or decisions. Follow the [project check](references/project-check.md). It only reads; filing what it finds needs a yes to the named files. Use `documents.query` for decisions and dated records, `tasks.list` for actions and `invoice.status` for ledger facts. Do not infer complete state from missing/unreadable evidence.

## One official copy

PROJECT.md's `Official record` row says where the project's official copy is. Before changing records, check that you are in it. A project without the row keeps working: task, time and fact changes do not mention or propose it. Offer it only when the user asks where the project lives or two copies turn up, add it only when the user says which copy is official, never on a yes to another change, and show a real path and source, never a placeholder ([how](../../docs/workspace-model.md#one-official-copy)). In another copy, name the official one and ask which to change. Files that are not downloaded are not missing: say so and ask the user to download them. Follow the [rules for copies](../../docs/workspace-model.md#one-official-copy).

Keep project facts out of the assistant's own memory. It may hold the user's preferences and a pointer to the project folder. "Remember this" about a project means saving it in the project.

## Correspondence

PROJECT.md's `Correspondence language` and `Our role` rows guide every message written for the project. Draft in that language without being asked. Read the whole thread, show the exact draft with its recipients, and send only after a yes to sending that message. Then log what was sent. Follow the [correspondence rule](../../rules/correspondence.md).

## Facts and decisions

**Before replacing a fact, stop for a yes.** If PROJECT.md states different values for it, show them, ask which is right and end the reply there; the preview comes after the answer. Then show the old and new values with their sources and dates, every place PROJECT.md states the fact with the exact change in each, where the old value will be kept, and every other line that will be written, headings and links included. Write nothing until the user says yes to that preview, even when the request already gave the new value and source. One yes covers everything shown. Never change or remove text that was not shown. Old wording the user wants to keep is labeled as historical in that preview. If they decline the label and two current values would remain, change nothing, including the history file and the decision, and say the fact is unresolved.

**A fact PROJECT.md does not state anywhere is new.** When the user asks to record it and gives the value, that request is the yes: save it, then show exactly what was saved and where. When you found or inferred it, show it with its source and wait for a yes ([how](../../docs/records/facts-and-decisions.md#add-a-new-fact)).

**After a yes, save exactly what was shown.** The fact, source line and location are written character for character as previewed. Do not add a path, reword a date or change capitals when saving; anything not shown goes in a new preview first, or is left out.

For `project.facts` (`remember`/`update`), distinguish sourced facts, choices and unresolved information. Except for a new fact the user asked to record, preview each destination. Preserve provenance/date. Record only confirmed changes. PROJECT.md holds one current value for each fact. When replacing one, after the yes, save the old value first, in the decision that replaced it or in a dated FACTS-HISTORY.md entry, and then replace it. When FACTS-HISTORY.md is new, its link under Project records is in the same preview and is added with the yes ([how](../../docs/records/facts-and-decisions.md#replace-a-fact)). Approval to save a source does not approve promoting all its statements.

For `project.decision` (`record-decision`), capture one choice, context, actual options, deciders, proposed/decided status, rationale, consequences and exact sources. Allocate the next permanent decision number from registered decision records, without renumbering or reusing historical IDs. Prepare the authored Markdown with the bundled decision template; resolve its confirmed coordinates and register via `documents.register`, kind `decision`. Preserve unknowns and proposal status.

For supersession, receive a new decision document with `supersedes` referencing the original ID; preserve original bytes/history. Do not infer supersession from a later date alone. Query kind `decision` for listing; there is no separate path-based decision index. An earlier project that keeps numbered decision files in a folder continues that folder.

## Vocabularies

`project.vocab` lists/adds/renames project phase, scope or originator values. Confirm unknown values; never invent them. A used value requires coordinated placement/link updates rather than an in-place manifest rename. Stage vocabulary (the design and delivery phases) belongs to studio (or the standalone manifest). An explicit request may create an empty phase folder; ordinary vocabulary edits do not precreate content directories.

Tasks, time, invoices, minutes, site reports and work plans retain their corresponding owners. Use stable registered document IDs plus item anchors for provenance. Every durable mutation is read back; raw conversation is not archived merely because a fact/decision is saved.
