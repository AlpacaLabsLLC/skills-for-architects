# Construction administration records

Part of the [workspace model](../workspace-model.md), which owns the shared rules: the native mutation sequence, boundaries, owners and register layouts.

These records serve the architect's construction-phase services: evaluating changes in the Work, reviewing the contractor's applications for payment, tracking requests for information and submittals, and reporting on the contractor's schedule. They hold the contractor's contract with the owner. The firm's own fees stay in [INVOICES.csv](invoices.md) and never mix with them.

The executed owner-architect agreement, the construction contract and its general conditions govern. Section numbers of AIA B101 and A201 used in the skills are orientation for US practice; find the originals through the [source catalog](../../corpus/sources/catalog.json) and read the project's own executed documents for the actual terms, periods and rates. Nothing here certifies payment, approves a change, interprets the contract or directs the contractor: those are acts of the named professional, recorded with who, when and the source document.

**Scope.** These records and checkers are built for US practice: AIA contract documents (B101, A201), the ASI, Construction Change Directive and Change Order instruments, and AIA G702/G703 payment applications. Currency, a tax rate and other deductions are optional inputs so that no rate or currency is ever assumed; they do not extend the checkers to another country's certificate form. Statutory levies, advance-payment recovery and price indexation are not modeled. A project that needs them needs its own local procedure, and the checker's result on such an application covers only the checks it lists as run.

## Records a project already has

Most projects already keep a change log, a pay-application workbook, RFI and submittal logs and a schedule export. Work in them:

1. Apply the [shared rules for existing layouts](../workspace-model.md#layouts-a-project-already-has). Match columns by name; the accepted names are listed with each record below. Never convert, rename, reorder or move a file to fit this page.
2. A spreadsheet, PDF or portal export is read with the host's own capabilities. The checkers read delimited text and JSON, so give them a working copy of the figures outside the project records, and leave the original untouched. Every figure in the working copy cites the file, sheet and cell, or the page, it came from.
3. A column the checker needs and the register lacks is reported as **not checked**. It is never filled from another column and never counted as a pass.
4. A portable register below is started only when the project has none of that kind, on the first authorized row, with its link under Project records in PROJECT.md as one recoverable set. If an earlier register of the same kind exists in any format, stop and ask instead of starting a second one.

### Working from an existing spreadsheet

When a firm or contractor keeps a register or pay application in its own `.xlsx` or `.csv` with its own column names:

1. The live file is read-only. Never rewrite, convert, rename, reorder or save over it, and never add columns to it so that a checker can read it.
2. Build a temporary scratch CSV or JSON for the checker, outside the project records, with the header this page gives for that record: the `CHANGES.csv` construction header, the application line fields, the log headers. The checkers have one schema; the firm's own headings (`CO #`, `PCO #`, `COR #`, `Change Order #` and the like) are mapped to it here, not taught to the checker. Each scratch column takes its values from one named column of the live file; record that mapping (live column → scratch column, with sheet and cell range) and show it with the result.
3. Copy values as they are. Do not correct, round, total or reformat them. A value that contains the delimiter is quoted.
4. A field the live file does not hold, or that you could not verify against its source, stays blank or its column is left out. The checker then reports it as missing or **not checked**. Never invent an approver, an approval date, a source, an amount or a currency, and never fill one column from another.
5. Findings refer back to the live file's row and column. The scratch file is not a project record: do not link it from PROJECT.md, and do not treat it as evidence.

## Findings

The four checkers under `tools/validators/` are read-only, use only the Python standard library and exact decimal arithmetic, and run where the host has a shell: `python3 -I <plugin-root>/tools/validators/<name>.py`. Without a shell, the host performs the same checks from this page with exact decimal arithmetic and says that the script did not run.

Each report lists findings, the checks that ran, and the checks that did not run with the reason. Exit code 0 means no errors in what was checked, 1 means errors, 2 means the input could not be checked. A **hard flag** marks money or scope that has no recorded approval: report it first and do not recommend certification, payment or closure of that item. Report every "not checked" line; do not summarize a partial run as verified.

Numbers are read exactly as written. State the convention when it is not `1,234.56`: `--decimal-comma` for `1.234,56`. A number that does not fit the stated convention stops the check. Numeric dates such as `03/04/2026` need `--day-first` or `--month-first`; they are never guessed. A blank amount is unknown, not zero. No exchange rate is chosen and currencies are never added together.

Every row of a CSV must have exactly as many fields as its header. A row with more or fewer cannot be assigned to columns; the usual cause is an unquoted delimiter inside a value, such as `1,250.00` in a comma-separated file. The checker then stops with exit code 2 and names the header's column count and, for each such row, its line number and field count. It never pads a short row with blanks and never drops the extra fields of a long one. Quote the value or export the file again; wholly blank lines are ignored.

## Changes: CHANGES.csv

`change-order` owns the project change register. Two layouts exist.

Basic, the layout defined before change-order existed. It records that a change exists and cannot hold cost, time or approval evidence:

```text
id,description,status,source,document_ids,date,notes
```

Construction, the same seven columns followed by ten more. A register started by `change-order` uses it:

```text
id,description,status,source,document_ids,date,notes,kind,contractor_ref,currency,amount,time_days,approved_by,approved_date,approval_source,certified_in,paid_date
```

A basic register becomes a construction register only through a previewed change the user accepts: the ten columns are appended to the header and every existing row gains ten empty cells, with every existing byte kept. Until then, show its rows as they are and say that amounts and approvals cannot be recorded in it.

Accepted column names in an existing register: id also as `change no`, `co no`, `pco no`, `number`, `ref`; description as `title`, `subject`; status as `state`; kind as `type`, `instrument`; contractor_ref as `cor no`, `contractor reference`; amount as `value`, `cost`, `net amount`; time_days as `days`, `time impact`; approved_by as `approver`, `authorized by`; approved_date as `approval date`, `date approved`; approval_source as `approval document`, `approval evidence`; certified_in as `certificate`, `pay app`; paid_date as `date paid`. A register with any other headings is [mapped into a scratch file](#working-from-an-existing-spreadsheet) with the header above; no further names are added to the checker.

| Field | Rule |
|---|---|
| id | Unique, in the register's own style (`CO-001`, `PCO-014`). Never renumbered. |
| kind | `pco` proposed change order, `cor` contractor's change order request, `co` signed Change Order, `ccd` Construction Change Directive, `asi` Architect's Supplemental Instructions. |
| status | `proposed`, `under-review`, `approved`, `rejected`, `withdrawn`, `certified`, `paid`. |
| amount | Signed decimal in `currency`: positive for an addition, negative for a credit or deduct. Blank is unknown. |
| time_days | Change to the contract time in days. Blank is unknown. |
| approved_by, approved_date, approval_source | Who approved, when, and the signed document (a registered D-ID or a file reference). All three are required for `approved`, `certified` and `paid`. |
| certified_in | The payment certificate that first included the change. Required for `certified` and `paid`. |
| paid_date | Required for `paid`. |

Rules the checker enforces:

- A change counts toward the contract sum only when its kind is `co`, its status is `approved`, `certified` or `paid`, and all three approval fields are present. Anything else is not approved, whatever the status cell says.
- An `asi` carries no cost and no time. An ASI row with an amount or days is an error: it needs a proposal and a Change Order or a directive.
- A `ccd` with complete approval evidence is directed work whose price is not yet agreed. It is totaled separately, is not part of the contract sum, and billing it draws a warning to certify only what is not in dispute under the contract.
- An approved `pco` or `cor` is not yet a Change Order. It draws a warning and stays out of the contract sum until the signed Change Order is recorded.
- A row that is not approved and names a certificate or a payment is a hard flag.
- Totals are kept per currency: approved Change Orders, directed work not yet in a Change Order, and pending proposals.

| Semantic operation | Required facts and transformation |
|---|---|
| `change.status` | Read and check the whole register; return rows as they are and the per-currency totals. Read-only. A register with no link and no file [has not been started](../workspace-model.md#registers-that-have-not-been-started). |
| `change.review-quote` | Recompute a contractor quote from its own line items, markups and tax; compare unit rates and markup limits with the contract when supplied; compare the total with the register. Read-only. |
| `change.append` | Add one row from explicit facts: id, description, kind, status, source and date; amount, currency and days when known. The user confirms the row. Never accept an approval state without its three evidence fields. |
| `change.set-lifecycle` | Change one row's status with the evidence that state requires. Replace only that row. Keep id, description, amount history and earlier evidence; a changed amount is a new fact with its own source, noted in `notes`. |
| `change.check-billed` | Compare the changes on a contractor bill or certificate with the register. Read-only. Any billed change without complete approval is a hard flag. The amount billed to date and this period must have the sign of the approved amount and stay within it; an approved credit billed as an addition is a hard flag. |

A quote is given to the checker as JSON:

```text
ref, change_id, currency, rounding
lines[]: description, qty, unit, rate, amount, type (deduct for a credit), rate_key
markups[]: label, rate_percent, base (subtotal | running), amount, max_rate_percent
tax: rate_percent, base (subtotal | running), taxable_amount, amount
stated: subtotal, total
contract_rates[]: key, unit, rate
```

`running` means the subtotal plus the markups before it. A line with quantity and rate must multiply to its amount; a lump-sum line is reported as unverifiable; a line marked `deduct` must be negative; a positive markup on a net credit is an error.

## Contract cost ledger

`payment-certificate` owns the contract Schedule of Values and the certificate ledger. On first use in a project that has neither, they are:

```text
construction/SOV.csv
id,description,scheduled_value,currency,change_id,source,notes

construction/CERTIFICATES.csv
id,certificate_no,period_end,currency,original_sum,approved_changes,revised_sum,completed_and_stored,retainage,earned_less_retainage,previous_certificates,current_due,tax,received,status,certified_by,certified_date,certified_amount,paid_date,document_id,notes
```

SOV.csv holds the contract breakdown as signed. A line is added only for an approved Change Order, with its `change_id`; a base line's value never changes. CERTIFICATES.csv has one row per application: the figures as recomputed, then the professional's decision. Status is `received`, `under-review`, `certified`, `certified-in-part`, `withheld`, `paid` or `void`. `certified` and `certified-in-part` require certified_by, certified_date and certified_amount; `paid` requires paid_date. The skill records a certification the architect made; it does not make one. IDs are `C` plus at least four digits and are permanent.

An application is given to the checker as JSON, with its lines in the same file or in a CSV:

```text
certificate_no, period_end, currency, rounding, received, review_days
contract: original_sum, approved_changes, revised_sum
retainage: work_percent, stored_percent, released, cap_amount, cap_percent_of_contract
other_deductions[]: label, amount
tax: rate_percent, amount, gross_due
stated: total_completed_and_stored, retainage, earned_less_retainage, previous_certificates, current_payment_due, balance_to_finish
lines[]: id, description, scheduled_value, previous, this_period, stored, total, percent, balance, retainage, change_id
```

Accepted line column names include the AIA G703 headings (`Item No`, `Scheduled Value`, `From Previous Application`, `This Period`, `Materials Presently Stored`, `Total Completed and Stored to Date`, `%`, `Balance to Finish`) and other common headings (`contract value`, `previously certified`, `cumulative`, `retention`). Retainage is whatever the contract says: a rate on work, a rate on stored material, an amount released, and a cap as an amount or a percentage of the contract sum. With no rate supplied, retainage is not checked. `tax` is one optional rate on the current payment due and `other_deductions` are labeled amounts subtracted as given; neither is computed from any rule.

Spreadsheet precision. A pay application kept in a spreadsheet shows amounts to the cent and percentages to two decimals while its cells hold unrounded values, so figures read from the cells and figures read from the printed sheet differ by fractions of a cent. The checker allows for that only in the application's own arithmetic, and lists everything it accepts:

- **Amounts in the application's own arithmetic** (line totals and balances, the sum of the lines, retainage, earned less retainage, payment due, balance to finish, tax). Up to half a rounding unit apart (`rounding`, `0.01` by default) two amounts are equal at the currency unit. Beyond that and below one whole unit the difference is accepted as display rounding. A unit or more is an error: 1,666.67 + 1,666.67 printed next to a total of 3,333.33 fails. `--tolerance 0.01` (or the amount the reviewer accepts) also accepts a difference up to and including that amount.
- **Percentages.** A stated percent is compared at the precision it is written with, never finer than two decimals, and may differ from the recomputed percent by `--percent-tolerance` (0.01 percentage points by default) or one step of the written precision, whichever is larger.
- **Overbilling and authoritative sources are strict.** No display rounding and no tolerance applies to a line's total against its scheduled value, or to a comparison with the contract sum, the contract Schedule of Values, the approved changes or the prior certificate. There, two amounts more than half a rounding unit apart always differ, so a line billed at 100.0068 against a scheduled value of 100.00 is overbilled whatever the tolerance.
- **Nothing is accepted silently.** Each accepted amount or percent difference is an `info` finding named `rounding-difference-accepted` that gives the comparison, both figures, the difference and the allowance. Nonzero differences of at most half a unit are counted in one closing `info` finding, `sub-unit-differences`, with the largest and where it is. An info finding is not an error or a warning and is not a verification: report each one, and state the tolerance used.

Report figures are shown to the rounding unit.

`certificate.verify` checks, each against its source:

| Check | Rule |
|---|---|
| Contract sum | original contract + approved changes = revised contract; the approved changes equal the approved Change Orders in the change register, in the same currency |
| Schedule of Values | the scheduled values add up to the revised contract; every base line matches the contract SOV; no contract line is missing; a line that is in neither the SOV nor the approved changes is a hard flag |
| Changes in the claim | a line that names a change must name a Change Order with complete approval, at its approved amount; otherwise it is a hard flag |
| Line arithmetic | previous + this period + stored = total; percent = total ÷ scheduled value; balance = scheduled value − total |
| Overbilling | no line's total goes beyond its scheduled value: above it on an addition, below it on a credit or deduct |
| Billing direction | additions are billed as positive amounts and credits or deducts as negative amounts. A credit billed as an addition is a hard flag; a credit applied earlier and taken back this period is a warning |
| Currency | the SOV, the approved changes, the prior certificate and every application line are in the application's currency. A source in another currency is an error and is not compared or added; a change approved in another currency does not cover a line; a source that states no currency is listed as not checked |
| Prior certificate | each line's previous amount equals the prior certificate's total for that line; no prior line disappears; previous certificates equal the prior certificate's total earned less retainage |
| Totals | sum of line totals; retainage from the stated rates, release and cap, where a rate outside 0 to 100, a negative release or cap, a negative retainage, or a release above the retainage held is an error and no amount due is computed; total earned less retainage; current payment due after other deductions; tax and gross; balance to finish including retainage |
| Forecast | revised contract + pending and directed changes from the change register |
| Review period | date received + the contract's review period. AIA A201 §9.4.1 gives seven days to certify or to notify the contractor and owner of the reasons for withholding; use the project's own period. A passed date is a warning, not a reason to certify |

Reasons for withholding come from the contract (in AIA A201, §9.5.1). Record the reason the architect gives, with the line it applies to and the amount; do not invent one from a finding.

| Semantic operation | Required facts and transformation |
|---|---|
| `certificate.verify` | Run the checks above on one application. Read-only. Report every figure with its source and every check that did not run. |
| `ledger.status` | Return the SOV, the certificate rows and per-currency totals of certified and paid amounts. Read-only. |
| `ledger.init-sov` | Record the signed contract breakdown once, from the contract document. Later, append one line per approved Change Order. |
| `certificate.record` | Append one row for an application with the recomputed figures and status `received` or `under-review`. |
| `certificate.set-lifecycle` | Record the architect's certification, a withholding with its reason in `notes`, or payment, with its evidence. Replace only that row. |

## RFI and submittal logs

`rfi-submittal` owns both logs. On first use in a project that has none:

```text
construction/RFI-LOG.csv
id,subject,spec_section,drawing_ref,from,received,due,responded,status,ball_in_court,cost_impact,time_impact,change_ref,document_ids,notes

construction/SUBMITTAL-LOG.csv
id,revision,title,spec_section,type,from,received,due,returned,action,status,ball_in_court,deviation,change_ref,document_ids,notes
```

RFI status is `open`, `answered`, `closed` or `void`. Submittal status is `open`, `returned`, `closed` or `void`; each resubmission is a new row with the same id and the next revision. The review action keeps the words of the firm's own stamp; the checker recognizes the common ones (`no exception taken`, `exceptions noted`, `approved as noted`, `revise and resubmit`, `rejected`, `for record`) and reports any other as unknown.

The due date is the one the log records. When a row has none, it is the date received plus the review period given to the checker, in calendar days or in working days. Take the periods from the contract or the agreed submittal schedule; the checker's defaults (10 days for an RFI, 14 for a submittal) are placeholders, not contract terms.

`log.check` reports:

- **Overdue turnaround**: no response or return recorded and the due date has passed, with the days overdue and who holds the item. Late answers are warnings.
- **Missing cross-references**: an RFI with no specification section and no drawing, or a submittal with no specification section.
- **Status drift**: a status that disagrees with the recorded dates or review action, such as closed with no response date, a response date on an open item, or a returned submittal with no action.
- **Resubmittal outstanding**: the latest revision was returned for resubmission or rejected and no later revision is logged. The latest revision is found from the revision label (a number, or a single letter), never from the order of the rows. When labels repeat, mix numbers and letters or cannot be read, the date received decides; rows that share the latest date received are ordered by the date returned, and only those rows, so an older cycle returned late is never the latest. When no row has a date received, the date returned decides. When those tie, or only some rows have a date received, the checker reports that the order is ambiguous and does not guess. When the revision label decided and disagrees with the dates received, that is a warning.
- **Possible change**: an RFI or submittal that records a cost or time impact, a declared deviation, a substitution, or wording such as "additional cost" or "not in contract", with no change reference. This is a hard flag. An answer or a review does not change the contract; hand it to `change-order`.

| Semantic operation | Required facts and transformation |
|---|---|
| `log.check` | Check one or both logs against a stated review date. Read-only. |
| `log.append` | Add one RFI or one submittal revision from the received item. Requires id, date received and what it refers to. |
| `log.set-lifecycle` | Record a response or a return with its date and action. Replace only that row. Never close an item without its response evidence. |
| `rfi.draft-response` | Draft a written interpretation or a submittal review comment from the cited Contract Documents for the named reviewer. An inline draft; it is not issued and changes no log status. |

## Schedule audit

`schedule-audit` owns no register. It reads the contractor's baseline and update as exported (CSV, XLSX, Microsoft Project XML or Primavera XER) and produces a report document. It does not recalculate the schedule: float, criticality and dates are the contractor's own figures. A native `.mpp` file is not read; ask for an XML, XLSX or CSV export.

Accepted column names: `Activity ID`/`Task ID`/`Unique ID`, `Activity Name`/`Task Name`, `Start`, `Finish`, `Baseline Start`, `Baseline Finish`, `Actual Start`, `Actual Finish`, `Original Duration`, `Total Float`/`Total Slack`, `% Complete`, `Constraint Type`/`Primary Constraint`, `Constraint Date`, `Predecessors`, `Successors`, `Activity Type`, `Milestone`, `Critical`.

| Check | Finding |
|---|---|
| Milestone slip | finish of each milestone and of the project, in calendar days later than the baseline; removed milestones |
| Critical path | activities that became critical or stopped being critical since the baseline |
| Open ends | unfinished activities with no predecessor or no successor, apart from the first and the last |
| Date constraints | a date pinned by a must, mandatory, on or no-later-than constraint, which can hide float |
| Negative float | unfinished activities behind a required date, with the worst value |
| Calendar and dates | work on a weekend or holiday; finish before start; actual dates after the data date; unfinished work dated in the past |
| Out-of-sequence progress | work started before the work it depends on was finished. When both activities record actual dates, those dates are compared by relationship type (finish-to-start, start-to-start, finish-to-finish, start-to-finish) and lag or lead in working days, so a violation is found after the earlier work has finished too; without actual dates the current progress decides |

Milestone slip, negative float, out-of-sequence progress and impossible dates are errors. The rest are warnings. Each finding carries a question for the owner-architect-contractor meeting in plain words. The audit reports what the schedule shows; it does not direct the contractor's sequence, means or methods, and it does not decide a time extension.
