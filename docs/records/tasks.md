# Tasks

Part of the [workspace model](../workspace-model.md), which owns the shared rules: the native mutation sequence, boundaries, owners and register layouts.

Project mode owns a project-local TASKS.csv. Portfolio mode owns one studio file filtered by Project ID. All-project project-mode views are read-only merges, with qualified display IDs. Switching task topology operates only on empty registers; populated registers are never merged or split.

## Layouts

| Layout | Columns | What works |
|---|---|---|
| **Standard** | 13, below | Everything except `waiting`, `deferred`, who a task waits on, and notes |
| **Extended** | 15, below; any extra columns the project had follow them | Everything |
| **Earlier** | Any other CSV, or a Markdown table in TASKS.md, with columns for the ID, description, status and source | List and add; a change only when the layout can hold it |

Standard, the same header in project and portfolio modes:

```text
id,project_id,description,owner,due,status,created,updated,completed,cancelled,source,related,history
```

Extended:

```text
id,project_id,description,owner,due,status,waiting_on,notes,created,updated,completed,cancelled,source,related,history
```

Standard becomes extended, and earlier becomes extended, only through the [upgrade](upgrade.md) the user asks for or accepts. No other operation changes a header. When a request needs `waiting`, `deferred`, who, or notes and the register is not extended, explain that, then warn that Arch Studio 1.5.4 and earlier cannot use an upgraded register. The warning comes before the first mention that the list can be upgraded, not only before the question, in every reply that mentions or offers the upgrade, even when the request did not need it. Then offer the upgrade preview. If the user declines, leave the register exactly as it is and say what was not recorded, such as "T0012 is still open; that it waits on the surveyor was not saved." Do not record waiting as `blocked`, put who or a note in another column, or drop it without saying so.

New projects and studios start with the standard layout, because Arch Studio 1.5.4 and the 1.5.3 instructions that hosted delivers accept only that header. Never say that a register in any other layout works with them, whether it was restored, never upgraded or declined.

### Earlier layouts

Apply the [shared rules](../workspace-model.md#layouts-a-project-already-has). Column names match these: description also as `task` or `action`; due as `due date`; project_id as `project`; waiting_on as `waiting on`. When both TASKS.csv and TASKS.md exist, TASKS.csv is the register; after an [upgrade](upgrade.md#apply), TASKS.md keeps the text that was around the list. A TASKS.md must hold exactly one matching table; otherwise stop and ask.

- **IDs** keep the register's own style. Take the prefix of the last row, add 1 to the greatest number used with that prefix, and keep its width: after `T-060` comes `T-061`. An empty register starts at `T0001`.
- **Status words** keep the register's own spelling: if finished tasks say `done`, a newly finished one does too.
- **A status cell that holds more than a status word is history.** Never overwrite it. Offer the upgrade, which keeps it in notes.
- **Cancel and reopen** need a reason, and the standard history needs a history column. When the layout has nowhere to keep the reason, offer the upgrade.
- **Other rows** are not validated against the standard rules and never change. Report duplicate IDs and unreadable rows. A duplicate ID cannot be updated until the user says which row is meant.

## Native task operations

Read the entire register before a task operation. In the standard and extended layouts, header order is exact and every row has one cell per column. Validate UTF-8/CSV, unique IDs, nonempty project_id/description/source, declared statuses, actual calendar dates (`YYYY-MM-DD`, or supplied
`YYYY-MM` precision), and a JSON array in each history cell. Created/updated are required;
due/completed/cancelled may be blank, except a completed/cancelled row requires its corresponding
closure date. IDs match `T` plus at least four decimal digits in the standard layout. An extended
register may keep the ID style it had before the upgrade, and a row whose history has an `upgraded`
event from an earlier layout may keep blank or unusual dates and a blank source, because the upgrade
does not invent them. Reject other invalid rows anywhere in the register, including other portfolio
projects; preserve the entire original byte-for-byte until an explicitly authorized repair. Do not
replace one header with another or treat a missing file as an empty register.

The statuses are `open`, `in-progress`, `blocked`, `completed` and `cancelled`, and in the extended layout also:

- `waiting`: someone else has to act. `waiting_on` names who, and is required. The one exception is a row upgraded from an earlier layout whose text never said who: it keeps `waiting_on` blank, which means unresolved. Report those tasks by ID in every list and after every task change until someone names the person. Never fill the cell with `Not recorded`, `unknown` or a guess, and never count such a task as answered.
- `deferred`: put off by choice. `due` can hold the month or day to return to it.

`waiting_on` is blank for every other status. `notes` is plain text for people: where things stand, in the present. It may have several lines. Status never holds narrative, and history stays in its JSON cell. When a note is replaced, the history event keeps the earlier one.

The native context result identifies exactly one owning task register. In project mode each row must
carry that project ID, when the layout has that column. In portfolio mode each row must refer to a
registered project, and writes select only the exact intended project; a portfolio register without a
project column is ambiguous, so stop; only the [upgrade](upgrade.md#which-project-a-task-belongs-to) can add one, by asking. IDs allocate across the entire portfolio. Read-only
all-project views qualify IDs as `project-id:task-id`, keep source register identity, and report
missing/malformed projects independently. They are not a second writable register.

| Semantic operation | Required facts and transformation |
|---|---|
| `tasks.list` | Read and validate the whole register, then return the selected project's rows and owner path, and name any waiting task whose person is unresolved. Do not mutate, allocate IDs or append history. |
| `tasks.add` | Require an observable nonempty single-line description and exact provenance. Owner defaults to `Unassigned`; due and related default to blank. Allocate the next ID above the greatest historical one: `T` plus at least four digits in the standard layout, the register's own style otherwise (empty register starts `T0001`). Set project_id to the selected project, status `open`, created/updated to the actual operation date, closure cells blank, and history to one `created` event. Preview the actual row if its exact content is not already authorized. |
| `tasks.update` | Select exactly one existing task ID in the intended project. Only description, owner, due, related, notes, waiting_on and an active status (`open`, `in-progress`, `blocked`, `waiting`, `deferred`) are routine-change fields; notes, waiting_on, `waiting` and `deferred` need the extended layout. Setting `waiting` requires waiting_on; any other status clears it, and history keeps the earlier value. Preserve ID, project_id, created, source, closure dates and prior history. Never close through update or reactivate a closed task; explicit lifecycle operations own those changes. Metadata on a closed row may change while its status remains unchanged. |
| `tasks.complete` | Set an active task to `completed`, set completed to the operation date and clear waiting_on. A cancelled task must be reopened first. Already completed is a no-op. Preserve cancelled if historically populated. |
| `tasks.cancel` | Require the user's nonempty reason; set status `cancelled` and cancelled to the operation date, and clear waiting_on. Already cancelled is a no-op. Preserve any historical completed date. |
| `tasks.reopen` | Require the user's nonempty reason; set status `open`, preserving all previous closure dates/history. Already open is a no-op. |

Source is one of three: a real registered document ID plus item locator (`D000001#item`, or the
register's own ID style, with a nonempty whitespace-free item); a specific user instruction
(`conversation:YYYY-MM-DD#instruction-N`); or the exact `https://` address of the item the task comes
from, such as an issue, without credentials. Validate the actual date and registered document
membership in the selected project's DOCUMENTS.csv for document sources. Do not fabricate a
document registration or promote an action from a plan/event merely because it is mentioned.
Same source in the selected project requires linking/updating the existing task or a user-confirmed
nonempty distinct reason for a genuinely different action. A confirmed distinct task still needs
retry detection; a repeated distinct reason does not authorize repeated additions.

History is embedded JSON, quoted as one CSV cell. Preserve earlier events as data, in order.
The initial event is `{"event":"created","date":"YYYY-MM-DD","distinct_reason":""}`;
use the supplied distinct reason when applicable. A real mutation appends exactly one event with
`event` equal to `update`, `complete`, `cancel` or `reopen`, `date` equal to the actual operation date,
`before` equal to the full prior row except its history cell, and `reason` equal to the supplied
reason (otherwise empty). Set updated to that same date. Do not rewrite past events or clear old
closure evidence. Descriptions, source tokens and required reasons must be nonempty single-line
text without control characters; notes may also contain line breaks. Dates and JSON keep their declared formats.

A `|` is ordinary text in TASKS.csv: store it as it is, with no backslash. Where a task is written into a Markdown
table, such as TASKS.md or a table in a reply, write `\|` so the row keeps its columns. In a Markdown list, escape it only
if it would change how the list reads. Reading a TASKS.md cell turns `\|` back into `|`. The task's own text never changes.

## Task mutation, repeat and recovery evidence

Save a task change with the sequence in [saving tasks and time](../workspace-model.md#saving-tasks-and-time). It covers
every operation in the table above that writes, in each layout, when the register is a file in a folder on this computer. It
keeps the register completely old or completely new at every moment, and stops if the file changed. It does not ask for proof of
exclusive access. [Upgrade and undo](upgrade.md) keep the full [native mutation sequence](../workspace-model.md#native-mutation-sequence).

A register held by an online provider uses a provider conditional revision with equivalent complete-state visibility.
If the register can only be read, list it and change nothing.

Before a retry, compare original authorized intent, prior before/after evidence and actual current
rows/history. If the original change is already applied, return the existing ID/result without a
second allocation, history event, date change or write. An update whose requested fields already
equal current fields is a no-op. For add, exact source plus the same intended row and initial event
can identify the prior result; a conflicting row or uncertain distinct-action match requires
reconciliation, not another ID. If a later edit intervened, reconcile it rather than reapplying the
old request over it. A missing completion response is not proof that publication failed.

An interrupted replacement may leave the old register or the complete new register. Determine
which from preserved bytes/revisions and actual readback; verify the new state as applied or
resume from the unchanged old state after a fresh conflict check. A partial, malformed or otherwise
unexpected register remains explicit pending recovery and blocks further mutations. This is recovery
for an observed damaged or externally changed state, not permission to select a publication method
that can expose a partial canonical file. Restore prior bytes only when that restore cannot erase
intervening changes. An interrupted save can leave `.TASKS.csv.earlier` or `.TASKS.csv.new` beside the register: compare them with it,
say what you found and ask before removing them. Other recovery evidence can use the
host's native revisions or existing task/session evidence; no Arch Studio journal engine or second task
history ledger is required.

Report the exact register, project ID, affected task IDs, changed/no-op/blocked or partial result,
any problem with the save, and fresh checks. Verify row count, global unique
IDs, preserved access metadata, requested fields/status/source, appended event count and preservation of all unrelated rows
and earlier history. Instruction retrieval or a successful save command alone is not completion.

TIME.csv:

```text
id,date,hours,description,sources,correction
```
