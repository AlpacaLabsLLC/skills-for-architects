# /as:zoning-envelope

**Now the last step of [`/as:zoning-analysis-nyc`](../zoning-analysis-nyc).** This command still works and will be removed in a later release.

It draws an interactive 3D view of the buildable envelope from a zoning analysis report: the lot, setbacks, volumes, height cap and parameters. The result is an artifact in Claude or an HTML file elsewhere. It draws only what the report states, and labels unverified inputs as unverified.

```
/as:zoning-envelope path/to/zoning-analysis-250-hudson-st.md
/as:zoning-envelope 250 hudson
```

How the view is made: [3D envelope view](../zoning-analysis-nyc/references/envelope-view.md).
