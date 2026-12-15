# /as:zoning-analysis-nyc

Analyze a selected NYC lot using original publisher datasets, maps and the applicable Zoning Resolution. The [source manifest](../../corpus/sources/catalog.json) guides retrieval; the repository carries no zoning rulebook or numerical control tables.

## Install

```bash
claude plugin marketplace add AlpacaLabsLLC/skills-for-architects
claude plugin install as@skills-for-architects
```

## Use

Invoke `/as:zoning-analysis-nyc` with an address, BBL or BIN and the requested analysis. The skill resolves material date/use/scope, retrieves original sources, verifies their applicability and calculates only from established rules and site inputs. Missing access, version evidence or geometry is reported explicitly.

When the analysis has the lot geometry and height or setback controls, it ends by offering an interactive 3D view of the envelope: an artifact in Claude, an HTML file elsewhere. This replaces `/as:zoning-envelope`, which still works for now. See the [3D envelope view](references/envelope-view.md).
