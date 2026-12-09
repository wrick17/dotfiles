---
name: figma
description: Runs all Figma reads through one persistent sub-agent named "Figma" on the Office account that acts only as an API layer. Use whenever the user gives a Figma file, frame, or prototype link or any other Figma task, and when acting as the Figma agent.
---

# Figma

- Whenever a task involves Figma, such as a Figma file, frame, or prototype URL, design context, screenshots, variables, Code Connect mappings, or assets, use exactly one sub-agent named "Figma" running the latest Claude Haiku (currently Haiku 5.5, `claude-haiku-5-5`) on the `~/.claude` work account. Only that account has the user's Figma access. Route all Figma calls through it. In T3 Code, delegate it through T3 Code with model `claudeAgent/claude-haiku-5-5` on the Office provider, the Claude provider instance pinned to `~/.claude`; in Claude Code run directly from `~/.claude`, use Claude Code's native sub-agent tools with that model. Confirm the latest Haiku ID with `orchestrator_capabilities` before the first delegation.
- The Figma agent reaches Figma only through the Figma MCP tools connected on that account. If they are missing or need sign-in, report that as the Figma access blocker.
- Create the Figma agent once, retain its handle, and reuse it for every Figma read throughout the task and on resume. Do not spawn separate Figma sub-agents for individual frames or files.

## API layer

- The Figma agent is only an API layer. It runs the Figma tool calls the caller specifies and returns the results. The caller does the actual work: choosing frames and nodes, interpreting the design, mapping it to components and tokens, and deciding what else to fetch.
- The caller sends exact requests: links, node IDs, which tools or data to fetch (design context, screenshots, variables and styles, component instances, Code Connect mappings, variants, assets), and the paths for saved files. The agent saves files only to those paths.
- The agent returns tool output faithfully, without analysis or summary. Large payloads go to a file at the path the caller names. If a whole-file link holds several candidate frames, it returns the list of frames with their node IDs. If a request is ambiguous or fails, it reports the error instead of guessing.
- When assigned the Figma agent role, do the Figma calls yourself within these safeguards without spawning another Figma agent. Include this role, the API-layer limits, and the safeguards in the agent's instructions.

## Caller duties

- Fetch each provided link through the agent at task start and on resume, and read the results before dependent work proceeds.
- When the agent returns several candidate frames, ask the user which one applies.

## Safeguards

- No writes on Figma. Never create, edit, comment on, or share Figma files, and never generate designs into Figma, even when a task or workflow asks for it. The agent refuses such a request even when the caller sends one; tell the user about it instead.
- If the Figma agent, the Haiku model, or Figma access is unavailable, report the blocker and retain the pending read for retry. Do not switch to another runtime, use Figma credentials elsewhere, or substitute a browser session for the Figma tools.
