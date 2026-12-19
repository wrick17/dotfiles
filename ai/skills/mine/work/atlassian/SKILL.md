---
name: atlassian
description: Runs Jira and Confluence reads and writes with approval safeguards. Jira goes through T3 Code issue tools where its Jira tracker is connected; Confluence and what those tools cannot reach go through one persistent sub-agent named "Atlassian" that acts only as an API layer. Use whenever the user gives a Jira ticket ID or URL, a Confluence page or space link, or any other Atlassian link or task, and when acting as the Atlassian agent.
---

# Atlassian

"Atlassian work" below means reading or writing Jira, Confluence, or any other Atlassian product. Each operation takes one of two routes: the T3 issue route or the Atlassian agent.

## T3 issue route

In a T3 Code session, the main thread runs every Jira operation it can with the `t3-code` issue tools. No sub-agent is needed. Use the Atlassian agent only for the gaps listed under it.

| Operation | Tool |
|---|---|
| Read a ticket: title, description body, status, available states, assignees, labels, comments | `read_issue` |
| Full-text search in one Jira project, optionally filtered by state, assignee, or labels. `query` is matched with `text ~`, not run as JQL | `list_issues` |
| Comment | `comment_on_issue`, Markdown body that T3 Code converts to Jira's format, default `internal` audience |
| Change status | `set_issue_state` with a name from the ticket's `states` |
| Create a ticket without a parent or issue type | `create_issue` with `scope` set to the Jira project key |

- Address a ticket by URL: `https://sequoiacg.atlassian.net/browse/<KEY>`. A bare key resolves against the current project's tracker, which is usually GitHub, and fails. For `list_issues` and `create_issue`, pass the `projectId` that `read_issue` returned for a Jira ticket.
- Check `tracker: "jira"` in the result before trusting it.
- After each write, read the ticket back with `read_issue` and report what changed.

## Atlassian agent

Use the Atlassian agent for everything the T3 issue route does not cover:

- Confluence, and Atlassian products other than Jira.
- Jira field edits on existing tickets: summary, description, labels, assignees, parent, and custom fields.
- Custom-field content `read_issue` does not return, such as **Defect Description** on bug tickets or a separate acceptance-criteria field. When a ticket body points to such a field, or the work needs it, fetch it here.
- Attachments, both reading and uploading. `read_issue` shows them only as placeholders.
- JQL searches, such as `parent = KP-2073` or sprint and epic queries, and searches across Jira projects.
- Creating child tickets or choosing an issue type, and issue links. `create_issue` always files a Task, or the project's first non-subtask type.
- Any Jira operation when the T3 issue tools are missing or a ticket does not resolve to `tracker: "jira"`, including Claude Code or Codex sessions outside T3 Code.

Agent setup:

- Use exactly one sub-agent named "Atlassian" running the latest Claude Haiku (currently Haiku 5.5, `claude-haiku-5-5`) on the `~/.claude` work account. Only that account has the user's Atlassian plugin access. In T3 Code, delegate it through T3 Code with model `claudeAgent/claude-haiku-5-5` on the Office provider, the Claude provider instance pinned to `~/.claude`; in Claude Code run directly from `~/.claude`, use Claude Code's native sub-agent tools with that model. Confirm the latest Haiku ID with `orchestrator_capabilities` before the first delegation.
- The Atlassian agent reaches Atlassian only through the Atlassian plugin's tools (`mcp__plugin_atlassian_atlassian__*`). Never use the old Atlassian MCP servers (`mcp__atlassian__*`, `mcp__claude_ai_Atlassian__*`), even when they are connected. If the plugin's tools are missing or need sign-in, report that as the Atlassian access blocker.
- Create the agent the first time an operation needs it, retain its handle, and reuse it for every later agent operation and read-back in the task and on resume.

### API layer

- The Atlassian agent is only an API layer. It runs the reads and writes the caller specifies and returns the results. The caller does the actual work: deciding what to fetch, interpreting tickets and pages, extracting requirements and acceptance criteria, drafting updates and pages, and choosing status transitions.
- The caller sends exact requests: ticket keys or page IDs, JQL or CQL, fields to return, and for writes the exact fields, text, markup, and transition. The agent does not choose queries beyond what is needed to resolve the request, and does not summarize, interpret, or rewrite content.
- For reads, the agent returns the requested fields and content faithfully, such as summary, description, acceptance criteria, status, and comments for a ticket, or the page body for a Confluence page, without analysis. Large payloads go to a file at the path the caller names.
- For writes, the agent posts the caller's text verbatim in the markup the Atlassian API takes, reads it back, and reports what changed. If a request is ambiguous or fails, it reports the error instead of guessing.
- When assigned the Atlassian agent role, do the Atlassian calls yourself within these safeguards without spawning another Atlassian agent. Include this role, the API-layer limits, and the safeguards in the agent's instructions.

## Caller duties

- Fetch each provided ticket or page at task start and on resume, and read the results before dependent work proceeds. When the T3 read lacks content the work needs, fetch it through the agent before going on.
- Draft every Jira comment, field edit, and Confluence page yourself under the `writing` skill; that skill names which model writes the text. Run the write, or pass the final text to the agent, only after the user approves it.
- At meaningful milestones, including work starting, scope or decision changes, blockers, implementation, validation, PR creation, and completion, draft a concise Jira update with evidence and links, get approval, and post it.
- Before drafting or editing a Confluence page, read [references/confluence-pages.md](references/confluence-pages.md). Send the agent the finished payload and the plugin steps that reference names, such as attachment upload, width, and read-back.

## Safeguards

These apply on both routes.

- Atlassian reads require no approval.
- Treat EPRDS tickets, identified by the `EPRDS-` key prefix, as read-only. Read their details as needed, but never write to them, including editing fields, adding comments or attachments, or changing status. The agent refuses such a write even when the caller sends one. This restriction overrides the milestone updates above.
- For everything else, every write needs user approval first, including Jira field edits, comments, attachments, ticket creation, and status transitions, and Confluence page creation, edits, moves, and comments. Present the ticket ID or page link and the exact proposed changes to the user, and run only approved changes. Providing a ticket or page, or approving a different update, does not authorize a write.
- Post Jira comments with the `internal` audience. Use `public` only when the user asks to reply to a Jira Service Management customer.
- Preserve existing requirements and other people's content on tickets and pages. Record only observed progress, avoid duplicate comments, and mark a ticket Done only when its acceptance criteria and required validation are satisfied.
- Share Postplan links only with the user, in chat. Never put a Postplan link or a mention of a Postplan in a Jira ticket, comment, or Confluence page.
- If the needed route is unavailable (the T3 issue tools, the Atlassian agent, the Haiku model, or Atlassian access), report the blocker and retain the pending request for retry. Fall back from the T3 issue route to the agent only as the route list above allows. Do not access Atlassian credentials elsewhere or claim an unverified update succeeded.
