# Discovery sources ledger

`sources.csv` is the provenance ledger of a discovery-research folder, written by [`/as:discovery-research`](../skills/discovery-research/SKILL.md). One file per research scope, one row per source, exact header below. It records what was retrieved and what each source supports; it is evidence, not a decision record, and adopts nothing into a project, library or schedule.

General CSV encoding, quoting and empty-value rules follow [csv-conventions.md](./csv-conventions.md) (UTF-8 without BOM, RFC 4180 quoting, empty field for unavailable values, no `null`/`N/A` placeholders). This ledger is a derived research artifact: it is not a project-root library and has no native mutation owner.

## Header (15 columns, exact order and case)

```csv
id,url,canonical_url,title,author_org,published,retrieved,source_type,access_level,claim_extracted,relevance_to_scope,confidence,locator_or_excerpt,license_or_usage,notes
```

A header that differs in name, order or count is invalid; fix the file rather than adding columns. Put anything extra in `notes`.

## Field definitions

| Column | Required | Definition |
|---|---|---|
| `id` | yes | `S` plus at least three digits (`S001`). Unique within the file, assigned in order of row creation, never reused or renumbered, even when a row is superseded; a lead later read in full keeps its id. Cite as `S001` inside a scope and `<scope-slug>/S001` across scopes. |
| `url` | yes | The URL actually requested or opened, exactly as used (tracking parameters and all). For a user-supplied file with no URL, `supplied:<label>` where the label is a short user-chosen name, never an absolute path. |
| `canonical_url` | yes | Normalized identity used for deduplication; rules below. Unique within the file. |
| `title` | yes | Title as shown by the source. If unavailable, leave a short descriptive label in square brackets, for example `[untitled pricing page]`. |
| `author_org` | no | Authors, maintaining organization or publisher exactly as shown. Several authors are separated by `; `. Blank when not shown; never inferred. |
| `published` | no | The source's own publication date, as it states it (byline date, paper date, release date), ISO 8601 (`YYYY`, `YYYY-MM` or `YYYY-MM-DD`, as precisely as stated). For `oss`: the date of the repository's latest release, with `release: <tag>` in `notes`; blank when there is no release or the repository is a monorepo whose latest tags are sub-packages. Never a `pushed_at`, commit, crawl or last-modified date, and never a date taken from a URL path or slug; an "Updated" or last-modified date is `modified: <date>` in `notes`, and an archive snapshot's date is `snapshot: <date>` (the as-of date); neither is `published`. Blank when unknown, which is usual for vendor pages and repositories; never guessed. |
| `retrieved` | yes | `YYYY-MM-DD` of the actual retrieval that produced the claims in this row (host clock date). A re-retrieval updates this date and is noted in `notes`. |
| `source_type` | yes | One of `paper`, `oss`, `app`, `article`, `other`. Posts and threads on social platforms and vendor or trade reports are `article`; standards, user-supplied documents and anything else are `other`. |
| `access_level` | yes | What was actually read: `full` (the whole document, page or post was retrieved as text and read; a forge or registry API record alone is never `full`), `partial` (the text was cut off or only part of a long page or PDF was read, or a repository's API record plus part of its README: say what in `notes`, for example `read: first 5,000 of 56,800 characters`), `abstract` (abstract, README summary, landing-page description or a forge or registry API record only), `snippet` (only a verbatim search-result snippet, or an item from a search API's result list) or `blocked` (no usable content: login wall, paywall, bot challenge, timeout, error page, placeholder or sign-up-only page). |
| `claim_extracted` | see rules | The claims taken from this source, numbered `[1] … [2] …`, each a short, self-contained statement of what the source says, with its unit and as-of date for anything that changes (stars, price, version, citation count). Empty when `access_level` is `blocked`. |
| `relevance_to_scope` | yes | One sentence on why the row matters to the scope, or `out of scope: <reason>` for a source kept so it is not re-examined. |
| `confidence` | yes | `high`, `medium`, `low` or `unverified`; rules below. |
| `locator_or_excerpt` | see rules | One entry per claim, numbered to match: `[1] <locator>: "<verbatim excerpt>"`, entries separated by `; `: exactly one quoted excerpt per claim, and each claim states one checkable fact; a claim that needs two quotes is two claims. A locator is a page, section, table, line range, heading, API field or timestamp; an excerpt is a short verbatim quotation of at most 25 words, with nothing after the closing quote. For a table, quote one cell value and give the row, column and page (printed or file numbering, said in `notes`) as the locator. For an API field, the locator is the field name and the quoted value is the value returned. Empty when `access_level` is `blocked`. |
| `license_or_usage` | no | Reuse terms the source itself states: the SPDX identifier for code (as reported by the repository or registry), the license of a paper, or a short note such as `all rights reserved` or `terms restrict scraping`. Blank when unstated; never inferred from the domain. |
| `notes` | no | Everything else: alternate URLs (`alt:`), version read, what was read of a `partial` row (`read: ...`), route used (`via mirror`, `via archive snapshot`, `via aggregator: <name>`, `tool-summarized`), superseded-by, conflicts with other rows (`conflicts-with: S004[2]`), re-retrieval history. A `blocked` row's notes read `blocked: <reason>; tried: <route> + <route>`, with the reason one of `bot-challenge`, `timeout`, `login`, `paywall`, `http-403`, `http-404`, `empty-page`, and at least two routes: the route first tried and one alternate (a plain GET with a timeout, the docs or raw source, a dated archive snapshot, an open copy of a paper). Add what the attempts returned after a full stop. |

## Canonical URL rules

Pick the identity with rules 1-5, stopping at the first that fits; then always apply rule 6 to the result, so a source-declared canonical or a final URL never keeps a trailing slash, fragment, default port or tracking parameter (`https://example.com/`, `https://example.com` and `https://EXAMPLE.com` are all `https://example.com`).

1. Use the source's own declared canonical (a `rel=canonical` link, the final URL after redirects, or the identifier the registry returns) when it was observed.
2. arXiv: `https://arxiv.org/abs/<id>` without the version suffix; `/pdf/` and `/html/` forms collapse into it. Record the version read in `notes`.
3. DOI: `https://doi.org/<doi>` in lower case.
4. GitHub repository: `https://github.com/<owner>/<repo>` with the owner and repo spelling the API reports; file, issue and release URLs keep their path under that base.
5. Posts on X: `https://x.com/<user>/status/<id>`; `twitter.com` and mirror hosts (`fxtwitter.com`, `api.fxtwitter.com`) collapse into it. Record the mirror in `notes`.
6. Normalization, for every canonical: lower-case scheme and host, drop the fragment (keep it as locator), the default port, the trailing slash (also on a bare host), and tracking parameters (`utm_*`, `fbclid`, `gclid`, `mc_cid`, `mc_eid`, `ref`, `ref_src`). Keep parameters that select content.

Two rows in one file must not share a `canonical_url`. A preprint and its published version are one work: keep one row for the version actually read and list the other as `alt:` in `notes`; use a second row only when the two differ in the claims relied on.

## Row rules

- **A row needs a pointer.** Create a row only for a source that a search result, citation, page or the user pointed to, or that was opened. A URL you guessed that returns 404, an error or an index page is a dead end for `notes/queries.md`, not a `blocked` row. Candidates seen but not opened go to `notes/leads.md`, with no claims.
- **One claim, one row.** Every claim, number, date, price or count in a `summary.md` cites a ledger id and claim number, such as `S003[2]`. A statement without a row is not written.
- **Blocked means unverified.** A source is `blocked` only when no usable content came back by any route tried; a page that returns some real content with placeholders around it is `partial` or `abstract`. For `access_level` = `blocked`: `claim_extracted` and `locator_or_excerpt` stay empty, `confidence` is `unverified`, and `notes` says what was attempted and what blocked it. Anything learned from the title or search metadata alone belongs in `notes`, labelled as such, never in `claim_extracted`.
- **Snippet rows are weak.** `snippet` is a verbatim result snippet only and caps `confidence` at `low`; a snippet row is optional, and a weak candidate can stay in `notes/leads.md`. `abstract` caps it at `medium` for claims stated in the abstract and allows no claims about content the abstract does not state. `partial` caps it at `medium`. A `GET` of a forge or registry record is not a snippet: it is primary for its own fields, `abstract` alone, and says nothing about what a project does. A list item returned by a search API is a snippet until the record itself is fetched; with `GET /repos` and the README head read it is `partial`. One claim quotes one API field.
- **Model-written search or fetch text is a lead, not evidence.** When a search tool returns synthesized prose instead of result snippets, only its titles and URLs are usable, as leads. Its claims never enter `claim_extracted`, not even as `snippet`; log in `notes/queries.md` that the prose was ignored. A fetch tool that returns a summary of a page it opened gets `tool-summarized` and `medium` at most.
- **Confidence.** `high`: primary source read in full and the claim is stated or visible in it; a forge or registry API record is the primary source for its own fields (counts, dates, license, archived) but is an `abstract` or `partial` row, so `medium` at most. `medium`: primary source read only in part (`partial`, `abstract`), secondary reporting of a primary, aggregator metadata where the publisher page was not read, or a claim that needs light interpretation. `low`: snippet, vendor marketing with no supporting detail, a single weak source, or a source whose date or authorship is unclear. `unverified`: blocked, and only blocked. An industry body, advocacy group or trade article restating another party's study is secondary: `medium` at most, with the study named in `notes`, and `high` only on a row for the study itself. A vendor help page documenting behavior is a primary source for that behavior; a marketing feature list is `medium`; outcome statistics with no stated method are `low`. Confidence is per row and follows its weakest claim; a repository row that combines API fields with a README head is `medium` and does not need splitting.
- **Time-sensitive values** (stars, last commit, price, version, citation count, availability) carry their as-of date in the claim, and the database that produced them. Different databases give different citation counts; do not mix them.
- **Excerpts are verbatim.** A verbatim check compares excerpt and retrieved text after three normalizations only: collapse whitespace and line breaks, treat curly and straight quotes and the dash variants as equal, and drop Markdown link and emphasis syntax (a link keeps only its link text). Quote a link-free substring where that is easier; use `...` for words omitted inside one excerpt. If the retrieval tool paraphrased or summarized the page instead of returning its text, do not present its output as an excerpt; mark `tool-summarized` in `notes` and cap `confidence` at `medium`.
- **Append-only history.** Rows are not deleted. A wrong or superseded row stays, with `notes` naming the correction; changed claims on re-retrieval update the row and record the previous value in `notes`.

## Coverage

Coverage answers "how many sources per type were actually read", and only this table defines it. Rows whose `relevance_to_scope` starts `out of scope` and rows of type `other` are not counted. Per `source_type`, count the remaining rows by `access_level`:

| access_level | counts toward the per-type target |
|---|---|
| `full`, `partial`, `abstract` | yes |
| `snippet`, `blocked` | no (leads only) |

`summary.md` carries the table, one row per requested type, columns in this order, with the target from the run (default 5 per type); `met` is `yes` when `counted` is at least `target`. `independent` is how many of the counted rows come from a source that is not authored, sold or sponsored by the subject of the question (vendor, employer, funder) and not labelled sponsored or promotional; the host judges it, and tags such rows `vendor-authored`, `sponsored` or `own-subject` in `notes`. Guidance: a publisher's own report about its own product, services or results is not independent; a standards body's own standard, when the question is about that standard, is `own-subject`; a law or engineering firm's paper is independent unless it sells the product it describes; a firm's research report about a market it does not sell into is independent, while its marketing page for that report is `vendor-authored`:

```
| Type | full | partial | abstract | snippet | blocked | counted | independent | target | met |
```

The checker recomputes every cell except `independent` from the ledger; it requires `independent` to be at most `counted`, and at most the counted rows not tagged `vendor-authored`, `sponsored` or `own-subject`. It fails on a mismatch or on prose that calls an unmet type's target met. A type that is met with `independent` 0 is written "met, vendor-only" in the summary's prose, and the checker looks for that phrase beside the type name. A shortfall is reported in the summary, never rounded up. Rows read only through an API record count as `abstract` at most, which is why `counted` can overstate depth: say so in the summary when it does.

## Summary sections

`summary.md` has these `##` sections: `Coverage`, `Supplied context` (what the brief gave, marked `per the brief`, not sourced; `None supplied.` if empty), `Facts`, `Inferences` and `Open questions`; `Conflicts`, `Ideas and questions to ask` and unverified leads are optional. The checker fails on a missing or empty required section.

## Root README index

The index at the destination root is part of the pack. Its `## Findings` section is a numbered list; each point cites at least one `<scope-slug>/S###[n]` claim and says how weak its weakest premise is. A `## Supplied context` section holds brief details (names, figures); `None supplied.` if empty. `--index README.md` makes the checker fail on an uncited finding or an unresolvable id, and on a missing Supplied context section; `--supplied-terms` flags listed terms used outside that section.

## Related files in a discovery folder

The ledger is one part of the folder layout owned by [`/as:discovery-research`](../skills/discovery-research/SKILL.md): `README.md` (index), and per scope `summary.md`, `sources.csv` and `notes/` (with `notes/queries.md`, the log of queries tried and dead ends). The query log is free-form Markdown with the columns that skill defines; it has no schema contract of its own. Its first lines hold the receipt `Pre-read: <documents with the extent read, for example (partial: lines 1-150)>, <date>; Skill revision: <short sha or plugin version>`. Logs are append-only except for privacy: a private detail in an entry is replaced in place by `[redacted]` and a `Redaction: <date>, n<k>` line is added under the first line. Under the receipt, `Budget: <n>` states the pass's allowance and a later authorized pass adds `Pass 2 budget: <n> (authorized by <who>)`; the logged attempts must not exceed the sum.

## Checker

[`tools/validators/discovery_sources.py`](../tools/validators/discovery_sources.py) is a read-only, standard-library checker for everything above that is mechanical: the exact header, UTF-8 without BOM, CRLF endings, unique `id` and normalized unique `canonical_url`, the enumerations, the confidence caps per `access_level`, claim and excerpt numbering, the 25-word limit, `blocked` notes shape, the coverage table, the required summary sections and citation resolution in `summary.md`. `--pairs` prints each claim beside its excerpt for a human pairing check, and `--text-dir` checks excerpts against retrieved text saved as `<id>.txt` or `<id>.json` and reports how many rows it could check. It reports; it never edits.
