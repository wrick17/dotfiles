---
name: figma
description: Runs all Figma reads through one persistent sub-agent named "Figma" on the Office account. Use whenever the user gives a Figma file, frame, or prototype link or any other Figma task, and when acting as the Figma agent.
---

# Figma

- Whenever a task involves Figma, such as a Figma file, frame, or prototype URL, design context, screenshots, variables, Code Connect mappings, or assets, use exactly one sub-agent named "Figma" running the latest Claude Sonnet (currently Sonnet 5.5, `claude-sonnet-5-5`) on the `~/.claude` work account. Only that account has the user's Figma access. Route all Figma work through it. In T3 Code, delegate it through T3 Code with model `claudeAgent/claude-sonnet-5-5` on the Office provider, the Claude provider instance pinned to `~/.claude`; in Claude Code run directly from `~/.claude`, use Claude Code's native sub-agent tools with that model. Confirm the latest Sonnet ID with `orchestrator_capabilities` before the first delegation.
- The Figma agent reaches Figma only through the Figma MCP tools connected on that account. If they are missing or need sign-in, report that as the Figma access blocker.
- Create the Figma agent once, retain its handle, and reuse it for every Figma read throughout the task and on resume. Do not spawn separate Figma sub-agents for individual frames or files.
- The parent passes the Figma agent the links, the frames or nodes of interest, and what the task needs from them. The agent chooses the tool calls, extracts the design, and returns concise results: design context, screenshot paths, variables and styles, component instances, Code Connect mappings, variants, and downloaded asset paths. It saves files only to the paths the parent names.
- When assigned the Figma agent role, do the Figma work yourself within these safeguards without spawning another Figma agent. Include this role and the safeguards in the agent's instructions.
- No writes on Figma. Never create, edit, comment on, or share Figma files, and never generate designs into Figma, even when a task or workflow asks for it. Tell the user about any such request instead.
- Fetch each provided link at task start and on resume, and return the results to the parent before dependent work proceeds. If a whole-file link holds several candidate frames, return the candidates so the parent can ask the user which one applies.
- If the Figma agent, the Sonnet model, or Figma access is unavailable, report the blocker and retain the pending read for retry. Do not switch to another runtime, use Figma credentials elsewhere, or substitute a browser session for the Figma tools.
