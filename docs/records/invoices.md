# Invoices

Part of the [workspace model](../workspace-model.md), which owns the shared rules: the native mutation sequence, boundaries, owners and register layouts.

```text
id,invoice_number,period_start,period_end,currency,base,expenses,total,sent,paid,status,correction,document_id,history
```

## Native invoice operations

INVOICES.csv always belongs to the selected project. Read and validate the whole canonical
register before any operation. Require the exact fourteen-column header and fourteen cells per
row; permanent unique IDs matching `I` plus at least four decimal digits; nonempty unique invoice
numbers; nonempty currency; finite decimal base, expenses and total with exact `base + expenses
= total`; valid supplied period dates and optional sent/paid dates; a declared status; and a JSON
array in history. Do not silently rewrite malformed data, repair a missing register or renumber
invoices. A register with no link and no file [has not been started](../workspace-model.md#registers-that-have-not-been-started).
An invoice register in any other layout is read-only: show its rows as they are, and do not add, total
or change them, because matching the wrong amount column would misstate money. An invoice number is its exact supplied text, independent of the permanent I-ID.

Period start/end are required calendar dates at supplied `YYYY-MM-DD` or `YYYY-MM` precision;
retain that precision and reject a reversed period. If mixed precision leaves the requested
billing interval materially ambiguous, resolve it rather than inventing days. Sent and paid
are explicit calendar dates when populated. A row with status sent requires sent; a row with
status paid requires paid. Paid does not require an invented sent date. Preserve earlier dates
when moving to paid or void. Currency and invoice number are nonempty single-line text without
control characters or `|`; do not silently uppercase or convert currency identifiers.

Base, expenses and total are explicit finite decimal values, including explicitly supplied
negative adjustments or zero. Missing means unknown, never zero. Check arithmetic with exact
decimal operations; never infer amounts from TIME.csv, task progress or activity, choose an
exchange rate, impose rounding or net a correction against another invoice. Confirmed agreement
terms may supply facts, but an agreement is not required when the user supplies the facts.

Correction is blank or an existing earlier I-ID in the same register; reject dangling/self/cyclic
references. A correction is a distinct append with its own unique invoice number. document_id
is blank or a real registered D-ID in this project's DOCUMENTS.csv of kind `invoice`; inspect
the existing registration when supplied. Registration of a new invoice artifact belongs to its
own authorized document workflow, not an implicit invoice-ledger side effect. Keep PROJECT.md (apart from the
link added when the register is started), agreement/proposal terms and all other registers unchanged.

| Semantic operation | Required facts and transformation |
|---|---|
| `invoice.init` | Read and validate the register, or say it has not been started; report its owner path and current state, and make no changes. Missing/invalid remains an error; init does not create or replace it. |
| `invoice.allocate` | Read and validate, then report `I` plus greatest historical numeric ID + 1 padded to at least four digits (`I0001` for a valid empty register). This preview reserves nothing; append recalculates from actual current state. |
| `invoice.status` | Return preserved rows and exact decimal totals of every nonvoid row grouped by exact currency identifier. Draft, sent and paid rows all contribute; void rows do not. Never combine currencies, silently net corrections or describe this sum as outstanding/unpaid balance. Read-only. |
| `invoice.append` | Require invoice_number, period_start/end, currency, base, expenses and total. Optional sent, paid, correction and document_id default to blank; status defaults to draft. Explicit initial sent/paid statuses require their corresponding supplied dates. Validate all facts, allocate from the whole current historical register, append one row and initialize history with one created event using the actual operation date. Do not accept a caller-selected permanent ID or imported replacement history. |
| `invoice.set-lifecycle` | Select one exact I-ID and an explicitly evidenced event sent, paid or void with its date. Preserve invoice identity, number, period, currency, amounts, correction and document linkage. Apply only the transition rules below and append one event for an actual change. This records evidence; it never sends an invoice/message, charges money or establishes payment from inference. |

Lifecycle rules:

- Draft may become sent, paid or void when the corresponding event is explicitly evidenced.
- Sent may become paid or void. Repeating sent with the same date is a no-op; an explicitly
  requested correction to its sent date appends a new sent event and preserves earlier history.
- Paid may become void. It cannot move back to sent or draft. Repeating paid with the same date
  is a no-op; an explicitly requested correction to its paid date appends a paid event.
- Void cannot move to another lifecycle state. Repeating void is a no-op, retaining the originally
  recorded void event/date. No lifecycle operation erases earlier sent or paid dates/history.
- No operation infers that a sent invoice was paid, backfills sent for a paid row, or transmits an
  external message. Resolve missing event/date evidence before mutation.

History is embedded JSON in the existing CSV cell. A new invoice has exactly
`{"event":"created","date":"YYYY-MM-DD"}`, with the actual operation date rather than an
invented issue/payment date. A real lifecycle change appends
`{"event":"sent|paid|void","date":"<supplied event date>","before":"<prior status>"}`.
These event shapes are closed: created events contain only `event` and `date`; lifecycle
events contain only `event`, `date` and `before`. Validate those exact keys before publication
and again on readback. Explicit authorization/evidence establishes that the lifecycle fact may
be recorded; it does not add an `evidence` key, another history field or a CSV column. Retain
supporting execution evidence separately within the authorized operation's evidence boundary.
Preserve all earlier events as data in order. Sent/paid set only their corresponding date cell;
void sets status and records its date in history, without a new schema column. Initial status
and supplied sent/paid cells record explicit initial facts; do not manufacture additional history.

Append retry first checks existing invoice_number. If every requested fact matches the existing
row (decimal amounts compared numerically), return its ID with no rewrite or created event.
Equivalent decimal scale or JSON formatting alone does not authorize another invoice. A differing
row with that number is a collision requiring reconciliation or a separately authorized correction
with a distinct number. If a prior append succeeded and later lifecycle changes explain the
current state, retain that append's ID and report the observed lifecycle using saved request/history
evidence; never revert it to the original draft or append a duplicate. When evidence cannot
establish the prior operation, preserve the conflicting state and ask for the missing decision.

Publication and recovery follow [the same rules as time](time.md#time-and-invoice-publication-and-recovery).
