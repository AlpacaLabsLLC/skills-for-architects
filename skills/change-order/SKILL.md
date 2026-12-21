---
name: change-order
description: "Review contractor change quotes and keep the change register: checked arithmetic, approval evidence, and a hard flag on unapproved billing."
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Bash
  - AskUserQuestion
---

# /as:change-order

Before acting, read the [host contract](../../docs/host-harness-contract.md), this component's [declaration](host-contract.json) (`skill:change-order`), and applicable [workspace semantics](../../docs/workspace-model.md). Load only the required modes from the [shared catalog](../../corpus/host-contracts.json).

<!-- architecture-studio:harness-compatibility -->
Use the [host adapter](../../docs/host-adapters.md) and [native context procedure](../project/references/context-resolution.md). The operations below are defined in the [construction administration records](../../docs/records/construction.md); the harness performs them with its available native tools, and ordinary task-specific scripts are allowed. No Arch Studio runtime, installer or bridge is required. Direct skill invocation is valid. Existing exact authorization persists; ask only for material missing facts or unavailable access.

One outcome: every proposed, directed and approved change to the construction contract is in one register, each quote has been recomputed, and nothing is treated as approved without who approved it, when, and the signed source. This supports the architect's part in changes in the Work (AIA B101 §3.6.5; find the original through the [source catalog](../../corpus/sources/catalog.json)). The project's executed agreement and general conditions govern, not this page.

Own the project change register. It is the register the project already keeps, in its own layout and location, or `CHANGES.csv` when the project has none. Never convert an existing register; a basic seven-column `CHANGES.csv` gains the cost and approval columns only through a previewed change the user accepts. The instruments and terms here are those of US practice under AIA contract documents; currency is a plain column, not coverage of another country's change procedure.

When the firm keeps its change log in its own `.xlsx` or `.csv` with its own column names, follow [working from an existing spreadsheet](../../docs/records/construction.md#working-from-an-existing-spreadsheet). Never rewrite, convert or save over the live file. Map its columns (a `CO #`, `PCO #` or `COR #` column, for example) into a temporary scratch CSV with the `CHANGES.csv` construction header, and run the checker on that. Leave an approval or cost field the file does not hold, or that you could not verify against a signed source, blank: the checker reports it as missing or not checked. Never fill an approver, a date, a source or an amount to make a row pass. The contractor's bills belong to [payment-certificate](../payment-certificate/SKILL.md); the firm's own fees belong to [invoice](../invoice/SKILL.md).

## What each instrument is

Keep the three instruments apart, because they change different things:

- **ASI** (`asi`): a minor change consistent with the Contract Documents, with no change in cost or time. If the contractor answers an ASI with a price or a request for days, it is no longer an ASI: open a proposal row and say so.
- **Construction Change Directive** (`ccd`): work directed before price or time is agreed, signed by the owner and the architect. It is not yet part of the contract sum. Track its amount separately until a Change Order replaces it.
- **Change Order** (`co`): the signed agreement on the change, its amount and its time. Only this adjusts the contract sum and time. A contractor's request (`cor`) or a proposal (`pco`) is a quote, however final it looks.

Lifecycle: `proposed` → `under-review` → `approved` (approver, date, signed source) or `rejected`/`withdrawn` → `certified` (named certificate) → `paid` (date). The architect prepares Change Orders and directives for the owner's approval and may order minor changes; the architect does not approve a change in cost or time for the owner. Record the decision that was made. Never infer one from a meeting remark, an email tone, work seen on site, or the fact that the contractor billed it.

## Review a quote

1. Read the contractor's quote and its backup in full. Transcribe line items, markups, tax and stated totals into the quote working file described in the records page, outside the project records. Cite the page or cell of every figure. Do not correct anything while transcribing.
2. Run the checker. It recomputes quantity × rate, the subtotal, each markup on its stated base, tax and the total; checks that credits are negative; compares unit rates and markup percentages with the contract values you supply; and compares the result with the register row.

   ```bash
   python3 -I <plugin-root>/tools/validators/change_orders.py --register <register.csv> --quote <quote.json>
   ```

3. Report each finding with the contractor's figure, the recomputed figure and the difference. Lump sums with no breakdown, markup on a net credit, and rates with no contract rate to compare are questions for the contractor, not errors you resolve.
4. Judgment the script cannot make stays with the architect and is stated as such: whether the work is already in the Contract Documents, whether quantities and hours are reasonable, whether the time requested follows from the change. Cite the drawing, specification section, RFI or ASI that the change comes from.

Arithmetic is the script's. Do not add, multiply or round figures in prose. If no shell is available, perform the same checks with exact decimal arithmetic, show the working, and say the script did not run.

## Changes on a contractor bill

When a payment application or certificate lists changes, list them (change, amount this period, amount to date) and run:

```bash
python3 -I <plugin-root>/tools/validators/change_orders.py --register <register.csv> --billed <billed.csv>
```

A billed change with no register row, with a status short of approved, with incomplete approval evidence, or recorded as a proposal or ASI is a **hard flag**, and so is an approved credit billed as an addition. A billed amount must have the sign of the approved amount and stay within it. Put it at the top of the reply, name the change and the amount, and state that it must not be certified. Do not soften it, net it against a credit, or resolve it by editing the register to match the bill.

## Before changing records

Before persistent changes, follow the [native mutation sequence](../../docs/workspace-model.md#native-mutation-sequence): **Inspect → Prepare → Verify preparation → Apply → Verify result → Complete**. Inspect pending work first. Finish and verify preparation before the first canonical write: separately reread every saved original and prepared file, check its complete actual bytes, establish durable saving, and inspect actual permissions, ownership and ACLs. Merely writing recovery files does not finish verification. Apply only that verified group of files. Mark complete only after fresh readback validates the entire affected result and its relationships. Read-only requests and inline drafts need no publication sequence.

A register change affects the complete register only, except that the first row in a project with no change register creates `CHANGES.csv` and adds its link to PROJECT.md in the same set. Preview the exact row: id, kind, status, amount with currency and sign, days, and for an approval the approver, date and source document. Replace only the row being changed. Keep the file's layout, line endings and ID style. A changed amount is a new sourced fact noted on the row, never a silent overwrite. Guard cited quotes and signed documents without editing them.

Re-read the register after the change and run the checker on it. Report the register path, the row, the per-currency totals of approved Change Orders, directed work and pending proposals, every finding, and every check that did not run. A recorded approval does not send a Change Order, obtain a signature or notify the contractor.
