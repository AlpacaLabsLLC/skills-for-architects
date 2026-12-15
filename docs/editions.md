# Two editions

**Arch Studio OSS is single-player. Hosted Arch Studio is for teams.** Choose the local plugin for your own practice, or the hosted service for shared delivery across a firm or multi-person studio.

## Arch Studio OSS — single-player

This repository is the free, MIT-licensed plugin for Claude Code, Codex, and Claude Desktop. Install it in each assistant you use. It runs locally in your own studio and project folders, with no Arch Studio account required: all 69 skills, 7 on-demand agents, hooks, local project records, and Rhino 9 support. Hook and agent behavior depends on the assistant and its permissions.

## Hosted Arch Studio — for teams

Get started at **[architecturestudio.ai](https://architecturestudio.ai)**. Hosted Arch Studio is a signed-in hosted MCP for firms and multi-person studios. It provides centralized team access, firm governance, and shared studio delivery, so teammates can connect their assistants without local plugin setup on every seat.

The service distributes instructions for shared team workflows; each teammate's assistant does the work with its own tools. Hosted Arch Studio is updated separately from the OSS plugin, so its skills can differ. Optional hosted modules, such as the Materials Library, can hold records accessible only to verified members of your firm.

The service cannot reach your local files. Project records stay local in both editions; only records you explicitly save to a hosted module are held by the service. See [data governance](data-governance.md) for those separate storage boundaries.

## Choose one connection

Use one or the other, not both: install the OSS plugin or connect the hosted MCP.

The Rhino skills that run helper scripts (`rhino-agent-team`, `rhino-batch-image-export`, `rhino-thinline`, `rhino-axon`, `rhino-bom`, and `rhino-model`'s requirements check) are plugin-only for now. For those workflows, every teammate in a Rhino team installs the plugin on the same release ([firm deployment](firm-deployment.md#rhino-agent-teams)).

Firms planning a pilot should read the [firm deployment guide](firm-deployment.md). For organizing skills across a team, see [Distributing Skills to Teams](https://alpa.llc/articles/distributing-skills-to-teams).

## Commercial services

For custom studio setup, your own skills, training, or advisory, email ALPA at `hello@alpa.llc`. Arch Studio OSS remains free and open source under the MIT license.
