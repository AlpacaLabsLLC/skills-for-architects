# Query log: room-acoustics-estimation

Synthetic example. Budget 12; every search, fetch or API call counts. Dead ends stay in the log.

| n | date | route | query or URL | examined | outcome | new rows |
|---|---|---|---|---|---|---|
| 1 | 2026-12-14 | web search | `reverberation time estimation small room fast method` | top 8 | two candidate papers; one open access | - |
| 2 | 2026-12-14 | fetch | `https://example.org/papers/2026/fast-image-source-rooms` | full text | read; claims extracted | S001 |
| 3 | 2026-12-14 | fetch | `https://example.org/papers/2026/fast-image-source-rooms.pdf` | - | same work as n2; deduped by canonical URL, noted as `alt:` in S001 | - |
| 4 | 2026-12-14 | fetch | paper-metadata API, search `room acoustics irregular` | 5 results | rate limited on the second call (HTTP 429), no retry; recorded as dead end | - |
| 5 | 2026-12-14 | fetch | `https://publisher.example.org/doi/10.0000/example.2026.0042` | - | login prompt; abstract not available | S006 (blocked) |
| 6 | 2026-12-14 | web search | `open source room acoustics estimator github` | top 10 | roomsim and two unrelated repositories | - |
| 7 | 2026-12-14 | fetch | `https://code.example.org/example-org/roomsim` and its commits page | README, commit list, LICENSE | read; counts taken from the page on this date | S002 |
| 8 | 2026-12-14 | web search | `room acoustics software pricing` | top 8 | two vendors | - |
| 9 | 2026-12-14 | fetch | `https://acoustics-app.example.com/pricing` | full page | read | S003 |
| 10 | 2026-12-14 | fetch | `https://other-app.example.com/` | - | JS-rendered, empty text; docs and pricing paths 404 (counted once); snippet kept | S007 (snippet) |
| 11 | 2026-12-14 | web search | `room acoustics tools compared review` | top 8 | one trade article | S004 after fetch |
| 12 | 2026-12-14 | fetch | `https://api.fxtwitter.com/example_user/status/1000000000000000001` | JSON | post text and date returned | S005 |

Budget spent: 12 of 12. Stopped on budget. Not attempted for lack of budget: a second paper-metadata route for irregular rooms; docs for Other App; a search for non-rectangular tools.
