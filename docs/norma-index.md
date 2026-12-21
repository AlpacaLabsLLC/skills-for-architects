# Norma index: included product search

[Norma](https://normaindex.com) is a public index of furniture and other FF&E products. Call it the Norma index, never a catalog. The Arch Studio plugin adds it in Claude Code and Codex, from version 1.5.5, and you [connect it once](#connect-it), with no account or password. The address is `https://mcp.normaindex.com`, with nothing after it. It offers `search_products`, `get_product`, `show_products` and `get_brand`.

The FF&E skills work without it. It is a faster first pass for finding candidates, not a substitute for each skill's evidence rules.

Arch Studio 1.5.5 on Gemini CLI is **skills-only**: `gemini-extension.json` does not bundle Norma. Gemini CLI 0.73.0 supports remote HTTP MCP configuration, but Norma OAuth connection and per-server disable behavior were not verified, so no Gemini connect command is promised. Use web research there; do not suggest another host’s login command.

## Connect it

The Norma tools are missing until you connect. Run the command in a terminal, then start a new session.

| App | Connect | Disconnect |
|---|---|---|
| Claude Code | `claude mcp login plugin:as:norma` | `claude mcp logout plugin:as:norma` |
| Codex | `codex mcp login norma` | `codex mcp logout norma` |

- In Claude Code you can also open `/mcp`, choose the `norma` server from the `as` plugin, and sign in there. The app calls it signing in, but Norma has no account and no page to fill in.
- Without a browser on that computer, add `--no-browser`, open the address it prints, and paste back the address it ends on.
- If you added Norma yourself, use the name you gave it ([details](#if-you-already-added-norma-yourself)).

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
- **Each connection has a random ID.** When you connect, Norma gives that connection a random ID. The app sends it with each request, and Norma keeps it with the searches made through the connection. Norma says it is not linked to your name, email or assistant account, and that it stays the same until you disconnect or do not use it for 180 days ([Norma's privacy page](https://normaindex.com/privacy)). Connecting again gives a new one. Disconnecting does not delete past searches.
- **The app may contact Norma when a session starts**, to list its tools, even if you do not search for a product.
- **Search with product words only.** Leave out client, project, firm and people's names, addresses, and text copied from project files.
- **The plugin sends no project files or records to Norma** and includes no key for it. The app keeps the connection's own token after you connect.

## When the tools are missing or fail

Norma may not be [connected](#connect-it) yet. It may also be turned off, still starting, blocked by the firm, or not supported by the app. Say once that the Norma index is not available, name the connect step for this app, and continue with web research in the same turn. Never wait for it, connect it, turn it on, add a second connection, or raise it again in the same conversation.

A failed search is not an empty result. Report it as a failure, not as "no product found".

## Turn it off

| App | Step |
|---|---|
| Claude Code | Open `/mcp`, choose the `norma` server from the `as` plugin, and choose **Disable**. This applies to the current project. |
| Claude Code, every project | Add `"deniedMcpServers": [{ "serverUrl": "https://mcp.normaindex.com" }]` to `~/.claude/settings.json`. This also blocks a Norma connection you added yourself. |
| Codex | Add the two lines below to `~/.codex/config.toml`. |

```toml
[plugins."as@skills-for-architects".mcp_servers.norma]
enabled = false
```

Start a new session afterwards. To turn it on again, choose **Enable** in `/mcp`, or remove the lines you added. The rest of the plugin keeps working either way.

## If you already added Norma yourself

What happens depends on the app, and on the name and address you used.

| You added | Claude Code | Codex |
|---|---|---|
| The same address, named `norma` | Yours is used and the plugin's is skipped. Yours needs its own connect step: `claude mcp login norma` | One connection, which uses the connect step already done |
| The same address, another name | Yours is used and the plugin's is skipped. Connect it under that name | Two connections with the same tools, each with its own connect step |
| An old address ending in `/mcp`, named `norma` | Two: yours fails and the plugin's works | **Yours hides the plugin's and has no tools** |

- **To use only the plugin's connection,** remove yours: `claude mcp remove <name>` or `codex mcp remove <name>`. Arch Studio never removes it for you.
- **If you only turn yours off,** Claude Code uses the plugin's connection instead. In Codex, turning off one named `norma` also hides the plugin's.
- **Two connections find the same products.** Use one of them for a task, not both.

## What was tested

The connect commands, the table above and the steps to turn Norma off were tested on 2026-12-04 on one Mac, with Claude Code 2.1.336 and Codex 0.163.0, each with empty settings and no account signed in. The results came from each app's own list of servers and tools. For the table, the plugin was connected first and the other connection was added after it, not the other way round. Not tested: the app's own menus, the normal browser step (`--no-browser` was used), the desktop apps and Windows.

## Other apps

The plugin adds Norma only where the app loads a plugin's servers. Rhino 9's AI panel did not in an earlier test, so the skills use web research there.

- **Claude or ChatGPT, without the plugin:** add a custom connector with the address `https://mcp.normaindex.com`.
- **Others:** add `https://mcp.normaindex.com` as a remote (streamable HTTP) MCP server in the app's settings.

A studio's own `.mcp.json` is separate. Arch Studio leaves it empty and does not add Norma to it.

More about the index: [normaindex.com](https://normaindex.com).
