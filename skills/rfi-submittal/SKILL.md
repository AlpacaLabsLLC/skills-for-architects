---
name: rfi-submittal
description: "Track contractor RFIs and submittals: turnaround deadlines, cross-references, status drift, and scope or cost changes hidden in a question."
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Bash
  - AskUserQuestion
---

# /as:rfi-submittal

Before acting, read the [host contract](../../docs/host-harness-contract.md), this component's [declaration](host-contract.json) (`skill:rfi-submittal`), and applicable [workspace semantics](../../docs/workspace-model.md). Load only the required modes from the [shared catalog](../../corpus/host-contracts.json).

<!-- architecture-studio:harness-compatibility -->
Use the [host adapter](../../docs/host-adapters.md) and [native context procedure](../project/references/context-resolution.md). The operations below are defined in the [construction administration records](../../docs/records/construction.md); the harness performs them with its available native tools, and ordinary task-specific scripts are allowed. No Arch Studio runtime, installer or bridge is required. Direct skill invocation is valid. Existing exact authorization persists; ask only for material missing facts or unavailable access.

One outcome: every contractor request for information and every submittal is logged with what it refers to and when a response is due, nothing is overdue unseen, and a question that is really a change is caught before it is answered. This supports the architect's review of requests for information and interpretation of the Contract Documents (AIA B101 §3.6.2.3, §3.6.2.4 and §3.6.4.4) and review of submittals (§3.6.4); find the originals through the [source catalog](../../corpus/sources/catalog.json). The project's executed agreement governs.

Own the RFI log and the submittal log: the logs the project already keeps, in their own layout and location, or `construction/RFI-LOG.csv` and `construction/SUBMITTAL-LOG.csv` when the project has none. Never convert an existing log. Changes belong to [change-order](../change-order/SKILL.md).

## Boundaries of the architect's review

State these in any draft and never write past them:

- **Design intent only.** Submittal review checks conformance with the information given and the design concept expressed in the Contract Documents. It does not check or take responsibility for the contractor's field dimensions, quantities, fabrication or installation details, means, methods, techniques, sequences or procedures, or for safety precautions. Do not confirm a dimension the contractor must verify in the field; say it is the contractor's to verify.
- **A review is not a change.** Reviewing a submittal does not approve a deviation or a substitution, and answering an RFI does not change the contract sum or time. Either needs a Change Order, a directive or a minor-change instruction.
- **Interpretations are impartial and in writing.** An interpretation is consistent with, and reasonably inferable from, the Contract Documents, and favors neither owner nor contractor. Cite the drawing and specification section it rests on. If the documents do not answer the question, say so; that is a design decision for the architect, not an inference for the draft.
- **Other disciplines.** Route a question about a consultant's work to that consultant and record who holds it. Do not answer it.

## Check the logs

Take the review periods from the contract or the agreed submittal schedule, and the review date, then run:

```bash
python3 -I <plugin-root>/tools/validators/rfi_submittal_log.py --rfi <rfi-log.csv> --submittals <submittal-log.csv> \
  --today <YYYY-MM-DD> --rfi-days <N> --submittal-days <N>
```

Add `--working-days` and `--holiday` when the contract counts working days. The script's default periods are placeholders, not contract terms. It reports overdue turnarounds with the days overdue and who holds the item; RFIs with no drawing or specification reference and submittals with no specification section; status that disagrees with the recorded dates or review action; resubmittals still outstanding, taking the latest revision from the revision label and dates and never from the row order, and reporting when that order is ambiguous; and entries that may hide a change.

A **possible change** is a hard flag: a recorded cost or time impact, a declared deviation, a substitution, or wording such as "additional cost", "not in contract" or "time extension", with no change reference. Before any response is drafted, tell the user, and hand the item to change-order with the RFI or submittal number as its source. The response then answers the technical question only and says that any change in cost or time is handled separately.

Dates and day counts come from the script. Do not count days in prose. If no shell is available, apply the same checks by reading the log, show the dates used, and say the script did not run.

## Draft a response

Read the question, the cited drawings and specification sections, and any earlier RFI on the same point before drafting. Draft from the Contract Documents and cite them. Keep fact, interpretation and open question apart. Use the firm's own review-action words for a submittal; do not invent a stamp. A draft is for the named reviewer: it is not issued, and its status in the log stays open until the reviewer's response and its date are recorded. Any message to the contractor follows the [correspondence rule](../../rules/correspondence.md).

## Before changing records

Before persistent changes, follow the [native mutation sequence](../../docs/workspace-model.md#native-mutation-sequence): **Inspect → Prepare → Verify preparation → Apply → Verify result → Complete**. Inspect pending work first. Finish and verify preparation before the first canonical write: separately reread every saved original and prepared file, check its complete actual bytes, establish durable saving, and inspect actual permissions, ownership and ACLs. Merely writing recovery files does not finish verification. Apply only that verified group of files. Mark complete only after fresh readback validates the entire affected result and its relationships. Read-only requests and inline drafts need no publication sequence.

A log change affects only that log, except that the first row in a project with no log creates the file and adds its link to PROJECT.md in the same set. Add one row per RFI and one row per submittal revision, from the received item: number, date received, what it refers to, who sent it. A resubmission is a new row with the same number and the next revision; never overwrite the earlier cycle. Record a response or return only with its date and, for a submittal, the review action. Replace only that row and keep the file's layout, line endings and numbering.

Re-read the log, run the checker, and report the log path, the row, the counts of open and overdue items, every finding and every check that did not run. Recording a response does not send it.
