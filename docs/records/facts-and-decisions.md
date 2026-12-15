# Project vocabulary, facts and decisions

Part of the [workspace model](../workspace-model.md), which owns the shared rules: the native mutation sequence, boundaries, owners and register layouts.

## `project.vocab`, `project.facts`, `project.decision`

Vocab axes are phase/scope/originator, owned by the project bounded tables. List is read-only. Add an explicitly confirmed safe unique component once; existing exact value is a no-op. Rename requires one exact old value and an absent new value; preserve row order and unrelated bytes. Inspect DOCUMENTS.csv and source placements before determining whether the value is used. An unused rename changes only that table. A used rename must follow receive-owned coordinated relocation/link/hash/history semantics together with the vocabulary update, preserving issued/accepted protection; lacking that route, stop before the manifest edit. Stage changes are studio authority (standalone manifest when no studio) and require explicit firm vocabulary scope. Only an explicitly requested phase-add folder creates an empty phase directory.

Facts distinguish confirmed current facts, proposed choices and unresolved information. Preview the exact PROJECT.md section/cells, source locator and effective date, except for [a new fact the user asked to record](#add-a-new-fact); save only approved sourced assertions. Keep Agreement edits with agreement, Status synchronization with studio, and reasoning with decisions. Preserve unrelated sections and provenance; never promote every statement in a saved source, infer confirmation or treat raw chat as archived. A repeated exact fact/source/date is a no-op. Conflicting evidence requires clarification or explicitly labeled uncertainty, not silent replacement of a sourced fact.

**Save exactly what the preview showed.** After a yes, the fact, its source line and its location are written as the preview showed them, character for character: the same words, capitals, date format and punctuation. Do not add a file path or locator, reword a date or tidy the wording when saving. If something should be written that the preview did not show, show it in a new preview and wait for a yes, or leave it out. Read the saved text back and compare it with the preview.

### Add a new fact

Look for the fact everywhere in PROJECT.md first, in tables and in prose. If it is stated anywhere, this is a replacement: follow [Replace a fact](#replace-a-fact). If it is not:

- **The user asks to record it and gives the value:** that request is the yes. Save it, then show exactly what was saved and where. Do not ask a second question. The source is the one the user names, otherwise their instruction.
- **You found or inferred it**, in a document, an email or the conversation: show it with its source and where it would go, and wait for a yes. Then save exactly what was shown, as above.

### Replace a fact

PROJECT.md holds current facts only, one value for each. When a confirmed value replaces another:

1. Find every place PROJECT.md states the fact, including summaries and other prose, whether or not the values agree. If it states more than one current value, show them all, ask which is right, and end the reply there. Show the preview only after the user answers.
2. Before writing any file, show one preview and wait for the user's yes. It has:
   - the old value and the new one, each with its source and date
   - every place PROJECT.md states the fact, with the exact change in each
   - where the old value will be kept: the history entry, or the decision that will state it
   - every other line that will be written, such as the heading of a new FACTS-HISTORY.md and its link in PROJECT.md

   A request that already gives the new value and its source is not that yes, because the user has not seen what will change. One yes covers everything shown, including saving and registering a new decision, so do not ask again unless something shown has changed. Never change or remove text that was not shown.

   If the user wants to keep old wording somewhere, label it as historical in the same preview, with its date if known, as in "1,200 m² (earlier figure, 2026-01-15)". If the user declines the label and two current values would remain, do not apply the replacement. Change nothing, including the history file and the decision, and say that the fact is unresolved.
3. Keep the old value where people can find it. If the change was a choice, record a decision whose Context states the old value, its source and its date. Otherwise add a dated entry to `FACTS-HISTORY.md` in the project root. Create that file on first use and link it under Project records in PROJECT.md. That link belongs to the replacement in every layout, not to a repair on the way past: show it in the same preview and add it with the yes. Do not leave it out.
4. Save the history entry or decision first, then replace the value, source and date in PROJECT.md. If the work stops between the two, the old value is still recorded, and a retry finds the entry instead of adding it again.
5. Read both files back. PROJECT.md states one current value, any old wording that stays is labeled as historical, every place reads as it was shown, and the old value is in the history entry or the decision.

A new FACTS-HISTORY.md starts with the heading `# Facts history`. An entry is one list item. Earlier entries are never edited or removed:

```text
- **2026-03-02: Gross floor area.** Was: 1,200 m² (source: D000004#area, dated 2026-01-15). Now: 1,250 m² (source: D000011#area, dated 2026-03-01).
```

Identity rows (Format version, Document model, Project ID, Type, Kind, Created, Client code), Status, the vocabulary tables and the Agreement section are not facts to replace here. Their owners change them. An overgrown or contradictory PROJECT.md is reported, and cleaned up only when the user asks and has reviewed each move.

### Decisions

Decision authoring takes the actual choice, context, considered options, deciders, proposed/decided status, rationale, consequences and exact sources; preserve unknowns and proposal status. Read all registered decision records to allocate one permanent next decision number above historical numbers, separately from the receive-owned D-number. Ambiguous numbering or unreadable prior decisions blocks allocation. Retain the selected number/preparation across retry. Fill `skills/project/templates/decision.md` and use receive-owned resolve/register with confirmed coordinates and kind=decision. The document ID, byte hash, filename/placement, source and history follow receive semantics; do not invent a parallel decision index. Supersession requires explicit authorization and a new registered document whose supersedes names the original D-ID; preserve original bytes and history. Listing uses document kind=decision. A saved decision does not automatically update current facts, tasks or Agreement.

An earlier project may keep decisions as numbered files in a `decisions/` folder, with no DOCUMENTS.csv. Follow that folder: take the next number above the highest file, keep its file name and heading style, and add a line to its index if it has one. Do not create DOCUMENTS.csv or register the older files unless the user asks.
