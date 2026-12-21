---
name: payment-certificate
description: "Verify contractor payment applications against the Schedule of Values, approved changes and prior certificates; keep the contract cost ledger."
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Bash
  - AskUserQuestion
---

# /as:payment-certificate

Before acting, read the [host contract](../../docs/host-harness-contract.md), this component's [declaration](host-contract.json) (`skill:payment-certificate`), and applicable [workspace semantics](../../docs/workspace-model.md). Load only the required modes from the [shared catalog](../../corpus/host-contracts.json).

<!-- architecture-studio:harness-compatibility -->
Use the [host adapter](../../docs/host-adapters.md) and [native context procedure](../project/references/context-resolution.md). The operations below are defined in the [construction administration records](../../docs/records/construction.md); the harness performs them with its available native tools, and ordinary task-specific scripts are allowed. No Arch Studio runtime, installer or bridge is required. Direct skill invocation is valid. Existing exact authorization persists; ask only for material missing facts or unavailable access.

One outcome: the contractor's application for payment has been recomputed line by line against the contract, the approved changes and the prior certificate, every discrepancy is listed, and the architect can decide what to certify. This supports the architect's review of applications and certificates for payment (AIA B101 §3.6.3; the application itself is governed by the general conditions, in AIA A201 Article 9; find the originals through the [source catalog](../../corpus/sources/catalog.json)). It is built for US practice: AIA G702/G703 applications under an AIA A201 contract. Retainage rates, caps and releases, the review period, the currency, and any tax rate or other deduction are inputs taken from the project's own contract, never assumed. Those inputs do not extend the skill to another country's certificate form: statutory levies, advance-payment recovery and price indexation are not modeled; when an application depends on them, say that those parts were not checked.

This skill does not certify. A certificate is the architect's professional representation to the owner, based on site observations and the data in the application. Report what the figures show and what was not checked; the named architect decides, and the skill records that decision.

Own the contract Schedule of Values and the certificate ledger: the workbook or files the project already keeps, in their own layout, or `construction/SOV.csv` and `construction/CERTIFICATES.csv` when the project has none. These are the contractor's contract with the owner. The firm's own fee billing is [invoice](../invoice/SKILL.md) and `INVOICES.csv`; never record a contractor certificate there, never total the two together, and never read one as evidence for the other. Changes belong to [change-order](../change-order/SKILL.md).

## Verify an application

1. Gather the four sources and say which are missing: the contract Schedule of Values, the change register, the prior certificate as certified, and the current application with its continuation sheet. A missing source means its checks are **not checked**, never passed.
2. Transcribe the application's stated figures and lines into the working files described in the records page, outside the project records, citing the page or cell of each. Transcribe what the contractor wrote, including what looks wrong. When the contractor or the firm keeps the application in its own `.xlsx` or `.csv` with its own column names, follow [working from an existing spreadsheet](../../docs/records/construction.md#working-from-an-existing-spreadsheet): never rewrite, convert or save over the live file; map its columns into a temporary scratch CSV or JSON in the layout the records page gives for the checker; and leave a figure the file does not hold, or that you could not verify, blank so it is reported as not checked. Never invent one.
3. State the number and date conventions of the document, the retainage rule and the review period from the contract. Do not assume 10 percent, seven days or a tax rate.
4. Run the checker:

   ```bash
   python3 -I <plugin-root>/tools/validators/payment_certificate.py --application <application.json> --lines <lines.csv> \
     --sov <sov.csv> --prior <prior.json> --changes <register.csv> --today <YYYY-MM-DD>
   ```

A spreadsheet shows cents and two-decimal percentages over unrounded cells. In the application's own arithmetic the checker accepts a difference smaller than one cent, and a percent within 0.01 of a point, as display rounding, and lists each accepted difference as an `info` finding; report those, they are not verified figures. A difference of a cent or more is an error unless you pass `--tolerance <amount>`; say which tolerance you used and why. Overbilling and every comparison with the contract sum, the contract Schedule of Values, the approved changes and the prior certificate are strict: no rounding allowance and no tolerance applies. A CSV row with more or fewer fields than its header stops the check with the line number: fix the scratch file, never the figures.

It checks: original contract + approved changes = revised contract, and the approved changes against the register; scheduled values against the contract; previous + this period + stored = total on every line; percent and balance; any line beyond its scheduled value, in either direction; additions billed as positive and credits as negative; one currency across the application, the SOV, the changes and the prior certificate; previous amounts against the prior certificate; retainage from the stated rates, releases and caps, with no release above the retainage held; total earned less retainage; current payment due; tax; balance to finish; and the forecast of the final contract sum from pending and directed changes.

A change that is in the claim without a recorded approval is a **hard flag**: a line that names a proposal, a directive or an unknown change, a line that is in neither the contract nor the approved changes, a credit billed as an addition, a change approved in another currency, or a retainage release above the amount held. Put hard flags first and state that the amount must not be certified. Do not resolve one by adding the change to the register.

All arithmetic is the script's. Do not compute or round in prose. If no shell is available, perform the same checks with exact decimal arithmetic, show the working, and say the script did not run.

## Report

Give the architect: the recomputed figures next to the stated ones with each difference; hard flags; errors; warnings; checks not run and why; and the date by which the contract requires a response. Percent complete in the application is the contractor's claim. Compare it with the latest [site-visit-report](../site-visit-report/SKILL.md) and say where the two disagree or where no observation exists; do not confirm progress from the application alone.

**Review period.** AIA A201 §9.4.1 gives the architect seven days from receipt either to issue a certificate for the amount the architect determines is due, or to notify the contractor and owner in writing of the reasons for withholding certification in whole or in part. Use the period in the project's own contract. Withholding is for the reasons the contract lists (in A201, §9.5.1); record the reason the architect gives, the line and the amount. A passed deadline is reported, and is never a reason to certify unchecked figures.

Any message to the contractor or owner follows the [correspondence rule](../../rules/correspondence.md): the user sees the exact text and it is sent only on a yes to that message.

## Before changing records

Before persistent changes, follow the [native mutation sequence](../../docs/workspace-model.md#native-mutation-sequence): **Inspect → Prepare → Verify preparation → Apply → Verify result → Complete**. Inspect pending work first. Finish and verify preparation before the first canonical write: separately reread every saved original and prepared file, check its complete actual bytes, establish durable saving, and inspect actual permissions, ownership and ACLs. Merely writing recovery files does not finish verification. Apply only that verified group of files. Mark complete only after fresh readback validates the entire affected result and its relationships. Read-only requests and inline drafts need no publication sequence.

A ledger change affects only the file being changed, except that the first row in a project with no ledger creates the file and adds its link to PROJECT.md in the same set. Record the Schedule of Values once from the signed contract; later add a line only for an approved Change Order with its change ID, and never change a base line's value. Record an application as one certificate row with the recomputed figures. Record certification, withholding or payment only from the architect's or owner's explicit evidence: who, date, amount, document. Replace only that row and keep earlier dates.

Re-read the ledger and report its path, the row, the figures, the status and its evidence, and any unmet external action. Recording a certificate does not issue it, sign it, send it or pay it.
