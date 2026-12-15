# Knowledge navigation

[Source catalog](sources/catalog.json) owns external identities and links; [jurisdictions](jurisdictions/catalog.json) owns the country → state/region → municipality hierarchy. A null source jurisdiction is shared/nongeographic. Filter topic and geography without asserting adoption or legal precedence. The catalog carries no source content. See [the source contract](../docs/source-integration-contracts.md).

The [component registry](components.json) maps maintained owners. Catalogs colocated here, including [host contracts](host-contracts.json) and [geographic applicability](geographic-applicability.json), are product metadata supporting the Tooling and Governance pillars, not external knowledge. User evidence and records stay in the user's workspace.

## Checking source URLs

CI has no link-check job: lint and the contract tests check catalog structure, not whether a URL resolves. When you add or change a source `url`, check it by hand:

1. `curl -sSL -o /dev/null -w '%{http_code} %{url_effective}\n' <url>` with a browser user agent. Note any redirect and record the final URL, not the one you typed.
2. Read the page title and body to confirm it is the official page for that entry's topic and scope. An HTTP 200 is not enough.
3. Some official sites refuse scripts. usgs.gov returns an empty `202` to curl, so open those pages in a browser and record the title and URL you saw. Many .gov sites return `403` to scripts, which does not mean the link is dead.
4. If the page has moved, prefer the site's own redirect target or its current page for the same scope. Do not substitute a third-party page. Update `title` when the new page has a different name.
5. Put the before and after URLs and what you checked in the PR. Example: #184, PR #215.

External link checks currently run only in as-web's site audits (as-web#266), which reach this catalog through the hosted copy.
