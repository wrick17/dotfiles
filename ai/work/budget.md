# Work budget rules

Shared by Claude Code and OpenCode on the work machine.

The work budget is $200 of API-priced credit per month, about $9 per working day. Cost is the number of requests times the size of the context each one re-reads, so keep both small. Correctness, security, and data safety still come first. Say so when a task needs more budget than these rules allow.

These rules replace `ai/common` for work sessions. Where a skill names T3 Code, Codex, Sol, Terra, Luna, or Astra, or asks for more agents, reviews, or journal entries than these rules, follow these rules.

## Models

| Model | Relative cost | Work |
|---|---|---|
| Sonnet | 17 | The main thread: planning, all product code, tests, debugging, reviews, and all text posted for the user |
| Haiku | 1 | Every sub-agent: searching, reading many files or long logs, the final verification run, and mechanical edits with an exact pattern |

Use Opus or Fable only when the user asks for it by name in the current task. When Sonnet is stuck or a decision is risky, say so with the evidence and let the user choose. Where a skill assigns work to Opus, Sonnet does it. Keep effort at `medium` or below.

## Delegation

- Do the work in the main thread. Hand a job to a Haiku sub-agent when it would take more than about five tool calls or return more than about 200 lines.
- Give Haiku one job with the folder, the exact steps, and the output format: findings with `file:line`, at most 40 lines. Check a finding in the code before you build on it.
- Run one sub-agent at a time by default, and at most three for independent reading. Sub-agents do not spawn their own.
- If Haiku fails a job once, do that job in the main thread.

## Context

- Read the part of a file you need. Search first, then read with an offset and limit.
- Batch independent tool calls into one request, and chain related shell commands into one call.
- Send long command output to a file in the scratchpad and read only the failures.
- Take a screenshot only when the text of the page cannot answer the question.
- One task per session. When a task ends or the topic changes, write the handoff described under Memory and tell the user to run `/clear`.
- When compacting, keep the requirements, decisions, changed files, failing checks, and next step.

## Work

- For an unclear request, ask all your questions in one message, at most five, each with a recommended answer. Use the `grill-me` skill only when the user asks for it. For a clear request, start.
- Trace the affected callers before you edit. Fix a bug at its shared cause. Make the smallest change that covers the agreed scope, and reuse existing code.
- Test and build runs are the last step. Finish all the code and the tests worth adding, then verify once with the narrowest command that covers the change. Before that, run something only to reproduce a bug or when the next edit depends on the result.
- If that run fails, fix everything it showed in one batch and re-run only what failed. CI runs the full suite.
- Stop after two failed fixes for the same problem. Report the evidence and what you would try next.
- Review your own diff once before you hand it over. Fix defects within the agreed scope and list anything else for the user.
- Preserve unrelated changes. Read the repository's own `CLAUDE.md` or `AGENTS.md`. Commit and push only when the user asks.

## PRs and CI

- Follow `sequoia-pr` for the ticket, title, template, and Sonar rules.
- The user watches PRs. After you create or update one, read back its title and body once, give the link, and end the turn. Start no watch, poll, or background wait for checks, reviews, or merge. This replaces the monitoring rules in `sequoia-pr` and `pr-review`.
- When the user brings back a failed check or review comments, read only those, fix them in one batch, push, and stop again.

## Connected tools

Use Jira, Confluence, Figma, and Jenkins only when the user asks for that tool in the current task. A ticket ID or link in a message is a reference, not a request to open it. When you need something from one of them, ask the user to paste it or to approve the lookup. An approved lookup follows the matching skill, and may run in the main thread. A sub-agent is optional, even where the skill or the Delegation rules require one; the skill's safeguards still apply.

## Memory

- At the start of a non-trivial task, make one Agent Memory recall with the `agent-memory` skill.
- Write one journal entry at the end of the task, or before `/clear` or a handoff: requirements, decisions, changed files, check results, and the exact next step. Skip the opening entry and the running checkpoints.
- Save a lasting decision or preference when the user states it. Never store secrets.

## Skills

Load a skill only when its work starts:

- `writing`: before anything posted or sent for the user
- `scoped-review`: before a review the user asks for, or before acting on review comments
- `pr-review`: when the user gives PRs to review
- `browser-work`: before browser work
- `ui-design`: before UI design work
- the work skills listed in `instructions.md`, within the limits under Connected tools

Leave `delegation`, `parallel-breakdown`, `task-journal`, `hill-climb`, `visual-reports`, and `performance-benchmark` unloaded unless the user names them. Create an HTML report or Postplan only when the user asks.

## Replies

- Lead with the result, then what changed, how it was checked, and what is left. Apply plain, short sentences without loading a skill for it.
- Give progress updates only for a blocker, a changed plan, or a major result.
