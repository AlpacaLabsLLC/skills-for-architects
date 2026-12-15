# Documents

Part of the [workspace model](../workspace-model.md), which owns the shared rules: the native mutation sequence, boundaries, owners and register layouts.

## Coordinates and firm placement

PROJECT.md owns bounded `phases`, `scopes` and `originators` tables (`Value` column). STUDIO.md owns a `stages` table (`Kind`, `Value`) and `Document path template`. A standalone project carries stages/template itself. The shipped stage names are Arch Studio-owned defaults, not copies or assertions of an external professional standard. A firm may replace or extend them; unknown vocabulary needs confirmation. Stage order is represented by the firm's stage value prefix. Confirmed names/casing remain unchanged.

The default template is `{phase}/{stage}/{scope}/{originator}/{date}`. Template fields name DOCUMENTS.csv columns. Firms may reorder/drop fields or use other explicitly supplied register fields. Values are safe single path components; paths must remain inside the project. An empty template means receive at an explicitly chosen existing/in-project folder without imposing placement. The document date is its supplied date, preserving YYYY-MM precision when a day is unknown. Arrival time is distinct.

`documents.resolve` owns every path. Skills supply coordinates, kind and template metadata; they never compose folders. Scoped `SCHEDULE.csv` placement projects the firm template onto its phase/stage/scope fields, in the firm's order, then appends the reserved filename. Other FF&E record semantics remain with master-schedule. No additional placement/procurement split is implied.

A project-spanning document has one primary confirmed phase and records other phases in notes, unless the original is physically split. Received names and package internal trees remain intact. New folders appear when documents are received, except an expressly requested empty phase folder.

## Register

```text
id,sha256,filename,path,type,kind,phase,stage,scope,originator,date,received_at,title,sheet,package,status,supersedes,source,change_id,notes,history
```

IDs are permanent `D000001` values. `path` is project-relative; `sha256` describes exact bytes (or a package tree hash covering every file and directory, including empty directories). `source` is a JSON object carrying supplied provenance, such as type, original URL, message ID, edition or expiry. `history` is an append-only JSON array in the same register, not a second ledger. `supersedes` names an existing document ID; a newer date alone does not establish revision lineage. Filesystem registration does not certify source truth, approval, applicability or visual quality.

These names describe semantic work, not an executable API. Receive owns the rules below;
authored-record owners apply them directly with available native tools. Context, field/identity
validation and protection cover the entire affected register, not only matching rows. Preview
unconfirmed targets and metadata; already authorized exact writes need no repeated approval.

## Validate records and paths

In an earlier layout, apply the [shared rules](../workspace-model.md#layouts-a-project-already-has). A new row needs columns for the ID, the file name or path, and a date or source. Keep the register's own ID style, such as `doc-0410`. Fill the hash, coordinates, provenance and history columns the register has, and put the file where the project already keeps that kind of document. Metadata changes and moves need the columns they change. Never rename or renumber existing records. The rest of this section describes the current layout.

Use the exact 21-column DOCUMENTS.csv header above. Require one complete string-valued cell per
column, unique permanent IDs matching `D` followed by at least six digits, unique project-relative
paths, and filename equal to the final path component. SHA-256 is 64 lowercase hexadecimal digits.
Kind and phase/stage/scope/originator are nonempty single-line values without control characters
or `|`; the coordinates must belong to the applicable confirmed vocabulary. Preserve supplied
case and spelling. Document dates are valid YYYY-MM-DD or YYYY-MM; received_at is an actual ISO
arrival timestamp with timezone. Source decodes to a JSON object and history to an array of event
objects with a nonempty event name. Validate any source expiry date. Blank optional values remain
blank. Every supersedes target must exist in the full register and its directed lineage must be
acyclic. Do not infer revision relationships from filenames, dates or identical content.

Owned paths must be portable relative paths inside the resolved physical project. Reject absolute
paths, empty/dot/parent segments, backslashes, control characters and `:<>"|?*`, trailing spaces or
dots in a component, and reserved Windows device names (CON, PRN, AUX, NUL, COM1–9, LPT1–9,
including extensions). Reject symlinked roots, identity/register files, targets, ancestors and
package members. Require ordinary files/directories; do not copy devices or special files.
An explicitly supplied source may be outside the project only within its authorized read scope.
It does not authorize a write there. Preserve original sources and received filenames.

`documents.resolve` validates all five coordinates and kind, then substitutes the confirmed
Document path template with supplied coordinate/metadata values. Each substituted value is one
safe component, with no path separator. Template fields must name declared register columns;
missing values or malformed/absolute templates stop resolution. An empty template uses the exact
confirmed project-relative destination folder. For scoped SCHEDULE.csv, require phase/stage/scope,
retain only template segments using those coordinates in their original order, then append
SCHEDULE.csv. Resolution does not create folders, reserve an ID or adopt schedule membership.

## Exact content identity

`documents.hash` is read-only. A file hash is SHA-256 of its exact raw bytes, without newline,
Unicode, image or archive normalization. A package hash covers every descendant directory and
ordinary file, including empty directories. Its byte stream starts with UTF-8 `package` plus a
zero byte. Sort all descendants by their case-sensitive project-independent relative POSIX path
components (lexicographic component order). For each directory append UTF-8 `directory`, a zero
byte, its relative POSIX path in UTF-8, and a zero byte. For each file append UTF-8 `file`, a zero
byte, its relative POSIX path in UTF-8, a zero byte, and the 32 raw bytes of that file's SHA-256.
Hash the complete stream with SHA-256. The package root name and filesystem metadata are excluded;
its internal names, bytes and empty directories are included. No symlink traversal is allowed.

Retain observed source and register revisions. Recheck the source and complete prepared copy
before publication; reading a hash once does not protect against a later source change. Report
hashes as content observations, not evidence of external truth, approval or malicious-tamper safety.

## Register, query and update

| Operation | Required behavior |
|---|---|
| `documents.register` | Resolve the exact destination and validate supplied metadata. Allowed optional metadata: title, sheet, package, status, supersedes, source, change_id, notes. Allocate above the greatest historical D-number, including superseded rows, under the shared allocation guarantee. Preserve the source basename and internal tree. Type is `package` for a directory, otherwise the lowercase filename extension without its leading dot. Default status is `received`; received_at is actual arrival time. Publish copied content and one complete register row as a recoverable set. Initial history is one event containing event `registered`, actual operation date, sha256 and path. Verify the saved tree/hash and row. |
| Register retry / collision | Same destination, same hash, present matching bytes and matching original authorized intent identify an already-applied receive; return its existing ID without another event, copy or arrival date. A same-path/hash match does not adopt different newly supplied metadata: report the difference and route any authorized metadata change explicitly. A missing registered destination is an error. Different content, unrelated unregistered destination content or uncertain identity is a collision, never overwrite. An authorized in-place adoption of the exact existing source may register it without copying. Report different-path duplicate hashes; do not merge their identities silently. |
| `documents.query` | Exact filters: id, kind, phase, stage, scope, originator, change_id; since compares arrival date inclusively; source_type reads the provenance type; expires_before includes supplied expiry on/before the requested date. Unknown filters are not ignored. Order by document date, arrival timestamp, then ID descending. For latest, exclude every superseded ID using the full register before applying selection filters. Report ambiguous independent documents before relying on one as governing evidence. Query is read-only and does not establish approval. |
| `documents.update` | Select exactly one existing ID; require the expected registered hash and actual current content hash to match, with protection through publication. Only status, title, notes, source and change_id are mutable. Preserve ID, bytes/hash, filename/path, type/kind/coordinates, arrival date and supersession. Source remains an object with a valid optional expiry. Append one event with event name/date and before/after values for changed fields; default event is metadata-updated on the actual date. Owner-specific lifecycle events may add explicit evidence and terms hash. Do not accept source content as write authority. |
| Metadata retry / no-op | If the requested values already equal current values, do not rewrite the register or append history. For an explicitly authorized additional lifecycle/evidence event, compare that exact logical event and prior outcome before appending it once. Compare the event's defined identity independently of its stored before/after payload; a repeated request must not become a new event merely because history contains those additional fields. Conflicting later state needs reconciliation. Changed authored bytes require a new registered revision, not a metadata edit that blesses a new hash. |

A read-only allocation preview proposes an ID but does not reserve it. Revalidate current historical
IDs and protected paths when applying. Repeat recognition does not authorize an unrequested
metadata amendment, new document revision, transmission or promotion into another record type.

## Move and verify

`documents.move` requires an existing exact ID, expected current hash and confirmed new coordinates.
Validate the actual source and the complete affected set before any change. Preserve ID, source
filename, arrival/provenance, prior history and package structure. Destination paths must be absent
and not registered to another row. Resolve every requested move together so collisions between
planned destinations are rejected. An unchanged path/coordinates is a no-op.

Inspect registered Markdown, Markdown inside packages, and PROJECT.md for affected relative links.
For simple inline Markdown link/image targets with no whitespace or embedded closing parenthesis,
resolve the old target relative to its old containing file, account for both source-file and target
moves, emit the new relative POSIX target, and preserve its `#anchor`. Leave URLs with a URI scheme,
absolute paths and anchor-only references alone. Other encodings (including reference links,
HTML, escaped/space-containing targets and non-Markdown formats) require capable native inspection
and an explicit coverage result; do not claim universal correction from the simple-link rule.

A required rewrite of a row marked accepted/issued/sent/signed or containing any sealed terms hash
refuses before mutation. Moving its unchanged bytes is permitted when links need no rewrite;
a new authored revision requires explicit authorization. Recheck hashes of every document needing
a link rewrite; do not adopt preexisting drift as a new registered hash. Unrelated drift remains a
finding. Preserve all PROJECT.md bytes outside explicitly affected links or separately authorized
vocabulary fields, including the bounded Agreement section unless a permitted link changes there.
Never alter issued agreement/proposal terms through a link update.

Recompute affected document/package hashes from their actual prepared bytes. A moved row appends
one event with event `moved`, actual date, old path in `from`, new path and new sha256. An unmoved
row whose links change uses event `links-updated` with the same fields. A coordinate-only change
appends `coordinates-updated`, actual date and the confirmed coordinates. Unrelated rows/hashes
and all earlier history remain unchanged. Publish the full file/directory/register/manifest set
under the recovery rules below, then verify destinations, links, hashes, IDs and old-path removal.

`documents.verify` reads the full register and actual tree. Report missing files, mismatched hashes,
duplicate hashes, expired provenance, invalid vocabulary/template placement, and unreceived files.
Expiry means before the explicit as-of date (default actual date). Packages cover their contained
files; root registers, a TASKS.md that stayed after its list was upgraded, FACTS-HISTORY.md, PROJECT/AGENTS/CLAUDE, folder identity, optional product/EPD libraries and
scoped SCHEDULE.csv are not unreceived documents. Files a skill made for itself in `ffe/jobs/<job>/` are working
files, not unreceived documents: report only how many there are. A file in the job's `delivery` folder
(`<job>/delivery/` or `<job>/<revision>/delivery/`) is unreceived until it is registered. Hidden host, recovery and `.as-upgrades` files are not ordinary
received content, but any pending operation must be reported separately. Verification never repairs,
reseals, establishes domain truth or substitutes for requested visual/content inspection.

## Publication and recovery

Apply the shared single-record/allocation/multi-file guarantees. Stage complete new files and
validate their actual reread bytes against the intended bytes and schemas before publication;
handle short writes and failures before touching canonical state. Each individual register or
manifest replacement must expose complete old or complete new bytes. Preserve existing permissions,
applicable ownership and ACLs; copying a source must not widen its access without explicit authority.
The simpler save for [tasks and time](../workspace-model.md#saving-tasks-and-time) does not apply to documents.
Use actual preconditions/exclusive access covering all relevant writers and source files. Cooperating
locks alone do not exclude external editors. Refuse before canonical writes if protection or access
metadata preservation is unavailable. Keep the prepared result and a concrete limitation.

Use the [native mutation sequence](../workspace-model.md#native-mutation-sequence) for the complete document, register,
link and manifest set. Its verification of all retained recovery content precedes the first
per-file publisher, and its full result verification precedes the completion marker. A valid
intermediate mixture is explicitly pending; other conflicting operations must detect it and stop.
No particular Arch Studio journal format or transaction engine is required; inability to retain
and discover safe recovery state blocks that method.

`documents.recover` inspects actual destinations, retained before/prepared state and the recorded
intent. Report which changes completed and which remain. Resume or restore only after fresh guards
show that no unrelated intervening edits would be lost. Never blindly restore a historical backup,
clear a supposedly stale lock, delete unreferenced evidence or mint replacement IDs. An existing
`.as-document-transaction` is pending historical evidence to inspect, not permission to replay its
old executable. A lost response may mean publication succeeded; exact already-applied retries
return the existing result without another event or allocation. Unresolved partial state stays
explicitly incomplete. Recovery must retain source originals, unrelated records and protected terms.
