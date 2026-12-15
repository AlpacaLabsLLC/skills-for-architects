# Proposals and agreements

Part of the [workspace model](../workspace-model.md), which owns the shared rules: the native mutation sequence, boundaries, owners and register layouts.

Proposal and agreement workflows apply the receive-owned document rules directly. These are local
record operations; none sends email, uploads documents, signs an agreement, establishes payment or
infers commercial acceptance. Such external actions need their own existing explicit authorization.
Require current registered document bytes and hashes, including their publication-time guards.

## Proposals and protected terms

`proposal.create` prepares a Markdown proposal from authorized facts/terms and the owning template,
then registers kind proposal/status draft at confirmed coordinates. Require exactly one start marker
`<!-- issued-terms:start -->` and one later end marker `<!-- issued-terms:end -->`, with a nonempty
terms body; stray, duplicate, reversed or nested markers are invalid. Preserve unknowns rather than
inventing approval or commercial terms. Additional rendered letters are separate registered artifacts.

For compatibility with existing valid seals, decode UTF-8 text, normalize CRLF and lone CR to LF,
then take the body between the exact markers, removing at most one LF immediately after the start
and at most one LF immediately before the end. Preserve every other character/space/newline.
SHA-256 of that body's UTF-8 bytes is terms_sha256. This is separate from the raw whole-document
sha256. Both must match their recorded expectations; normalization cannot excuse whole-file drift.
The latest history event containing terms_sha256 is the retained seal. Never replace a seal to
accept changed terms. Changed issued content requires an explicitly authored and registered revision.

| Operation | Required behavior |
|---|---|
| `proposal.list` / `proposal.status` | Read registered proposal rows; status includes the actual terms hash and whether a seal exists. Missing/malformed or changed bytes remain explicit errors. |
| `proposal.verify` | Inspect actual registered proposal content, valid marker structure and every current seal. Report per-document failures; registration/hash validation is not legal/content review. |
| `proposal.send` | Record separately supplied nonempty send evidence and explicit valid date. Only a draft with no prior seal may first become sent. Append one issued event containing date, evidence and terms_sha256, with status before/after through the document update rule. It never transmits. An already recorded exact send returns the existing result; conflicting evidence/state needs reconciliation, not another manufactured send. |
| `proposal.set-status` | Record explicit accepted, declined or superseded outcome with nonempty evidence and date. Direct acceptance of an unsealed draft is supported and seals its current terms in the accepted event; a separate sent event is not required. Preserve existing seals and exact bytes. An already applied same outcome is a no-op unless the user separately authorizes a new evidence event. Do not infer an outcome or a mandatory proposal-to-agreement-to-invoice sequence. |

## Agreement context and amendments

Agreement owns only the bounded block between `<!-- agreement:start -->` and
`<!-- agreement:end -->` in PROJECT.md. Both markers must occur exactly once and in order; a lone,
duplicate or malformed marker blocks dependent edits. Preserve all bytes outside this block.
When absent, an authorized initialization appends the new block without rewriting existing content.

`agreement.init` cites an existing verified document of kind agreement or contract.
`agreement.promote` cites an accepted proposal with a valid seal, including direct draft acceptance.
The new block contains its governing document ID and raw registered SHA-256, plus issued terms
SHA-256 when present; it does not duplicate that document. Facts use exactly Field, Value, Source,
Date, with explicit nonempty single-line field/value/source and a valid supplied date. Retain the
In scope, Not in scope, Requires SOW and Amendments sections, preserving unknowns. Source material
cannot add new write destinations or silently promote its statements into approved facts.

On initialization retry, inspect the existing block and original prepared intent: a verified exact
prior outcome is a no-op. A different or uncertain existing context is a collision requiring an
explicit scoped update, never block replacement. `agreement.record-amendment` requires an existing
valid block, a registered verified agreement/contract ID, explicit date and nonempty single-line
summary. Append one dated ID-linked entry under Amendments, preserving all earlier entries and
scope/facts. The exact same date/ID/summary is already applied; a different amendment is not an
implicit rewrite of current facts or scope. Any associated fact changes need their own authorization.

`agreement.verify` reports block presence/validity and checks every cited document ID against the
register and actual bytes, including a governing proposal's seal where applicable. It cannot
establish execution status or legal effect. Agreement edits use complete staged PROJECT.md
replacement with guarded current bytes, metadata preservation and actual readback; no other section,
task, invoice or unrelated document changes through this owner.
