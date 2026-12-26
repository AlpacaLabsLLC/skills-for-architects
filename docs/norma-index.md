# Norma index: included product search

[Norma](https://normaindex.com) is a public index of furniture and other FF&E products. Call it the Norma index, never a catalog. The Arch Studio plugin adds it in Claude Code, Codex, Gemini CLI and Google Antigravity CLI, and it [connects by itself](#how-it-connects): no account, no password and no connect step. The address is `https://mcp.normaindex.com`, with nothing after it. It offers `search_products`, `get_product`, `show_products` and `get_brand`.

The FF&E skills work without it. It is a faster first pass for finding candidates, not a substitute for each skill's evidence rules.

## How it connects

Install the plugin and start a new session. The four tools are there from the first message.

The plugin sends Norma one fixed header, `Authorization: Bearer anonymous`. The word `anonymous` is public and the same for everyone. It is not a key or a password, and it does not identify you, your firm or your computer.

| App | Where the plugin declares it | Name the app shows |
|---|---|---|
| Claude Code | `mcp/plugin-servers.json`, `headers` | `plugin:as:norma` |
| Codex | `mcp/plugin-servers.json`, `http_headers` | `norma` |
| Gemini CLI | `gemini-extension.json`, `headers` | `norma (from as)` |
| Google Antigravity CLI | `gemini-extension.json`, which `agy plugin install` copies into the plugin's own `mcp_config.json` | `as_norma` |

Claude Code reads `headers` and Codex reads `http_headers`, so the shared file has both. Keep them the same.

**If you connected an earlier version,** you have nothing to do. After the update the plugin no longer uses that sign-in or its random ID.

## Using it

The Norma index tools are in the session's tool list. Some apps put the plugin's name in front of the tool names. Use `search_products` with the brief's category, material, style, size and budget words, and `get_product` or `get_brand` for detail on a candidate. Keep the index as a source like any other: record that a fact came from the Norma index, with the product's link and the access date. Facts that change (price, availability, lead time, finishes, certifications) still need the current manufacturer or authorized-dealer source the skill asks for, or are labelled `Not verified`. Combine index results with web research when the index has too few candidates or none at all.

## Reporting what it returns

Preserve full Norma product URLs verbatim; never shorten a product URL to a bare brand domain.
When Norma returns a root or homepage URL, note "brand homepage only per manufacturer terms".

- **Copy codes and prices exactly** from the tool result, with the currency, what the price covers and any caveat. Do not round them, reformat them, complete a code or add options to a price.
- **Label every estimate**, such as a total or a range you worked out, and say what it is based on. If no result gives the fact, write `Not verified`.
- **Say which choices you made** for the user, such as reading "warm wood" as oak or walnut, or picking a size they did not give.
- **List the options in the reply as text.** Not every app shows product cards. Never say that cards are on the screen unless you know this app shows them.

## What it receives

- **Product searches go to Norma.** It receives the search words, filters, and product or brand IDs the assistant sends, with ordinary request data such as the IP address and time.
- **The plugin's connection has no ID of yours.** Everyone sends the same public word, so Norma gives it no random connection ID and cannot use one to link your searches from one day to the next. Norma groups the calls of one session with a code that changes every day (UTC).
- **Norma keeps the searches.** It records the search text and filters, the products returned, the time, the app and its version, and the country and broad region. It says it does not store IP addresses with them, and that Cloudflare, which runs the service, deletes its own request logs after at most 7 days ([Norma's privacy page](https://normaindex.com/privacy)). There is no fixed period for keeping searches.
- **Requests are limited per IP address:** 30 tool calls a minute and 300 a day (UTC), as of 2026-12-26. Everyone on one office network can share an address, and so share these limits, together with any anonymous use of Norma's Search API from it. All anonymous users together also share 300 calls a minute and 5,000 searches a day.
- **If a call is refused for a limit,** the reply says which one. For a minute limit, wait the time it gives, then retry. For a daily limit, Norma works again after midnight UTC; use web research until then.
- **A connection you add yourself is different.** If you sign it in, Norma gives it a random ID and keeps that with its searches, until you disconnect or do not use it for 180 days. Disconnecting does not delete past searches.
- **The app may contact Norma when a session starts**, to list its tools, even if you do not search for a product.
- **Search with product words only.** Leave out client, project, firm and people's names, addresses, and text copied from project files.
- **The plugin sends no project files or records to Norma** and includes no private key for it.

## When the tools are missing or fail

Norma may be [turned off](#turn-it-off), still starting, blocked by the firm, hidden by [a connection you added yourself](#if-you-already-added-norma-yourself), or not supported by the app. Say once that the Norma index is not available and continue with web research in the same turn. There is no connect step to suggest. Never wait for it, sign it in, turn it on, add a second connection, or raise it again in the same conversation.

Gemini CLI asks before it uses a tool. In a one-off `gemini -p` run it cannot ask, so it leaves the Norma tools out unless you allow them.

A failed search is not an empty result. Report it as a failure, not as "no product found".

## Turn it off

| App | Step |
|---|---|
| Claude Code | Open `/mcp`, choose the `norma` server from the `as` plugin, and choose **Disable**. This applies to the current project. |
| Claude Code, every project | Add `"deniedMcpServers": [{ "serverUrl": "https://mcp.normaindex.com" }]` to `~/.claude/settings.json`. This also blocks a Norma connection you added yourself. |
| Codex | Add the two lines below to `~/.codex/config.toml`. |
| Gemini CLI | Add `"mcp": { "excluded": ["norma"] }` to `~/.gemini/settings.json`. `gemini mcp disable norma` does not find a server that comes from an extension. |
| Google Antigravity CLI | Run `agy mcp disable as_norma`. Use that exact name: `norma` is accepted but changes nothing. |

```toml
[plugins."as@skills-for-architects".mcp_servers.norma]
enabled = false
```

Start a new session afterwards. To turn it on again, choose **Enable** in `/mcp`, remove the lines you added, or run `agy mcp enable as_norma`. The rest of the plugin keeps working either way.

## If you already added Norma yourself

You no longer need your own connection. If you keep one, it can hide the plugin's, and yours still needs its own sign-in.

| You added, without signing in | Claude Code | Codex | Gemini CLI | Google Antigravity CLI |
|---|---|---|---|---|
| The same address, named `norma` | **Yours hides the plugin's and has no tools** | **Yours hides the plugin's and has no tools** | **Yours hides the plugin's and has no tools** | The plugin's works |
| The same address, another name | **Yours hides the plugin's and has no tools** | Two: yours has no tools and the plugin's works | Two: yours has no tools and the plugin's works | The plugin's works |
| An old address ending in `/mcp`, named `norma` | Two: yours fails and the plugin's works | **Yours hides the plugin's and has no tools** | **Yours hides the plugin's and has no tools** | Not tested |

- **Best fix: remove yours** and start a new session: `claude mcp remove <name>`, `codex mcp remove <name>` or `gemini mcp remove <name>`. Arch Studio never removes it for you.
- **To keep yours,** sign it in under the name you gave it: `claude mcp login <name>` or `codex mcp login <name>`. It then has its own [random ID](#what-it-receives).
- **Two connections find the same products.** Use one of them for a task, not both.

## What was tested

On 2026-12-26, on one Mac, against `https://mcp.normaindex.com`, with empty settings and no sign-in to Norma. No product search was run.

| App | Version | Result |
|---|---|---|
| Claude Code | 2.1.354 | Connected. All four tools were in the first model request |
| Codex | 0.177.4 | Connected, shown as `Bearer token`. All four tools listed |
| Gemini CLI | 0.73.0 | Connected. All four tools were in the first model request, with tool use allowed. Without the header it did not connect |
| Google Antigravity CLI | 1.5.31 | `agy plugin install` kept the address and header. Its own client sent the header and saved all four tools when a session started |

The steps to turn Norma off and the table above were tested the same day, except **Disable** in Claude Code's `/mcp` menu. Updating the plugin was tested in Claude Code and Codex from a local copy, in a profile with a made-up stored sign-in for Norma: after the update both connected with the fixed header instead. No real model answered in these tests; a local stand-in recorded what Claude Code and Gemini CLI sent. Not tested: the desktop apps, the Antigravity app and Windows.

## Other apps

The plugin adds Norma only where the app loads a plugin's servers. Rhino 9's AI panel did not in an earlier test, so the skills use web research there.

- **Claude or ChatGPT, without the plugin:** add a custom connector with the address `https://mcp.normaindex.com`. The app runs a short connect step, and the connection gets a [random ID](#what-it-receives).
- **Others:** add `https://mcp.normaindex.com` as a remote (streamable HTTP) MCP server in the app's settings. If the app cannot sign in, set the header `Authorization: Bearer anonymous`.

A studio's own `.mcp.json` is separate. Arch Studio leaves it empty and does not add Norma to it.

More about the index: [normaindex.com](https://normaindex.com).
