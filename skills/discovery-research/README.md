# Discovery Research

Turn a research scope into a discovery folder you can audit: papers, open-source projects, apps and articles, with a summary per scope and a ledger that ties every claim to a source.

## What you give it

A question or topic, and a destination folder you choose. Optional: source types, a time window, a query budget, supplied documents. It works from what you give it and asks only for a missing destination.

## What you get

```
<destination>/
  README.md                index of scopes, defaults, stop reasons, shared sources
  <scope-slug>/
    summary.md             facts, inferences and open questions, each cited
    sources.csv            provenance ledger (fixed 15-column header)
    notes/queries.md       every attempt, by source type, and every dead end
    notes/leads.md         candidates seen but not read
```

- **Every claim has a row.** Summaries cite `S003[2]`: ledger row 3, claim 2. A number or claim with no row is not written.
- **Fact, inference and open question are kept apart.** Inferences name their premises.
- **Blocked or paywalled sources are marked unverified.** They are listed as leads and never summarized from memory.
- **Bounded.** A per-scope attempt budget (default 60: one network request is one attempt) and a stop condition; stopping with open questions is normal and reported.
- **Checked.** A read-only script (`tools/validators/discovery_sources.py`, Python standard library) validates the ledger and resolves every citation in the summary.
- **Duplicates collapse** by canonical URL.
- **Private by default.** It writes only to the folder you name, uses public sources and your supplied documents, and sends or publishes nothing.

Ledger fields, coverage rule and summary sections: [`schema/discovery-sources.md`](../../schema/discovery-sources.md) (repo root `schema/`, not in this folder); checker: [`tools/validators/discovery_sources.py`](../../tools/validators/discovery_sources.py). Worked example with synthetic data: [examples/synthetic-room-acoustics](examples/synthetic-room-acoustics/README.md).

## Usage

```
/as:discovery-research
```

Then describe the scope, for example:

```
Survey open-source and commercial tools for early-stage daylight estimation.
Papers, GitHub projects, apps and articles from the last three years.
Put the folder in the research folder I'm pointing at. Budget: 40 attempts.
```

## Works with

| Tool | How |
|------|-----|
| `/as:product-research` | Hand over when the question becomes "which FF&E product" |
| `/as:epd-research` | Hand over when it becomes "which EPD" |
| `/as:receive` | Register a finished report in a project, on request |

## Hosts

It names no specific search or fetch tool: it uses what the host has. A shell or fetch tool that can read JSON APIs adds routes (GitHub, OpenAlex, arXiv, Semantic Scholar, and the fxtwitter mirror for login-walled X posts); without one, it relies on search and page fetch and logs the limit. Public APIs may be rate limited; that is logged as a dead end, not worked around with keys. Text a search tool wrote itself is used only for titles and links.

## License

MIT
