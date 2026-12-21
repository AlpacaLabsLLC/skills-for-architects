---
name: agreement
description: "Maintain sourced agreement scope and amendments in PROJECT.md from registered contracts; not proposal drafting or automatic commercial approval."
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Bash
  - AskUserQuestion
---

# /as:agreement

Before acting, read the [host contract](../../docs/host-harness-contract.md), this component's [declaration](host-contract.json) (`skill:agreement`), and applicable [workspace semantics](../../docs/workspace-model.md). Load only the required modes from the [shared catalog](../../corpus/host-contracts.json).

<!-- architecture-studio:harness-compatibility -->
Use the [host adapter](../../docs/host-adapters.md) and available native tools or ordinary task-specific scripts. Operation names identify the semantic work in the [commercial](../../docs/records/commercial.md) and [document](../../docs/records/documents.md) rules, not installed functions or a script API. Resolve canonical context before durable work. No Arch Studio runner, package installation or executable reconstruction is required. Existing exact authorization persists; ask only for material missing information or missing permission.

Own only the bounded Agreement section in PROJECT.md plus authored agreement/contract documents. Project owns other facts; studio owns registration/status. Register supplied signed agreements, SOWs and amendments through receive; never overwrite a prior agreement document.

## Before changing records

Before persistent changes, follow the [native mutation sequence](../../docs/workspace-model.md#native-mutation-sequence): **Inspect → Prepare → Verify preparation → Apply → Verify result → Complete**. Inspect pending work first. Finish and verify preparation before the first canonical write: separately reread every saved original and prepared file, check its complete actual bytes, establish durable saving, and inspect actual permissions, ownership and ACLs. Merely writing recovery files does not finish verification. Apply only that verified group of files. Mark complete only after fresh readback validates the entire affected result and its relationships. Read-only requests and inline drafts need no publication sequence.

Agreement context edits affect only the bounded PROJECT.md section; retain the complete original/prepared PROJECT.md and guard the cited registered document bytes, raw hash and applicable terms seal. Registering an authored agreement or amendment affects that document plus DOCUMENTS.csv before any optional, separately authorized context update. A cited source is not permission to edit it.

`agreement.init` creates the bounded context from a registered agreement/contract ID. `agreement.promote` is optional for an accepted sealed proposal and cites its ID, content hash and issued-terms hash without duplicating the proposal. Direct engagements do not require a proposal. Facts have field/value/source/date; preserve unknowns, and interpret clauses through the harness and applicable originals rather than deterministic scope classification.

The section contains parties/term/fees/caps and exactly the scope headings In scope, Not in scope and Requires SOW when supplied. `check` reads those source-linked bullets and presents advisory in-scope/needs-SOW/out-of-scope findings; the user decides. No status or automatic invoice gate is introduced.

## Basic and Additional Services check

Run this check whenever a request, a client email, a meeting action or a proposed task asks the firm to do work, before it becomes a task. It follows the structure of AIA B101, where Article 3 lists Basic Services and Article 4 lists Supplemental and Additional Services that are compensated separately (find the original through the [source catalog](../../corpus/sources/catalog.json)). The project's own executed agreement decides; a project under another form uses that form's scope and change clauses.

1. Read the recorded `In scope`, `Not in scope` and `Requires SOW` bullets in PROJECT.md's Agreement section, with their sources. If the section is missing or has no `In scope` block, say the scope was **not checked**. Do not assume the work is covered.
2. Compare the requested work with those bullets and the cited agreement text. Report one of: **in scope**, citing the bullet; **potential Additional Service**, when nothing in `In scope` covers it, or it appears under `Not in scope` or `Requires SOW`; or **unclear**, with the clause that needs reading.
3. A potential Additional Service is flagged to the user before any work is planned. It is never silently turned into a task, a time entry or an invoice line. State what was asked, by whom and when, which bullet it falls outside, and that B101 Article 4 expects the architect to notify the owner promptly and, for most Additional Services, to obtain the owner's written authorization before proceeding. Common construction-phase examples are services made necessary by a change in the owner's instructions or approvals, more site visits or submittal reviews than the agreement provides, evaluating an extensive number of claims or substitutions, and preparing documents for Change Orders that require changes to the Instruments of Service.
4. Offer the next step in one action: draft an amendment from the [amendment template](templates/amendment.md) with the requested service, its source, the affected scope bullet, and blanks for fee, schedule effect and the owner's authorization. The draft is inline until the user asks to save it; saving follows `agreement.record-amendment` below. Sending it follows the [correspondence rule](../../rules/correspondence.md).

The finding is advisory and the user decides. If the user says the work is in scope, or chooses to do it without an amendment, record nothing against the agreement and proceed; do not ask again for the same request. The check never blocks urgent work, and never states that the firm is or is not entitled to a fee: that is a contract question for the architect.

`agreement.record-amendment` cites a registered agreement/contract ID, explicit date and summary. Preview any associated fact/scope changes separately when not already authorized; retain prior evidence. `agreement.verify` checks cited documents. A malformed section, missing document or checksum conflict blocks dependent mutation and remains preserved. Reopen PROJECT.md and cited originals after the action. Legal interpretation or execution status is not established by a successful registration.
