# Discovery folder: synthetic example

> Synthetic data only. Sources, numbers, quotations and people are invented; hosts under `example.*` are reserved test domains. Nothing here is evidence about any real tool, paper or product. It shows the layout and the ledger rules of [discovery-research](../../SKILL.md).

## Run defaults

| Item | Value |
|---|---|
| Run date | 2026-12-14 |
| Source types | paper, oss, app, article |
| Time window | none |
| Coverage target | 2 read sources per type (user-lowered from the default 5); article met, paper, oss and app unmet |
| Query budget | 14 per scope (user-lowered from the default 60) |
| Stop condition | budget spent, 8 consecutive attempts without a new relevant URL, or every sub-question answered by two independent rows |

## Scopes

| Scope | Summary | Ledger | Rows (paper / oss / app / article) | Blocked or snippet | Stop reason |
|---|---|---|---|---|---|
| [room-acoustics-estimation](room-acoustics-estimation/summary.md) | Tools and methods for early-stage reverberation estimates in small rooms | [sources.csv](room-acoustics-estimation/sources.csv) | 7 total: 2 / 1 / 2 / 2 | 1 blocked, 1 snippet, 1 partial | Budget spent (14 of 14) |

## Findings

1. **A published method and an open tool cover rectangular rooms only; coverage of other shapes is unanswered.** Rests on room-acoustics-estimation/S001[3] (paper, read in full) and room-acoustics-estimation/S002[4] (README head only), with the trade article's opinion room-acoustics-estimation/S004[1] as weak support; the one lead for irregular rooms is blocked.
2. **The commercial option is priced per user and exports IFC on its paid plan only.** Rests on room-acoustics-estimation/S003[2] and room-acoustics-estimation/S003[3], the vendor's own page, so vendor-only and as of 2026-12-14.

## Supplied context

Per the brief, not sourced: the team wants a concept-stage tool for small rooms. It frames the questions and is not evidence.

## Shared sources

None: this example has a single scope. With several scopes, list here every canonical URL that appears in more than one ledger, with the ids in each; `discovery_sources.py` given all the scope folders prints them. Each scope run that does not own this file writes `notes/readme-fragment.md` and the coordinating run builds this index from the fragments.

## Open across scopes

- Non-rectangular rooms (scope `room-acoustics-estimation`, question Q4).

Knowledge gaps: see each scope's `summary.md`; this index only repeats the stop reasons.
