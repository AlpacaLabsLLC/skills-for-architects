# Workspace and memory model

Arch Studio owns semantic procedures and schemas; the user owns studio/project records. MCP workflows use native host tooling and the local record shape. `Format version` is `3`; `Document model` is `1`. These fields identify a schema, not a migration instruction. Existing workspaces are read and extended in the layout they have, and are never converted because a skill ran.

This file holds the rules every record shares. Read the file for the register you are changing as well:

| Work | Rules |
|---|---|
| Set up or administer a studio or project | [setup](records/setup.md) |
| Project vocabulary, facts and decisions | [facts and decisions](records/facts-and-decisions.md) |
| Register, find, move or verify documents | [documents](records/documents.md) |
| Tasks | [tasks](records/tasks.md) |
| Time | [time](records/time.md) |
| Invoices | [invoices](records/invoices.md) |
| Construction changes, contractor certificates, RFI and submittal logs, schedule audits | [construction](records/construction.md) |
| Proposals and agreements | [commercial records](records/commercial.md) |
| Upgrade a task register, or undo an upgrade | [upgrade](records/upgrade.md) |

## Native mutation sequence

Ordinary task and time saves have their own shorter sequence: [saving tasks and time](#saving-tasks-and-time).
For every other canonical mutation, apply these stages to the complete affected set defined by its owning
operation below. They are execution prerequisites, not a required user-facing checklist, Arch Studio runtime
or journal format. Read-only work skips them. Use a native provider revision/recovery facility or
ordinary task-specific tools with demonstrated equivalent guarantees.

1. **Inspect.** Resolve exact authority, identities, current revisions and the complete read/write
   set. Discover pending operations before starting another overlapping mutation; reconcile or stop.
   Establish the available writer protection and inspect applicable permissions, ownership and ACLs.
   Ordinary read/write access or mode bits alone do not establish ACL absence or preservation.
2. **Prepare.** Retain the full original bytes and access metadata of every affected existing file,
   absence conditions for new paths, and the full intended bytes/trees for every replacement or
   addition. Retain exact intent, permanent IDs and publication order. For a multi-file operation,
   this entire set must exist before the first canonical change; a hash, intended row, generated
   code or in-memory object cannot substitute for retained content.
3. **Verify preparation.** Finish the native durable-save operation for **all** recovery content and
   its discoverable pending reference. Establish successful complete writes, flush/synchronization
   or equivalent provider durability, then independently reopen/read every retained original and
   prepared file/revision. Compare actual bytes/tree membership and metadata to the intended set,
   and validate its schemas and cross-file relationships. Only this verified complete set is ready
   to publish. Saving recovery files without reading them back, or validating each file only when
   its publisher is reached, does not satisfy this stage. A failed check leaves canonical state
   untouched. No particular filesystem call is universal; use actual native guarantees and stop
   when the required durability or applicable access metadata cannot be established.
4. **Apply.** Publish only the verified set, in its retained order, with fresh source/revision and
   access-metadata guards before each change. Each register/manifest replacement exposes complete
   old or complete new bytes. Preserve durable pending/progress evidence throughout a recoverable
   multi-file sequence; a mixed intermediate set remains pending. A publisher cannot mark the whole
   operation complete just because the last write returned successfully.
5. **Verify result.** Reopen all actual destinations, including access metadata, and verify the
   entire affected set: intended changes, permanent identities, hashes, history, links, removals
   and preserved unrelated data as applicable. Reconcile interruption or uncertain results from
   the retained set and fresh guards; never restore over intervening edits or replay an allocation.
6. **Complete.** Only after the full result verification passes, persist the completion state and
   report the observed outcome. Failed or unavailable verification retains an explicit pending or
   incomplete result with its recovery reference. An exact retry verifies prior application before
   adding any record/event. A completion receipt alone is not evidence that these stages occurred.

For example, registering `A.md` prepares the original DOCUMENTS.csv, A.md absence condition,
complete prepared A.md and complete prepared DOCUMENTS.csv, and verifies all retained content
before either destination changes. Synchronizing project/studio status prepares and verifies both
complete original manifests and both complete replacements before publishing either. The native
method remains host-selected; no Arch Studio executable is supplied or required.

## Saving tasks and time

These saves are simpler than the sequence above, and use this section in its place: adding, updating, completing,
cancelling or reopening a task (`tasks.add`, `tasks.update`, `tasks.complete`, `tasks.cancel`, `tasks.reopen`), and
adding a time entry (`time.append`), [the first one](#the-first-time-entry) included, when the register is a file in a folder on this
computer. Nothing here needs a lock, a conditional write or proof that no other program can edit the file. Not having
them is not a reason to refuse.

The names below are for TASKS.csv. For another register, use its own file name.

1. **Read** the whole register. Keep its exact bytes and permissions, validate it, and prepare the complete new content.
2. **Look for an unfinished save.** If `.TASKS.csv.earlier` or `.TASKS.csv.new` is already beside the register, another save
   is running or was interrupted. Change nothing, say what you found and ask.
3. **Write two files beside the register,** each only if it does not exist: `.TASKS.csv.earlier` with the exact bytes you read,
   and `.TASKS.csv.new` with the complete new content. Give them the register's permissions, ownership and access rules, finish
   writing them to disk, read both back and check them. If you cannot keep the access rules, stop.
4. **Read the register again, immediately before replacing it,** and compare it with the bytes from step 1. Do this
   comparison and step 5 in the same command. If anything differs, do not replace it: remove the two files you made, say that the register changed and
   that this change was not saved, and stop. Offer to start again from the current register.
5. **Replace it in one step:** rename `.TASKS.csv.new` over the register. Never write into the register itself.
6. **Read the register back** and check it against the prepared content and the original permissions. If it is right, remove `.TASKS.csv.earlier`
   and check that the save left no other file. If it is not right, keep `.TASKS.csv.earlier`, restore nothing on your own, and say what you found.

A request for a task and a time entry is two saves, one after the other. Each is complete on its own. If the second
stops, the first stays saved: say which one was saved. Make no other file, folder or lock in the project. The reply
does not need to describe these steps when they worked.

**Accepted risk:** if two programs save the same register at almost the same instant, between steps 4 and 5, one change can be lost.
Federico Negro accepted this on 2026-12-04 for tasks and time only.

**Everything else keeps the full sequence,** including its writer protection: documents, STUDIO.md, invoices,
product and schedule records, a task list upgrade and its undo, and every change to PROJECT.md except the one link line below.
A register held by an online provider uses that provider's own revision check.

### The first time entry

A project whose TIME.csv [has not been started](#registers-that-have-not-been-started) gets it with its first entry. These are two saves, in this order.

1. **TIME.csv.** There is no earlier copy to keep. Write `.TIME.csv.new` with the header and the entry, and read it back. In the same command, check that
   TIME.csv still does not exist and give the new file that name, in a way that cannot replace a file. If TIME.csv has appeared,
   remove `.TIME.csv.new`, say that the entry was not saved, and stop. Read TIME.csv back and check it.
2. **The link.** Add one line to PROJECT.md, directly after the last line of the list under Project records: `- Time: ` and then a Markdown
   link with `TIME.csv` as both its text and its address, like the Tasks line. Add no blank line. Use the six steps above and the names
   `.PROJECT.md.earlier` and `.PROJECT.md.new`. Change nothing else in PROJECT.md. If it changed in between, do not replace it.

**If the link cannot be added,** keep TIME.csv and its entry, and say that the entry is saved and the link is missing. At the next time
save, if PROJECT.md links the task list and not TIME.csv, add the line then, even when the entry asked for is already there. Never
add the entry a second time to get the link.

## Boundaries and identity

`STUDIO.md` is the studio authority and project registry. `PROJECT.md` alone establishes an implicit project boundary. A valid standalone project is supported without studio creation. `context.resolve` returns a typed project, studio picker, no-projects or no-context result; invalid manifests raise an explicit error. Git roots, task files and prose folders do not establish project identity.

Project ID, human display name, client code, readable folder path and Folder ID are separate. IDs are immutable, names are user-owned and naming conventions are advisory. Managed folder identity is `.as-folder.json` containing only `format: 1`, immutable `folder_id` (`asf_` UUID) and `kind`. Registration rejects conflicting identities. Type (`internal`, `client`), extensible Kind (`building`, `software`, `initiative`) and Status are context, not action gates. AEC applicability warns when Kind differs; it does not block an authorized task.

A studio has STUDIO.md, host instructions, the studio-only empty connector boundary `.mcp.json`, private host skill roots and firm-configured Projects/Operations/Standards/References roots. Project registration is a bounded header-keyed table between `projects:start/end` markers with these columns:

```text
Project ID, Project, Client, Code, Type, Kind, Status, Folder, Opened, Folder ID
```

All registered project paths are safe physical descendants. A studio/project root and owned targets cannot be symlinked. Native system path aliases should be resolved to their physical location before setup. Never change a user's existing folder because its human name differs from an advisory convention.

A fresh project creates PROJECT.md, DOCUMENTS.csv and TASKS.csv, host instructions, `.as-folder.json`, `.gitignore` and empty host skill roots. The other records appear on first use. It creates no prose scaffold folders:

```text
PROJECT.md
DOCUMENTS.csv
TASKS.csv           # absent locally when the studio owns portfolio tasks
TIME.csv            # on first use
INVOICES.csv        # on first use
CHANGES.csv         # on first use
construction/       # on first use: SOV.csv, CERTIFICATES.csv, RFI-LOG.csv, SUBMITTAL-LOG.csv
FACTS-HISTORY.md    # on first use
AGENTS.md / CLAUDE.md
.agents/skills/ / .claude/skills/
```

The root also permits the existing optional product-library.csv and epd-library.csv catalog records. Authored decisions, event records, plans, proposals and contracts are ordinary registered documents, placed by coordinates. Private task output and user evidence never become package reference content. Source catalogs in the package contain original-source navigation metadata only.

## One official copy

Each project has one official copy. The `Official record` row in PROJECT.md's Identity table says where it is, in a form that stays true when the folder is copied: the folder's full path with the home folder written as `~`, or the web address of the shared folder or git repository when people use it from several computers. "This folder" is not a location, because every copy would say it.

Before changing a record, compare the folder you are in with that row. If it is another copy, say so, name the official one and ask which to change. Never merge two copies on your own. Show what differs and let the user choose. A path that is not on this computer, or a web address you cannot open, means "not checked", not "current".

The row is a sourced fact like any other. When the project moves, confirm the new place with the user and [replace the fact](records/facts-and-decisions.md#replace-a-fact). An earlier project without the row keeps working. Changing its tasks, time or facts does not mention or propose the row. Offer to add it only when the user asks where the project lives, or when two copies turn up. Add it only when the user says which copy is official, never on a yes to another change. A proposed row, here or in the [setup preview](records/setup.md), shows the real value (this folder's full path with the home folder written as `~`, or the address the user gives) and a real source, never a placeholder.

**Files that are not downloaded.** iCloud Drive, OneDrive, Dropbox and Google Drive can list a file whose contents are not on this computer. Such a file is not missing and not empty. Say it is not downloaded, ask the user to download it, and do not edit a register until you can read it.

**Git in a synced folder.** A sync service can damage a git repository by copying its internal files while git is changing them. Warn before creating or cloning one inside a synced folder, and never move an existing one without a yes.

**Assistant memory.** The host's own memory, such as a memory folder or saved memories, holds the user's preferences and pointers: where a project is, which skill to use, how they like things written. Facts, decisions and tasks go in the project's records, where everyone on the project reads the same value. When memory and a record disagree, the record is right. Say so, and offer to correct the memory. When the user says to remember something about a project, save it in the project.

## Correspondence

Before writing or sending any message for a project, follow the [correspondence rule](../rules/correspondence.md). PROJECT.md's `Correspondence language` and `Our role` guide the draft, the user sees the exact message, it is sent only after a yes to sending that message, and what was sent is logged.

## Canonical owners

| Information | Owner |
|---|---|
| Studio settings and project registry | studio → STUDIO.md |
| Current sourced project facts and vocabularies | project → PROJECT.md |
| Replaced facts | project → FACTS-HISTORY.md, or the decision that replaced them |
| Document identity, placement, revision links, provenance, history | receive-owned document library → DOCUMENTS.csv |
| Durable choices and rationale | project → document kind `decision` |
| Sent messages | receive → kind `correspondence` |
| Meeting/event account | meeting-minutes → kind `meeting` |
| Site observations and limitations | site-visit-report → kind `site-visit` |
| Durable work plan | Assistant planning, registered through receive → kind `plan` |
| Proposal terms and lifecycle | proposal → kind `proposal` |
| Governing agreements/SOWs/amendments | agreement → kinds `agreement`, `contract` |
| Sourced agreement context and scope | agreement → bounded Agreement section in PROJECT.md |
| Action lifecycle | tasklist → canonical TASKS.csv |
| Confirmed duration | timetracker → TIME.csv |
| Billing facts/history | invoice → INVOICES.csv; issued artifact kind `invoice` |
| Project change register: proposed, directed and approved construction changes | change-order → CHANGES.csv, or the register the project already keeps |
| Contract Schedule of Values and contractor certificates | payment-certificate → construction/SOV.csv and construction/CERTIFICATES.csv, or the workbook the project already keeps. Never INVOICES.csv |
| RFI and submittal logs | rfi-submittal → construction/RFI-LOG.csv and construction/SUBMITTAL-LOG.csv, or the logs the project already keeps |
| Contractor schedule audit | schedule-audit → an authored report; the schedule stays the contractor's |
| Adopted scope schedule | master-schedule → resolved SCHEDULE.csv |
| Reusable product / optional EPD data | product-library / existing explicit-save EPD owners |

Receive owns the document-register procedure. Other authored-record owners follow that same semantic procedure; no nested harness invocation, installed library or dispatcher is required. Saving an event or plan does not automatically promote facts, decisions, tasks, time, acceptance or payment. Exact prior user authorization persists.

## Register layouts

Registers are UTF-8 with RFC-style CSV quoting and a header row. Empty cells mean unknown or not supplied, never zero or inferred permission. **Every write keeps the file's line endings, in every layout.** Before appending to, changing or rewriting TASKS.csv, TIME.csv, DOCUMENTS.csv, any other register or PROJECT.md, including an upgrade or an undo, check how its existing lines end: if they end in CRLF, every new or rewritten line and any line ending added before a new row end in CRLF too; if LF, then LF. A rewritten file ends the way the original did, with or without a final line ending. Never mix them, and read the file back to confirm. Each register file above states its current header; new document rows are also described by `schema/documents.schema.json`. A malformed file is never rewritten.

CHANGES.csv has a basic layout, below, and a [construction layout](records/construction.md#changes-changescsv) that adds cost, time and approval columns. `change-order` writes it:

```text
id,description,status,source,document_ids,date,notes
```

SCHEDULE.csv keeps the current master-schedule-owned schema. Document placement does not redefine selected item membership, approval, revision or workbook preservation.

### Layouts a project already has

A project may predate the current layout. Work in the layout it has:

1. **Match columns by name**, ignoring case, spaces, hyphens and underscores. A register file lists the other names it accepts. Two columns that match the same field make the layout ambiguous: stop and report it.
2. **Check that the layout can hold the change.** Each register file names the fields a new row needs. If one has no column, do not store it in another column and do not add a column. Say what is missing, and for tasks offer the [upgrade](records/upgrade.md).
3. **Add a row by appending it.** Keep the file's column order, line endings (CRLF stays CRLF), byte-order mark and ID style, and leave every existing byte as it was. If the last line has no line ending, add the file's own line ending first. Leave columns you do not recognize blank in the new row.
4. **Change a row by replacing only that row.** Never parse and rewrite the whole file.
5. **Do not repair or convert** other rows, headers, IDs, names or identity on the way past. Report what looks wrong.

An earlier project has `Format version` 3 in PROJECT.md and no `Document model` row. It may also have no `Kind`, no `.as-folder.json`, and a studio project table without the `Kind` and `Folder ID` columns. Its Project ID is its identity. Missing identity is not an error and is never invented; an `.as-folder.json` that exists but is malformed is an error. Setup, registration and other studio changes still need a current project.

### Registers that have not been started

PROJECT.md links each register the project uses. A linked register that is missing is an error: report it, and do not create an empty one in its place. When PROJECT.md has no link to TIME.csv, INVOICES.csv or CHANGES.csv and the file does not exist, that register has not been started. Read-only work says so. The first authorized row creates the file with its current header and adds its link under Project records in PROJECT.md, as one recoverable set. For TIME.csv, follow [the first time entry](#the-first-time-entry) instead: the file first, then its link. If an earlier register of the same kind exists, such as TIME.md, stop and ask instead of starting a second one. The [construction registers](records/construction.md) under `construction/` follow the same rule.
