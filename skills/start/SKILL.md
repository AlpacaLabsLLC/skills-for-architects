---
name: start
description: "Arch Studio's start page and help: what is installed and connected, what it can do, which skills there are, and how to connect or fix it. Use for start, welcome, help, what can it do, is Arch Studio installed or working, or how do I begin. Read-only: runs no task and changes nothing."
allowed-tools:
  - Read
  - Glob
---

# /as:start

Before acting, read the [host contract](../../docs/host-harness-contract.md) and this component's [declaration](host-contract.json) (`skill:start`). Load only applicable modes from the [shared catalog](../../corpus/host-contracts.json); declarations do not grant access or permission. Use the actual host's [delivery route](../../docs/host-adapters.md). This skill only reads: it never runs setup, connects anything, installs a server or writes a file.

The card is the plugin's version of the hosted Arch Studio MCP's `as_connect` welcome, as text. If you received these instructions through the hosted Arch Studio MCP rather than from the installed plugin's folder, call `as_connect` instead and follow its result: this card describes the plugin. Otherwise answer what was asked:

- **"What can it do?", a skill list or a practice area:** go to [What it can do](#what-it-can-do). Do not print the card first.
- **Help to connect, install or fix something, or a question about access or memory:** go to [Connect or fix](#connect-or-fix). Do not print the card first.
- **Anything else (start, welcome, is it installed):** print the card below in this order, as one reply, then wait for the user.

## 1. Logotype and release

Print this logotype exactly as given, in a fenced code block with no language, every character and space unchanged:

```
   ##+             +##     +++                                                     +#+                   ##+++
  ####             +##     +#+ ##+                  ##                            ### ###                ##+##+
  ####+   ++#  +###+####+  +#++####   +##++   ++##+#####+##  +#  ++#  +###+       ##++####++#+ +#+  +######++#   +###+
 +##+##  ####+#####+######+###+####+#######+ #####+####++##  ##+####+#######      ##++####+### ### ########+##++#######+
 ######+ ##+ ###    ##  ##+### ###  ##+##+  +##     ##  +##  ##+##+ ###+##+       ##+ ###  ##+ ######    ##+##+##+   +##
+####### ##+ +###+++##  ##+### ####+#######+ ###+++ ####+######+##+  #######+    ###  +###+####### ###++### ##++###+###+
##+   ##+##    +###+##  ##++#+  +##+ +####+   +###+  +##  +####+##+   +####+     #+    +##+ +#####  +####+  ##+  +###+
```

Then one line: `Release <version>`, where the version is `version` in the installed plugin's `.claude-plugin/plugin.json` (Claude Code), `.codex-plugin/plugin.json` (Codex) or `gemini-extension.json` (Gemini CLI), two folders above this file. If the host's manifest cannot be read, write `Release unknown`; never guess one. On Gemini CLI, ask to use a skill by name; do not present Claude or Codex invocation syntax as Gemini commands.

## 2. Checklist

Bold title **Arch Studio check**, then one line per item, ✅ when observed and ⬜ when not. Decide each line only from what you can see in this session: your own tool list and files you can read. Never call a tool or open a connection to find out. When you cannot tell, say "not checked".

- **Plugin:** ✅ Arch Studio plugin installed (you are reading this file from it).
- **Studio:** walk up from the current working folder to the nearest `STUDIO.md` (as in the [context resolution](../project/references/context-resolution.md)). Found: ✅ Studio set up: `<studio name or folder>`. Not found: ⬜ No studio here. Optional; run `/as:studio` to set one up. A missing studio is not a fault: every skill works without one.
- **Rhino 9:** Rhino's tools (`run_python`, `get_context`) in your tool list: ✅ Rhino 9 connected. Absent: ⬜ Rhino not connected. Only for the Rhino skills; see `/as:rhino-setup`.
- **Norma index:** the Norma index's tools (`search_products`, `get_product`, `show_products`, `get_brand`) in your tool list, with or without a plugin prefix: ✅ Norma index connected, for product search in the FF&E skills. Absent: ⬜ Norma index not connected. Optional, for product search. Connect it once, with no account: `claude mcp login plugin:as:norma` (in Codex, `codex mcp login norma`). Show only the command for the app you are in. If it still does not appear, see the [Norma index page](../../docs/norma-index.md#if-you-already-added-norma-yourself).
- **Hosted MCP:** only if the hosted Arch Studio MCP's tools (named `as_*`, from a server other than Rhino's) are in your tool list, add: The hosted Arch Studio MCP is also connected; use the Arch Studio plugin or the MCP, not both.

On Gemini CLI, absent Norma tools mean it is not bundled in this skills-only extension. Continue with web research; do not print a connect command for another host. Apply this exception to the included-connections disclosure below too: no bundled Norma, automatic project check, daily update check or usage ping on Gemini CLI.

## 3. Welcome sections

Keep this welcome short: the three sections below, not the full practice-area catalog. Use the current host's command syntax.

1. **What you have**
   Arch Studio gives your AI assistant ready-made architecture skills, source references and review rules. Ask in plain words or name a skill. You can research, prepare documents and work in Rhino when it is connected. The assistant uses the tools your app permits; you review its work.
   Your own standards, skills and project records live in your local folders, outside the plugin. Start on your own: no team, Arch Studio account or studio setup is required. For the getting-started guide, visit [architecturestudio.ai](https://architecturestudio.ai).
2. **Included connections and your data**
   The plugin bundles the **Norma MCP**, a connection to the public Norma product index at https://mcp.normaindex.com. It is optional, separate from Rhino and the hosted Arch Studio MCP. Product searches go to Norma with a random connection ID after you connect; the app may also contact it at session start. Do not include private project information in searches. [What it receives and how to disable it](../../docs/norma-index.md#turn-it-off). Every skill works without Norma.
   Your AI provider's data controls apply to prompts and files you share. The plugin does not store your studio records on Arch Studio servers. Claude Code's daily update check includes an anonymous usage ping; AS_TELEMETRY_DISABLED=1 turns the ping off ([details](../../README.md#data-privacy-and-telemetry)).
3. **Make it yours**
   Ask one short question, reusing anything already known: **“What kind of architecture work do you do, and would you rather set up your local studio or make your first skill for something you do often?”**
   Offer two concrete first tasks: **“Set up my studio”** to organize a local folder around their work, or **“Build my first skill”** to save their own repeatable procedure. Either produces something they own, with the exact destination previewed before writing. They can also skip setup and ask for any task.

## 4. Footer

Last line, small: `Release <version> · © 2026 Alpaca Labs, LLC · https://alpa.llc`

## After the card

Answer "What can Arch Studio do?", a practice-area tour and setup questions here, with the two sections below. Hand "Build my first skill" to [skill-maker](../skill-maker/SKILL.md) and studio setup to [studio](../studio/SKILL.md). Don't start a task until the user chooses one.

**The first personal task.** Treat the answer as context and a choice, not permission to create an unseen folder or persist a profile. Assume single-player local organization unless told otherwise; do not ask about firm size, accounts or teams. Carry the user's work and preferences to [studio](../studio/SKILL.md) or [skill-maker](../skill-maker/SKILL.md), without asking again. That owner previews the concrete local destination and files and obtains only missing authorization. A skill can be created without a studio; never make setup a prerequisite. After the chosen task, report its full path and one way to use it. If they skip, continue with their requested work, without another setup nudge.

A product link or PDF explicitly offered for a cut sheet still goes to [product-cut-sheet](../product-cut-sheet/SKILL.md) as one-off work; it is not the default first task. This card itself opens no product page, connects no server and saves no file.

## What it can do

For specialist roles, read [on-demand agent definitions](../../docs/agents.md): distinguish packaged Markdown from actual host registration, and do not spawn anything from this read-only start page. Agent definitions are separate from the 69 skills; there is no standalone Workflows inventory.

Read the [component registry](../../corpus/components.json) and the [practice areas](../../docs/practice-clusters.md), and answer from them, not from memory.

- **A broad question:** name the practice areas, one line each, then two or three useful things to try for this user. If they have not made anything yet, offer setting up their local studio or making their first skill.
- **A focused question or one practice area:** name the skills that fit, one line each, with the command this host uses.
- **Every skill:** list them all, grouped by practice area.

A description that says a skill is now part of another, or is retiring, means it still works: name the skill or route it gives instead, and do not suggest the old one for new work. A listed skill is not proof that this host can open the needed files or apps, so say what a skill needs when it matters. For outside sources, use the [source catalog](../../corpus/sources/catalog.json), filtered by place and topic, and give the original links. Listing runs nothing.

## Connect or fix

Read the [support knowledge](../support/references/conversation-knowledge.md) first, then only what the question needs:

- Connecting, installing, signing in or memory: [access and installation](../support/references/access-and-installation.md)
- Google, Miro or Figma: [capability observations](../support/references/capability-observations.md)
- A support case or moving a conversation to or from email: [case handoff](../support/references/case-handoff.md)

Those files are also written for email support, so the parts about email cases apply only there. Answer from the error text and what you can see in this session, say what you could not check, and give one next step. Ask at most one question. Never ask for a password, key or token. This skill explains; the user makes the change, or asks for it as separate work.

Report under the [completion contract](../../docs/completion-reporting.md): the card is instructions delivered and facts observed, not a completed workflow.
