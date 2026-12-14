# Early-stage room-acoustics estimation tools

> Synthetic example. Every source, URL, number and quotation here is invented to show the format; none of it is evidence. Hosts under `example.*` are reserved test domains.

## Scope

- **Question:** What open or commercial tools estimate reverberation time for a small room at concept stage, and what do they cover?
- **Sub-questions:** Q1 methods published for small rooms; Q2 open-source tools and their maintenance; Q3 commercial offers and prices; Q4 coverage of non-rectangular rooms.
- **Source types:** paper, oss, app, article. **Window:** no limit. **Language:** English.
- **Coverage target:** 2 read sources per type (lowered by the user from the default 5), counted as in the table below.
- **Budget:** 14 attempts (lowered by the user from the default 60). **Spent:** 14 (paper 5, oss 3, app 3, article 3). **Stop reason:** budget spent. Q4 stays open.
- **Answered by:** Q1 S001; Q2 S002; Q3 S003; Q4 open (S006 blocked).
- **Run date:** 2026-12-14. Ledger: [sources.csv](sources.csv). Queries and dead ends: [notes/queries.md](notes/queries.md).

## Coverage

Counted = `full` + `partial` + `abstract` rows in scope; `snippet` and `blocked` rows are leads. `independent` = counted rows not authored or sold by the subject (the app's only counted row, S003, is the vendor's own page). The checker recomputes this table from the ledger.

| Type | full | partial | abstract | snippet | blocked | counted | independent | target | met |
|---|---|---|---|---|---|---|---|---|---|
| paper | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 2 | no |
| oss | 0 | 1 | 0 | 0 | 0 | 1 | 1 | 2 | no |
| app | 1 | 0 | 0 | 1 | 0 | 1 | 0 | 2 | no |
| article | 1 | 1 | 0 | 0 | 0 | 2 | 2 | 2 | yes |

Only articles reached the target; paper, oss and app fell short on this budget. The oss row rests on an API record and a README head, so it is shallow.

## Facts

Each fact cites a ledger row and claim number.

- A published method estimates reverberation time for shoebox rooms and runs 4x faster than the authors' baseline on their 40-room test set (S001[1], S001[2]). It was evaluated on rectangular rooms only (S001[3]).
- roomsim is an MIT-licensed open-source implementation for shoebox rooms with 1,204 stars as of 2026-12-14, last push to any branch 2026-11-02, not archived (S002[1], S002[2], S002[3], S002[5]). Its README says it reports reverberation time per octave band (S002[4]).
- The vendor of Acoustics App lists a Free plan at 0 USD and a Pro plan at 25 USD per user per month billed annually, as of 2026-12-14 (S003[1], S003[2]). IFC export is listed for Pro only (S003[3]).
- One trade article says most free tools handle only rectangular rooms (S004[1]). The article is opinion with some reporting (S004[3]).
- One post's author says roomsim came within 10% of their on-site measurement in one living room (S005[1]). This is a single anecdotal claim, not a validation.

## Inferences

- **Inference:** An open tool for non-rectangular rooms is probably not available among the sources found. Premises: S001[3], S002[4] and S004[1] all describe rectangular coverage only. Reasoning: three sources agree on the limit, but all are narrow in scope and Q4 was not searched beyond the budget, so this is weak support for absence, not evidence of it.
- **Inference:** Acoustics App's price puts it above a zero-cost open tool for a single user. Premises: S003[2] against the MIT-licensed S002[3]. Reasoning: arithmetic on the two as-of-date offers; says nothing about quality or fit.

## Conflicts

None found between rows. S005[1] is not a conflict with S002; it is a single data point that is too thin to confirm or contradict anything.

## Supplied context

Per the brief, not from sources and not cited: the team wants something usable at concept stage for rooms of a few tens of square metres. It frames the questions below and is not evidence about any tool.

## Open questions

- Q4: are there tools or methods for non-rectangular rooms? The one lead, S006, is blocked and unverified.
- Q3: what are Other App's offers? S007 returned only a search snippet; its docs and pricing were not found.
- Does the S001 method's 4x speed-up hold outside the authors' test set? Not examined; only the paper's own table was read.

## Ideas and questions to ask

Untested proposals, each resting on a named inference. They are not findings.

- **Idea:** try roomsim on one non-rectangular room and compare with a measurement. Rests on the first inference above.
- **Ask the team:** is a single reverberation time enough, or are octave bands needed? S002[4] shows the open tool offers bands; nothing here says which the team needs.

## Unverified leads (not summarized)

| Id | Lead | Why unverified |
|---|---|---|
| S006 | Paper on irregular-room estimates (title seen in a search result) | Paywalled; abstract not retrieved |
| S007 | Other App | Site rendered no text; snippet only |

Knowledge gaps: Q4 (non-rectangular rooms) unanswered because S006 is blocked and the budget was spent; Other App (S007) pricing and features not retrieved; S001's speed-up not independently checked.
