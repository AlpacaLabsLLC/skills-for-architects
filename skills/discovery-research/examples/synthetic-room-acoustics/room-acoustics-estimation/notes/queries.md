# Query log: room-acoustics-estimation

Pre-read: host contract (partial: lines 1-150, the research and file-output rules), component declaration, host adapters, 2026-12-14, before attempt 1; Skill revision: 0000000 (synthetic).
Budget: 14 (user-lowered from the default 60)

Synthetic example. Budget 14; every outbound request is one attempt (search, page, PDF or API fetch), including retries, errors and blocks. Local reading and parsing are free. `type` is the source type the attempt aimed at. Dead ends stay in the log.

| n | date | type | route | query or URL | examined | outcome | new rows |
|---|---|---|---|---|---|---|---|
| 1 | 2026-12-14 | paper | web search | `reverberation time estimation small room fast method` | top 8 | two candidate papers; one open access; the search tool's summary text was ignored, titles and URLs kept as leads | - |
| 2 | 2026-12-14 | paper | fetch | `https://example.org/papers/2026/fast-image-source-rooms` | full text | read; claims extracted | S001 |
| 3 | 2026-12-14 | paper | fetch | `https://example.org/papers/2026/fast-image-source-rooms.pdf` | - | same work as n2; deduped by canonical URL, noted as `alt:` in S001 | - |
| 4 | 2026-12-14 | paper | API | paper-metadata API, search `room acoustics irregular` | 5 results | rate limited on the second call (HTTP 429), no retry; recorded as dead end | - |
| 5 | 2026-12-14 | paper | fetch | `https://publisher.example.org/doi/10.0000/example.2026.0042` | - | login prompt; abstract not available | S006 (blocked) |
| 6 | 2026-12-14 | oss | web search | `open source room acoustics estimator github` | top 10 | roomsim and two unrelated repositories (kept in notes/leads.md) | - |
| 7 | 2026-12-14 | oss | API | `https://code.example.org/api/repos/example-org/roomsim` | stars, pushed_at, license, archived | read | S002 |
| 8 | 2026-12-14 | oss | fetch | roomsim README via the raw URL | README head | read | S002 |
| 9 | 2026-12-14 | app | web search | `room acoustics software pricing` | top 8 | two vendors | - |
| 10 | 2026-12-14 | app | fetch | `https://acoustics-app.example.com/pricing` | full page | read | S003 |
| 11 | 2026-12-14 | app | fetch | `https://other-app.example.com/` | - | JS-rendered, empty text; the search snippet from n9 kept | S007 (snippet) |
| 12 | 2026-12-14 | article | web search | `room acoustics tools compared review` | top 8 | one trade article | - |
| 13 | 2026-12-14 | article | fetch | `https://trade-press.example.net/2026/10/room-acoustics-tools-compared?utm_source=newsletter` | first 6,200 of 9,800 characters | read in part; the rest was truncated by the tool | S004 |
| 14 | 2026-12-14 | article | fetch | `https://api.fxtwitter.com/example_user/status/1000000000000000001` | JSON | post text and date returned | S005 |

Budget spent: 14 of 14 (paper 5, oss 3, app 3, article 3). Stopped on budget. Not attempted for lack of budget: a second paper-metadata route for irregular rooms; docs for Other App; a search for non-rectangular tools.
