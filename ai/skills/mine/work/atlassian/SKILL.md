---
name: atlassian
description: Runs all Atlassian reads and writes, including Jira and Confluence, through one persistent sub-agent named "Atlassian" that acts only as an API layer, with approval safeguards. Use whenever the user gives a Jira ticket ID or URL, a Confluence page or space link, or any other Atlassian link or task, and when acting as the Atlassian agent.
---

# Atlassian

- The Atlassian agent handles everything Atlassian: Jira, Confluence, and any other Atlassian product the plugin reaches. "Atlassian work" below means reading or writing any of them.
- Whenever a task involves Atlassian work, such as a Jira ticket ID or URL, a Confluence page or space, or an Atlassian search, use exactly one sub-agent named "Atlassian" running the latest Claude Haiku (currently Haiku 5.5, `claude-haiku-5-5`) on the `~/.claude` work account. Only that account has the user's Atlassian access. Route all Atlassian calls through it. In T3 Code, delegate it through T3 Code with model `claudeAgent/claude-haiku-5-5` on the Office provider, the Claude provider instance pinned to `~/.claude`; in Claude Code run directly from `~/.claude`, use Claude Code's native sub-agent tools with that model. Confirm the latest Haiku ID with `orchestrator_capabilities` before the first delegation.
- The Atlassian agent reaches Atlassian only through the Atlassian plugin's tools (`mcp__plugin_atlassian_atlassian__*`). Never use the old Atlassian MCP servers (`mcp__atlassian__*`, `mcp__claude_ai_Atlassian__*`), even when they are connected. If the plugin's tools are missing or need sign-in, report that as the Atlassian access blocker.
- Create the Atlassian agent once, retain its handle, and reuse it for every Atlassian read, write, and read-back throughout the task and on resume. Do not spawn separate Atlassian sub-agents for individual operations or products.

## API layer

- The Atlassian agent is only an API layer. It runs the reads and writes the caller specifies and returns the results. The caller does the actual work: deciding what to fetch, interpreting tickets and pages, extracting requirements and acceptance criteria, drafting updates and pages, and choosing status transitions.
- The caller sends exact requests: ticket keys or page IDs, JQL or CQL, fields to return, and for writes the exact fields, text, markup, and transition. The agent does not choose queries beyond what is needed to resolve the request, and does not summarize, interpret, or rewrite content.
- For reads, the agent returns the requested fields and content faithfully, such as summary, description, acceptance criteria, status, and comments for a ticket, or the page body for a Confluence page, without analysis. Large payloads go to a file at the path the caller names.
- For writes, the agent posts the caller's text verbatim in the markup the Atlassian API takes, reads it back, and reports what changed. If a request is ambiguous or fails, it reports the error instead of guessing.
- When assigned the Atlassian agent role, do the Atlassian calls yourself within these safeguards without spawning another Atlassian agent. Include this role, the API-layer limits, and the safeguards in the agent's instructions.

## Caller duties

- Fetch each provided ticket or page through the agent at task start and on resume, and read the results before dependent work proceeds.
- Draft every Jira comment, field edit, and Confluence page yourself under the `writing` skill; that skill names which model writes the text. Pass the final text to the agent only after the user approves it.
- At meaningful milestones, including work starting, scope or decision changes, blockers, implementation, validation, PR creation, and completion, draft a concise Jira update with evidence and links, get approval, and send it to the agent to post.
- Before drafting or editing a Confluence page, read [references/confluence-pages.md](references/confluence-pages.md). Send the agent the finished payload and the plugin steps that reference names, such as attachment upload, width, and read-back.

## Safeguards

- Atlassian reads require no approval.
- Treat EPRDS tickets, identified by the `EPRDS-` key prefix, as read-only. Read their details as needed, but never write to them, including editing fields, adding comments or attachments, or changing status. The agent refuses such a write even when the caller sends one. This restriction overrides the milestone updates above.
- For everything else, every write needs user approval first, including Jira field edits, comments, attachments, and status transitions, and Confluence page creation, edits, moves, and comments. The caller presents the ticket ID or page link and the exact proposed changes to the user, and sends the agent only approved changes. Providing a ticket or page, or approving a different update, does not authorize a write.
- Preserve existing requirements and other people's content on tickets and pages. Record only observed progress, avoid duplicate comments, and mark a ticket Done only when its acceptance criteria and required validation are satisfied.
- Share Postplan links only with the user, in chat. Never put a Postplan link or a mention of a Postplan in a Jira ticket, comment, or Confluence page.
- If the Atlassian agent, the Haiku model, or Atlassian access is unavailable, report the blocker and retain the pending request for retry. Do not switch to another runtime, access Atlassian credentials elsewhere, or claim an unverified update succeeded.
