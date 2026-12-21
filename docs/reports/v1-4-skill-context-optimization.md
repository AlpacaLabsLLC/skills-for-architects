# v1.4 skill context optimization

Measured with `scripts/audit-skill-context.sh`. Characters, words, and lines are exact local counts. Estimated tokens use the explicitly approximate formula `ceil(characters / 4)`; they are not provider token counts and no external service is called.

| Measure | Baseline | Final | Delta |
|---|---:|---:|---:|
| Skills discovered | 46 | 59 | +13 (+28.3%) |
| Description characters | 12,990 | 13,656 | +705 (+5.4%) |
| Description estimated tokens | 3,266 | 3,440 | +184 (+5.6%) |
| Skill-body characters | 387,881 | 553,688 | +165,821 (+42.7%) |

The standing-description reduction preserves distinguishing positive and negative routes in high-risk pairs: workplace programming versus code occupancy, EPD write versus parse/find/compare, product research versus image matching/pairing, and NYC base zoning versus BSA relief/3D visualization.

Progressive disclosure in this pass extracted the 120-line inline image processor into an image-resizing helper (removed in 1.5.6) and changed the slide-deck startup from a 22-row table dump to loading the existing `slide-types.md` reference when needed. The larger zoning, EPD, workplace, occupancy, and SIF bodies still need deeper output-parity fixtures before bulk movement; they were intentionally left in place rather than moved without enough verification.

The final column is the integrated checkout measurement, including correctness, interface, and cross-harness compatibility changes merged after the initial optimization lane, the three commercial-records skills (proposal, agreement, invoice), and the read-only architecture-knowledge skill added afterwards. The body increase has three causes: the concise Codex/Claude invocation and path-resolution contract added to every bundled skill, the three commercial-record skill bodies, and the architecture-knowledge instruction surface; its detailed source corpus stays in on-demand reference files. These are dated measurements. `tests/test-context-audit.sh` now checks deterministic parsing and enforces the live budget documented in [the 1.5.6 report](v1-5-6-startup-budget.md).

Foundation integration refresh (2026-09-05, code commit `2957b91`): skill-body bytes increased by 770 from the preceding candidate measurement (450,601), reflecting commercial duplicate/record-separator guidance and category-discovery links. Skill count and description totals are unchanged. This table intentionally tracks the integrated checkout; the prior measurement is retained here as history.

FF&E integration refresh (2026-09-05): the expanded candidate has 53 skills. Added audit/cut-sheet/book entry points and shared record, source-evidence and host-workbook boundaries increase context intentionally. The preceding foundation measurement was 50 skills, 12,081 description characters, 3,041 estimated description tokens and 451,371 body characters. Shared layout rules remain in centralized studio assets rather than copied into each skill.

Host-contract foundation refresh (2026-09-07): a fresh `scripts/audit-skill-context.sh`
measurement reports 518,847 skill-body characters, 19,955 above the preceding FF&E
measurement of 498,892. This includes shared-policy/declaration links and the current
integrated instruction corrections. Skill count remains 53; description characters remain
12,791 and estimated description tokens remain 3,219. Each component reads its adjacent
declaration and relevant shared profiles; this skill-body metric does not include those
on-demand JSON resources and is not a measurement of complete runtime context or host acceptance.

Product-library ownership refresh (2026-09-07): the bounded W3 increment adds one skill,
bringing the candidate to 54, and redirects existing product saves to its preview/hash/request-ID
contract. The master-schedule description now identifies adopted records and compatibility routing.
Fresh totals are 12,904 description characters, 3,248 estimated description tokens and 527,520
body characters. The prior 53-skill host-contract measurement remains historical evidence above.

Observation, applicability and clip-log integration refresh (2026-09-07): 55 skills, 13,158
description characters, 3,312 estimated description tokens and 538,900 body characters.
This includes the clip entry point and narrow shared-contract links, not a claim of accepted
URL extraction, legal applicability, host execution, customer delivery or publication.

Evidence reliability refresh (2026-09-08): 58 skills, 13,799 description characters,
3,474 estimated description tokens and 552,044 body characters. Added three singular extraction/
comparison procedures and targeted safeguards. Prior 55-skill figures remain historical above.
These are instruction-size measurements, not an end-to-end evaluation result.

R2 lighting inventory refresh (2026-09-09): 58 skills, 13,823 description characters,
3,480 estimated description tokens and 553,750 body characters. The lighting and reconciliation
procedures now preserve non-additive inventory identity and link the versioned observation contract.
No source-verification, customer acceptance or publication claim follows from these measurements.

R2 product identity refresh (2026-09-09): 58 skills, unchanged 13,823 description characters and
3,480 estimated description tokens, and 555,242 body characters. Intake and document workflows now
reference one product identity policy and explicit filename mappings without changing canonical IDs.

R2 shared capability refresh (2026-09-09): 58 preserved skill names, 13,449 description characters,
3,388 estimated description tokens and 553,977 body characters. Eleven task-first descriptions now derive
from the existing component registry, and those skills refer to one delivery adapter. These
package measurements do not establish native host registration, selection or execution.

R2 Norma coordination refresh (2026-09-09): 59 skills, 13,695 description characters,
3,450 estimated description tokens and 552,993 body characters. The new coordinator preserves
existing domain owners; studio forwards generic tasks and retains administration. Routing examples
and optional preference mechanics are loaded references. Package counts do not prove model selection
or persistent preference behavior. The preceding 58-skill measurements remain historical above.

R2 completion reporting refresh (2026-09-09): 59 skills, unchanged 13,695 description
characters and 3,450 estimated description tokens; 553,507 skill-body characters. Norma and studio
link one shared reporting reference. The reference and critical-path dependency declarations
distinguish actual work and verification from instruction delivery; these counts do not prove
workflow completion or host acceptance.

R2 evidence regression refresh (2026-09-09): 59 skills, unchanged 13,695 description characters
and 3,450 estimated description tokens, and 553,702 body characters. The PDF entry point links
the optional explicit page map; map validation and host retrieval guidance remain shared references.
These counts do not establish OCR, visual correctness or complete hosted-story acceptance.
