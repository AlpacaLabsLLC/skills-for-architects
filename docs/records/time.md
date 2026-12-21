# Time

Part of the [workspace model](../workspace-model.md), which owns the shared rules: the native mutation sequence, boundaries, owners and register layouts.

```text
id,date,hours,description,sources,correction
```

## Native time operations

TIME.csv belongs to the selected project even when its task register is a studio portfolio.
Resolve one valid project through the native context procedure. Read the complete existing
register; a linked file that is missing, or a malformed row, is an error, never an empty register
to create or repair implicitly. A register with no link and no file
[has not been started](../workspace-model.md#registers-that-have-not-been-started). An earlier layout
follows the [shared rules](../workspace-model.md#layouts-a-project-already-has): append only when it
has columns for the ID, date, hours, description and source, and record a correction only when it has
a correction column. Column names match these: id also as `entry id`; sources also as `source`. Any other
column, such as `Person`, is not recognized: leave it blank in the new row, even when the user named someone,
and tell the user which columns were left blank. When the user named a person, say only that the name was not recorded. Offer nothing else about it: no adding it anyway, no hand edit, no correction entry, no other column or file. Sources go in as the register already writes them: a JSON array if its rows use one, otherwise the
tokens separated by `; `. IDs continue its own style. The current layout has the exact six-column header and six cells per row, unique
permanent IDs matching `E` plus at least four decimal digits, valid calendar dates at supplied
`YYYY-MM-DD` or `YYYY-MM` precision, positive finite decimal hours, a nonempty description and
a nonempty JSON array of nonempty source strings. Preserve unknown date precision; do not
substitute an inferred work date. Existing malformed rows remain byte-for-byte unchanged.

Every new duration must be explicitly confirmed by the user. Timestamps, meeting lengths,
commits, task status and activity counts are evidence of work, never evidence of hours or
billability. Hours are exact decimal values: do not round through binary floating point or
silently choose a billing increment. Preserve existing decimal text. A new row may preserve
the confirmed decimal scale; exponent notation, if supplied, must still represent the same
finite decimal value. Zero, negative, infinity, NaN, blank and nonnumeric hours are invalid.

Sources are exact ordered tokens in one JSON-array CSV cell. Each new source is either a
registered document ID plus nonempty item locator (`D000001#item`, six or more ID digits,
whitespace-free item) or a specific user instruction (`conversation:YYYY-MM-DD#instruction-N`).
Validate source dates and actual membership of document IDs in this project's DOCUMENTS.csv;
never invent registration or a conversation instruction. Descriptions and source tokens are
nonempty single-line text without control characters or `|`. A correction is blank or the
ID of an existing earlier entry in this register; do not create dangling/self/cyclic correction
links. Retain all original entries, including entries corrected more than once.

| Semantic operation | Required facts and transformation |
|---|---|
| `time.list` | Read and validate the whole project TIME.csv, then return preserved entries and its owner path. Requested date filtering affects display only. Report the inspected period and unavailable evidence; quiet records do not prove no work or a complete timesheet. When giving a total, calculate it with exact decimals from the hours just read from the file, name the entries it includes, and check that any split adds up to it before replying. No writes or allocation. |
| `time.append` | Require confirmed date, positive decimal hours, description and nonempty sources. Correction defaults to blank. Allocate `E` plus greatest historical numeric ID + 1, padded to at least four digits; an empty valid register starts `E0001`. Append exactly one row. Corrections are new positive-duration entries pointing to an existing entry; they do not edit/delete the original or define net billing. |

Before allocation, detect a repeat by the same date, exact description, ordered source tokens,
correction target and numerically equal decimal hours. JSON whitespace and equivalent decimal
spellings (`1.0` and `1.00`) do not make a new approved duration. Return the existing ID without
changing any bytes. If several historical entries match, preserve them, report the ambiguity
and do not append another. A genuinely separate but identical-looking activity requires distinct
confirmed provenance; do not fabricate a distinguishing token. The register has no history
column: do not add one or turn corrections into hidden edits.

**When the layout has no correction column**, a correction cannot be recorded. Say that it was not recorded and why,
change nothing, and stop there. Never add or offer another time entry in its place, and never advise the user to edit
the original entry by hand, neither its hours nor its sources. If the user then asks what to do, you may offer a task as
a reminder, if you say that the correction is still not recorded.

INVOICES.csv:

```text
id,invoice_number,period_start,period_end,currency,base,expenses,total,sent,paid,status,correction,document_id,history
```

## Time and invoice publication and recovery

**Adding a time entry** uses the sequence in [saving tasks and time](../workspace-model.md#saving-tasks-and-time)
for staging, protection and replacement. **Keep the line endings** ([rule](../workspace-model.md#register-layouts)): before appending, check how TIME.csv's existing lines end, and write the new row, and any line ending added before it, the same way. CRLF stays CRLF; never assume LF. Read the file back and confirm every line ends the same way. It does not ask for proof of exclusive access. The next two paragraphs do not apply to it.
They apply to INVOICES.csv. The [first entry of a project](../workspace-model.md#the-first-time-entry) creates TIME.csv and then adds its link to PROJECT.md.

These are native single-register operations under the shared minimum mutation guarantees, not
calls to a supplied runtime. Read-only previews neither allocate durable identity nor prove write
access. Keep exact confirmed intent, owner identity, original bytes/revision, intended complete
replacement and enough evidence to distinguish a repeated request from a different operation.
Guard the whole owning register, ID/number allocation and any source/document registration used
for validation. Reconcile relevant intervening changes before publication; never overwrite them
based on a stale read or claim that an advisory lock excludes arbitrary external writers.

Fully write a separate replacement, handle short writes/failures, close it, reopen actual staged
bytes, compare them to the prepared replacement and validate the complete CSV and requested
transformation before publication. Preserve existing mode, owner/group, ACL and other relevant
access metadata; use atomic replacement or an equivalent native conditional revision that exposes
a complete old or complete new register. Never truncate, stream into or partially overwrite the
canonical register. If these guarantees cannot be established, preserve it and report the actual
native limitation. Ordinary task-specific host code is allowed; no Arch Studio runner, installer,
bridge, downloaded helper or source checkout is required.

After an interruption, inspect actual canonical bytes/history and retained operation evidence.
If the complete intended result is present, verify and report it without replay or duplicate event.
If the complete original state remains, revalidate identity, sources and concurrency before safe
resume. A third state needs reconciliation; do not blindly restore backups, regenerate an ID or
repeat a lifecycle event. After publication, reread the actual canonical destination and verify
header, row count, global IDs, invoice-number uniqueness, exact intended change, decimal values,
all preserved rows/history/metadata and protected files. Report owner path, affected permanent ID,
new write versus repeat, exact confirmed facts and remaining external action. Do not claim broader
billing, completeness or payment correctness than the inspected evidence supports.

CHANGES.csv in its basic layout; `change-order` owns it and its [construction layout](construction.md#changes-changescsv):

```text
id,description,status,source,document_ids,date,notes
```

SCHEDULE.csv keeps the current master-schedule-owned schema. Document placement does not redefine selected item membership, approval, revision or workbook preservation.
