# Upgrade a task register

Part of the [workspace model](../workspace-model.md), which owns the shared rules. The layouts are in [tasks](tasks.md#layouts).

`tasks.upgrade` converts one task register to the extended layout. `tasks.undo-upgrade` puts the original back. Nothing else in Arch Studio converts a register, and neither runs because another skill needed something. Offer the upgrade once when a request needs it. If the user declines, leave the register exactly as it is, say what could not be recorded, and do not ask again in that conversation.

Only the task register changes, plus its link in PROJECT.md when the register moves from TASKS.md to TASKS.csv. The project's identity, documents, decisions, time and invoices stay as they are. A portfolio register belongs to every project in it, so say so in the preview.

## Preview

Read the whole register and write nothing. Show:

- **Who else is affected:** Arch Studio 1.5.4 and earlier, and any host that delivers those releases, cannot list, add or change tasks in an upgraded register. They are instructed to refuse it and leave it unchanged. Everyone who works on the project's tasks needs 1.5.5 or later. Show this first, before the rows.
- **Every status that changes:** the original text beside the new status, who the task waits on, and the note. A row whose status is already a plain word needs only a count.
- **Every row that needs a decision:** see below.
- **Every task whose project is not clear:** see [below](#which-project-a-task-belongs-to).
- **What changes in TASKS.md**, when that is the register: the line range of the table, the number of tasks in it, its first and last task ID, and the exact line that takes its place. Say that every task moves to TASKS.csv and that everything else in the file stays. The table does not have to be printed in full.
- **Where the original will be kept**, with the exact folder path, and how to undo.

Map a status cell this way:

| Original cell | New status | Notes |
|---|---|---|
| Exactly one status word, such as `open`, `done` or `in progress` | that status, spelled as one of the seven below (`in progress` is `in-progress`; `done`, `complete` and `closed` are `completed`) | unchanged |
| Starts with one status word and names no other before any `earlier:` | proposed: that status | the original cell, word for word |
| Anything else: names two statuses, starts with another word, or is blank | the user decides | the original cell, word for word |

Every new status, proposed or decided, is written exactly as one of the seven words: `open`, `in-progress`, `blocked`, `waiting`, `deferred`, `completed`, `cancelled`. Map any other spelling or variant to one of them (`in progress`, `In Progress` and `in_progress` are `in-progress`), and show that exact spelling in the preview.

Text from `earlier:` on is the status before the current one. It does not affect the proposal, and it is kept in notes with the rest of the cell.

For `waiting`, propose who only when the cell says it, as in "waiting on the surveyor". Otherwise the user says who. If the user does not know either, they can say to leave those tasks unresolved: the status becomes `waiting`, `waiting_on` stays blank, and the preview, the result and every later list name them as unresolved. Do not write `Not recorded` or any other stand-in, and do not choose to leave one unresolved for the user. Not knowing who is not that instruction: ask once whether to leave the task unresolved, and apply nothing until the user answers. An instruction already given in the conversation for the same task still applies. Do not infer a status, a person, a date or completion from a task's age, its description or other records. The user can correct any proposal, and can answer for several rows at once.

### Which project a task belongs to

Every upgraded task needs `project_id`. Keep the one the row has. When the row has none:

- **A project's own register, and its PROJECT.md states exactly one Project ID:** use that ID.
- **Anything else**, such as a portfolio register, or a PROJECT.md with two different Project IDs: ask which project each of these tasks belongs to, and list them by ID. The user can answer for several at once. For a portfolio register, accept only a project registered in STUDIO.md. When PROJECT.md gives two IDs and the user picks the one that is not first, stop: PROJECT.md has to be corrected before the upgrade.

Do not take a project from a folder name, a task's text or the rows around it, and do not apply the upgrade while any task has no project. `project_id` is the only missing cell the upgrade fills.

## Apply

A yes covers the previewed mapping of the exact file that was previewed. If the file changed since, preview again. An undo ends that yes: upgrading again needs a new preview and a new yes, even for the same file and answers. Follow the [native mutation sequence](../workspace-model.md#native-mutation-sequence) with this set:

1. Save the original file, its exact bytes and access metadata, in `.as-upgrades/<date>-tasks-<first 8 characters of its SHA-256>/` beside the register, together with a copy of each file as the upgrade leaves it (TASKS.csv, and TASKS.md when that was the register) and `upgrade.json`. That record holds the date, the register's original and new names, and the SHA-256 of each of these files. If that folder already exists, as when the same list is upgraded, undone and upgraded again on one day, add `-2` to the name, then `-3`, and so on. Never write into, replace or remove an earlier backup folder. The only later change to one is the `undone` date its own undo adds.
2. Publish the upgraded TASKS.csv with the original register's line endings on every line, and its final line ending only if the original had one ([line endings](../workspace-model.md#register-layouts)). Read it back to confirm. When the original was TASKS.md, point its PROJECT.md link to TASKS.csv in the same set, and keep TASKS.md in place. Replace only the lines of its task table, with one line: `The task list is now in TASKS.csv.`, where `TASKS.csv` is a Markdown link to that file. Leave every other byte as it was. List other files that mention TASKS.md and leave them alone. From then on TASKS.csv is the register, and TASKS.md is ordinary text that no task operation changes.

Each upgraded row keeps its ID, description, owner, due, dates, source and related text as they were. Missing cells stay blank, except [`project_id`](#which-project-a-task-belongs-to). A `\|` in a TASKS.md cell is `|` in TASKS.csv. Columns the extended layout does not have follow it under their original names, with every value kept. If the register already had notes, the original status comes first and the existing note follows on a new line. History keeps its earlier events and gains one: `{"event":"upgraded","date":"YYYY-MM-DD","from":"earlier"}`, or `"from":"standard"`.

Read the result back: every saved status is exactly one of the seven words (if one is not, say so, and fix it only after showing the fix and getting a yes), the same number of rows in the same order, the same IDs, every nonstandard original status found word for word in notes, the unresolved waiting tasks listed by ID, and the saved original identical to the file that was previewed. Keep the saved folder until the user removes it.

## Undo

1. Find the upgrade in `.as-upgrades/`: of those with no `undone` date, the one whose recorded upgraded file is the current TASKS.csv. If two match, use the later one. If none matches, use the latest and continue to step 3. Check that the saved original still matches its recorded SHA-256.
2. Compare the current TASKS.csv with the recorded upgraded file and, when the register was TASKS.md, the current TASKS.md with its recorded copy. If all are identical, show what will be restored and wait for a yes. The request to undo is not that yes. Then restore the original bytes, name and PROJECT.md link. For a TASKS.md, that also removes TASKS.csv, whose copy stays in the saved folder. Record the date in `upgrade.json` as `undone`.
3. If either differs, or TASKS.md is gone, do not restore anything. List the rows added, changed or removed in TASKS.csv and the lines changed in TASKS.md since the upgrade, and let the user decide. Undo never discards work silently and never merges it by guessing.

Undo gives back the layout the list had, and nothing more. Arch Studio 1.5.4 and earlier work only with the standard layout. Never say that a task list in any other layout works with them, whether it was restored, never upgraded or declined. That includes an 8-column list and TASKS.md.

A repeated upgrade of an extended register, and a repeated undo, change nothing.
