# Privacy and data handling

With the open-source plugin, your studio and project records stay in the folder you choose. Arch Studio OSS is the only public self-serve edition today. The optional Norma product index, legacy Hosted MCP preview, and invitation-only Arch Studio for Firms pilot have separate data practices, explained below.

## Local open-source plugin

The open-source plugin does not upload studio, project or module records to Arch Studio. Your records stay on your machine or in your chosen local, network or synchronized folder. Installing the plugin does not give Arch Studio access to your files.

Your AI assistant reads and writes files through its own tools and permissions. Prompts and files you send to your chosen AI host follow that provider's terms and account settings. If you use a third-party sync folder, that provider's storage and sharing terms apply too.

## Norma product index

The plugin includes the [Norma index](norma-index.md) at `https://mcp.normaindex.com` in Claude Code, Codex, Gemini CLI and Google Antigravity CLI. It [connects by itself](norma-index.md#how-it-connects), with no account or password. Using it is optional; the skills also work with web research.

Product searches go to Norma. It receives search terms, filters, and product or brand IDs, plus standard request metadata such as IP address and time. Your app may also contact Norma at session startup to list its tools. The plugin sends no project files or records to Norma. Keep client names, addresses and other confidential details out of product searches.

The plugin identifies itself to Norma with the fixed public word `anonymous`, the same for every user. Norma therefore assigns it no random connection ID, and the connection is not linked to your name, email or assistant account. It groups the calls of one session with a code that changes every day, and limits requests per IP address. It keeps the search text and filters, the products returned, the time, the app and its version, and the country and broad region. Search records have no fixed retention period. See [Norma's privacy terms](https://normaindex.com/privacy) for retention and removal requests, and [how to turn Norma off](norma-index.md#turn-it-off) for the settings in each app.

If you add your own Norma connection and sign it in, that connection does get a random ID, and Norma keeps its searches under that ID. The ID lasts until you disconnect or stop using it for 180 days; disconnecting does not delete past searches. The same applies to searches made through the plugin before it stopped using a sign-in.

## Update checks and anonymous usage ping

Background update checking is available only on Claude Code, and update checking is on by default. The plugin checks `version.alpa.llc` at most once every 24 hours and can notify you when a newer version is available. No project content is sent. To turn update checking off, set `AS_UPDATE_CHECK_DISABLED=1` or run `/as:studio updates disable`.

The same daily request carries an anonymous usage ping, on by default: a random install ID created once and stored locally, plus the plugin version. The ID is not derived from your identity or machine. The ping includes no names, accounts, firm details, file paths, project content or user text. Set `AS_TELEMETRY_DISABLED=1` to turn the ping off. Cloudflare processes standard request metadata, including IP addresses, request headers and timestamps. Update checks and pings fail silently if unavailable; turn both off to stop this background request entirely.

The Codex package does not install that lifecycle hook. Its update commands report that background checking is unavailable; they do not write an enablement marker or cache and do not contact the endpoint.

The Gemini CLI extension also installs no Arch Studio lifecycle hook: no automatic project check, daily update request or usage ping. Claude Code hooks are explicitly registered from `hooks/claude-hooks.json`, outside Gemini’s automatic `hooks/hooks.json` discovery path. Gemini’s own provider telemetry and data controls are separate.

Google Antigravity CLI 1.5.31 likewise imports no Arch Studio lifecycle hooks: no automatic project check, daily update request, or usage ping. Antigravity's own provider telemetry and data controls are separate.

## Other network activity and connectors

Research skills fetch public sources needed for the research you request. Package installation may download dependencies from their distribution sources; it does not send project documents.

The studio-feedback skill prepares report fields locally and shows you a prefilled GitHub URL to review. It does not submit an issue automatically. Opening the URL immediately sends its displayed query parameters to GitHub, even before you submit the issue.

A new studio's `.mcp.json` starts with an empty `mcpServers` object and stays empty until you add your own MCP connections. Norma belongs to the plugin and is never written to the studio's `.mcp.json`. You choose any additional providers and manage their authentication, access and sharing settings under their own terms.

## Hosted Arch Studio

Arch Studio for Firms is a separate, signed-in team service in invitation-only private pilot, hosted by ALPA or Self-Hosted (BYOC) under a commercial enterprise agreement. Contact `hello@alpa.llc`; there is no public self-serve Cloud signup at `architecturestudio.ai`. Individual users should install the free MIT OSS plugin, and existing legacy Hosted MCP preview users should migrate to OSS. The preview is not a paid team tier.

The **legacy Hosted MCP preview** stores module records only when your firm requests a save to a hosted module. Those records are isolated by firm and accessible only to verified firm members. Connecting the hosted MCP does not upload existing local records or give it access to browse your folders.

Module records remain while your firm's account exists, including when a module is turned off. Your firm has the right to request deletion and a full, portable export. Deletion does not instantly remove recovery history or cached responses. Stored module records are used only for the operations your firm requests, never for model training, general product improvement, corpus building or cross-firm analysis. A failed hosted save is reported rather than silently redirected to a local file or another store.

<a id="arch-studio-cloud-managed-single-tenant"></a>

### Arch Studio for Firms (Private Pilot - Hosted)

The hosted option for **Arch Studio for Firms** is an invitation-only private pilot of a dedicated, single-tenant Slack + firm MCP environment managed by ALPA. Storage, integrations, and document workflows are scoped during pilot planning. Project records and artifacts saved into that managed workspace reside in the firm's single-tenant environment rather than on a local machine.

Inference credentials and provider terms are agreed for the pilot; OAuth for Slack and external tools does not provide Anthropic inference access. Anthropic's hosted document container (pre-built `docx`, `pdf`, `xlsx`, and `pptx` skills plus custom skills) and the Files API are potential provider capabilities for document workflows under evaluation, not generally available Arch Studio features. Before enabling such workflows, the firm must assess processing under its provider account and terms. The hosted document container has no outbound network access; external APIs and MCP connections would remain in the studio runtime. Files uploaded to or generated in the Files API should be deleted after output collection rather than treated as long-term storage. Zero Data Retention (ZDR) availability and eligibility depend on the provider's current feature terms and may restrict specific hosted container or Files API features.

For **Arch Studio for Firms - Self-Hosted (BYOC)** pilots, enterprise deployment planning places the studio runtime, database, private object storage, and Secret Manager inside the firm's own cloud account or VPC under a commercial enterprise agreement. Inference and document-processing data handling depend on the chosen provider endpoint. The dated [Google Cloud and Vertex AI parity](firm-deployment.md#google-cloud-and-vertex-ai-parity) comparison is planning guidance, not a shipped adapter claim.

See [Arch Studio's privacy terms](https://architecturestudio.ai/privacy) for the full hosted terms, current storage and deletion details, export requests, account data and hosted usage-data controls.

## Your approval

Skills show you proposed record changes before applying them and ask for approval when your request has not already authorized the change. They also ask before changing connectors or opening a prefilled feedback URL that sends information to GitHub. Installing the plugin or enabling a module never automatically converts existing project files or uploads them to a hosted module.
