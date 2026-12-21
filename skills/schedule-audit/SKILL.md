---
name: schedule-audit
description: "Audit a contractor schedule update against its baseline: slip, critical path, open ends, constraints, negative float; plain questions for OAC."
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Bash
  - AskUserQuestion
---

# /as:schedule-audit

Before acting, read the [host contract](../../docs/host-harness-contract.md), this component's [declaration](host-contract.json) (`skill:schedule-audit`), and applicable [workspace semantics](../../docs/workspace-model.md). Load only the required modes from the [shared catalog](../../corpus/host-contracts.json).

<!-- architecture-studio:harness-compatibility -->
Use the [host adapter](../../docs/host-adapters.md) and [native context procedure](../project/references/context-resolution.md). The operations below are defined in the [construction administration records](../../docs/records/construction.md); the harness performs them with its available native tools, and ordinary task-specific scripts are allowed. No Arch Studio runtime, installer or bridge is required. Direct skill invocation is valid. Existing exact authorization persists; ask only for material missing facts or unavailable access.

One outcome: the owner and architect know what changed between the contractor's baseline schedule and the current update, whether the update can be trusted, and what to ask at the next owner-architect-contractor meeting. This supports keeping the owner informed about the progress of the Work (AIA B101 §3.6.2; find the original through the [source catalog](../../corpus/sources/catalog.json)).

The schedule is the contractor's. The audit reports what the files show. It does not recalculate the schedule, direct sequence, means or methods, accept a schedule, or decide a time extension, and its findings are questions, not instructions to the contractor.

Own no register. Read the baseline and the update as the contractor exported them: CSV, XLSX, Microsoft Project XML, Primavera XER, or a schedule table the host can read into one of those. A native `.mpp` file or a PDF bar chart is not read by the script: ask for an XML, XLSX or CSV export, or transcribe the table into a working CSV outside the project records and cite the page of each row. Never edit the contractor's file.

## Audit

1. Confirm which file is the accepted baseline and which is the update, and the data date of the update. If the baseline was re-baselined, say which one is used and why.
2. Run the checker. Give the day or month order when dates are written like 03/04/2026, the working week, and holidays when they matter:

   ```bash
   python3 -I <plugin-root>/tools/validators/schedule_audit.py --update <update> --baseline <baseline> --data-date <YYYY-MM-DD>
   ```

3. Read the result against the [audit checks](../../docs/records/construction.md#schedule-audit):

   - **Milestone slip**: each milestone and project completion, in calendar days against the baseline; removed milestones. Name contract milestones with `--milestone` when the export does not mark them.
   - **Critical path**: work that became critical or stopped being critical.
   - **Open ends**: unfinished work with nothing before it or nothing after it, so a delay there would not show.
   - **Date constraints**: dates pinned by hand that can hide float.
   - **Negative float**: work already behind a required date.
   - **Calendar and dates**: weekend or holiday work, impossible dates, actual dates after the data date, unfinished work dated in the past.
   - **Out-of-sequence progress**: work started before the work it depends on was finished, judged from the recorded actual dates and the planned gap between the two when the export has them, including after the earlier work has finished.

4. Every check the export could not support is listed as **not checked** with its reason, such as no predecessor column or no total float. Report those lines. A schedule with half its checks unrun has not passed.

Figures come from the script. Do not compute slip or float in prose. If no shell is available, apply the same checks by reading the tables, show the dates used, and say the script did not run.

## Report

Write for an owner and an architect, not a scheduler. Lead with the completion date now against the baseline and the size of the slip. Then give the questions for the OAC meeting, each with the activities and dates behind it. Use the question the script supplies or one as plain: say "the date is fixed by hand instead of following the work before it", not "hard constraint"; say "nothing depends on this work in the schedule", not "open-ended successor". Keep activity IDs so the contractor can find them.

Separate three things: what the schedule shows (cited to activity and date), what it may mean (labeled as interpretation), and what was not checked. Do not state a cause of delay, assign responsibility, or say whether time is owed; those need the contract and evidence the schedule does not hold. A slip that needs a time extension or a recovery proposal goes to [change-order](../change-order/SKILL.md). The questions can be carried into [meeting-minutes](../meeting-minutes/SKILL.md) in its OAC mode.

A saved report is an authored document: apply the receive-owned [document rules](../../docs/records/documents.md) at the destination the user names, and read it back. The audit itself writes nothing and changes no project record.
