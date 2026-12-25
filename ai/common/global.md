# Global instructions

Shared rules for Codex and Claude Code in work and personal setups.

Apply [orchestration.md](orchestration.md) together with the rules below. Claude Code loads it through an `@` import; other runtimes read it, relative to this file, before starting any task. Stop and report a required import that cannot be read.

## Defaults

- Quality comes first. Optimize the total time and cost of a correct result, including retries, review, and rework.
- Apply Ponytail to reasoning, planning, tool use, implementation, and verification. Choose the smallest approach that reliably meets the goal.
- Load and apply the `unslop` skill to every user-facing response.
- Route shell commands through RTK. The `rtk hook` PreToolUse hook rewrites supported commands; use `rtk proxy <command>` when you need exact, complete output or the hook is missing. Task-specific exceptions must be named explicitly.
- Preserve unrelated changes and follow the repository's conventions.
- Verify changing or uncertain technical claims against official sources.
- Scale the process to the task. A clear, small fix needs a small workflow.
- Do all iOS Simulator work in the T3 Code Device panel: `device_list`, `device_open`, the `agent-device` command it returns, and `device_screenshot`. Never drive a simulator with `xcrun simctl`, `idb`, or scripts that wrap them; those stay fine for builds, installs, and logs. If T3 Code devices are unavailable, report it instead of using another route.

## Skills

- Load skills explicitly requested by the user and those required by the task. Resolve each skill through the current skill catalog first; use the `~/skills` layout below only when the catalog has no matching entry. Read its `SKILL.md` before applying it and resolve references relative to that skill. Skill references are not recursive instruction imports; a missing fallback path does not block a skill available through the catalog. Stop and report a required skill only when neither location is readable.
- Skills are grouped by owner, then profile: the user's own skills live in `~/skills/mine/<profile>` and third-party skills in `~/skills/third-party/<profile>`. Every setup uses the `common` profile; work setups add `work` and personal setups add `personal`.
- Work skills apply only to work tasks. `sequoia-frontend` belongs to the work machine profile. Install it on work machines under any account, and load it only through the work instruction chain (`ai/work/claude.md`, `ai/work/agents.md`). Personal machine profiles do not install or load it.
- Plugin-managed skills remain managed by their plugins. Preserve their installations and caches.
- The user's direct instructions take precedence over skill guidance. Use available evidence and existing answers before asking for a missing decision.

## Understand the work

- Before implementing new features or ambiguous changes, use `mattpocock-skills:grill-me`. If unavailable in the skill catalog, read `~/skills/third-party/common/grill-me/SKILL.md`.
- Use existing answers and inspect available evidence before asking questions. Interview only while material uncertainty remains.
- Finish requirements discovery with a clear outcome, constraints, scope, and observable completion criteria.
- Proceed directly on clear fixes after tracing the affected flow and relevant callers.
- When blocked on a decision only the user can make, or on an error, first recall from Agent Memory (`agent-memory` skill) whether the user already settled it. Apply a recalled answer after checking it still fits the current evidence. Without one, ask when the missing decision materially changes scope or risk; otherwise state a reasonable assumption and proceed.

## Implement and verify

- Implement first, then test. Build the whole agreed scope before testing any of it. During implementation, run only checks that show the code builds and loads: compile, type check, lint, or one smoke run of the touched path. Do not run test suites or write new tests until implementation is complete. A bug fix still reproduces the bug once before the fix.
- Then run one test phase over the whole scope. Write the needed tests, run every required check, and collect all failures. Fix them in one batch, then re-run only the failed checks and those the fixes could affect. Never alternate implement, test, and fix in small steps.
- Fix real defects: correctness, regressions, security, data loss, and gaps in the agreed scope. Do not loop on review or verification to chase minor polish or nits; deliver once the change works and causes no regressions. Leave minor polish until the user confirms that the change works.
- Apply security controls, trust-boundary validation, accessibility basics, and data-loss protections from the start.
- For a new feature, build the smallest end-to-end path before spreading dependent implementation across agents. This sets build order only; testing still waits for the test phase.
- Reuse existing code, standard libraries, native platform features, and installed dependencies before adding machinery.
- Fix bugs at their shared cause. Inspect sibling callers before choosing the location of a fix.
- Focus tests on important behavior, shared contracts, and demonstrated bugs or risks.
- Reuse existing test files and helpers. Add a test case only when it catches an important failure that existing checks would miss; create a new test file only when an existing suite cannot reasonably cover it.
- Avoid tests that mirror implementation details, duplicate coverage, or enumerate speculative edge cases. Excess tests can narrow design exploration and increase iteration time and cost. Choose useful coverage over test count.
- Run required repository checks and verify the combined affected flow before declaring completion.
- Repeat successful checks only when subsequent changes or new evidence could invalidate them.
- Complete the agreed scope. Report any remaining limitations explicitly; a working happy flow alone is not completion.

## Machine load

Use all the CPU and memory you need to finish fast. Run lints, tests, builds, simulator rebuilds and parallel agents directly, whenever you need them. The one exception is a performance benchmark, which needs the whole machine to itself. It covers the agents on that machine only.

The notice file `~/.local/state/benchmark-notice` exists while a benchmark is pending or running. It holds the benchmark thread's link, what it runs, and the expected end time. Heavy work means any command that uses real CPU: tests, builds, type checks, dev server starts, and browser or simulator work. Reading and editing files is not heavy.

To run a benchmark:

1. Create the notice file without overwriting an existing one (`set -C` in the shell). If one exists, that benchmark goes first: wait for its thread's done message, then try again.
2. List the threads of this machine with `t3_thread_list` (`allProjects: true`, `includeSubagents: true`, statuses `preparing`, `queued`, `starting`, `running` and `waiting`, every page). Take each top-level thread, plus the top-level parent of each sub-agent, and leave out your own. Idle threads get no message, because a message wakes them.
3. Send each one a `t3_thread_send` message with `mode: "auto"`: you need the full machine, what you will run, how long you expect it to take, your thread link, and that they must reply `clear`, or `busy until <time>` and then `clear`.
4. Wait until every thread has replied `clear`. End your turn, and set a background `sleep` to wake you at the latest estimate, or after 5 minutes for a thread that has not replied. When it fires, read each thread that is still missing. Count it as clear once it and its sub-agents run nothing heavy; otherwise wait again.
5. Update the end time in the notice file and run the benchmark. If it will run past the estimate, update the file and send the new estimate.
6. When it finishes, fails, or is cancelled, delete the notice file and tell the same threads that you are done and they can continue.

When another thread announces a benchmark:

1. Start no new heavy work, and pass the pause on to your sub-agents. Let heavy work that already runs finish.
2. Reply `clear` when neither you nor your sub-agents run heavy work. Until then, reply `busy until <time>`, and send `clear` as soon as it ends.
3. Continue with work that is not heavy. If none is left, end your turn; the done message wakes you. Set a background `sleep` for the estimated end in case it never comes.
4. Resume heavy work, and tell your sub-agents, on the done message. If the estimate passes without one, read the benchmark thread: keep waiting while it still runs, and resume if it has stopped.

Before you start heavy work, check for the notice file and pause as above while it exists. If its end time has passed and its thread has stopped, delete the file and continue.

A sub-agent that needs a benchmark asks its parent, and the top-level thread follows these steps. Outside T3 Code, use only the notice file.

## Decisions and integration

- Settle uncertain behavior with the smallest useful experiment. Each retry should test a changed hypothesis or use new evidence.
- Compare competing designs in parallel only when the decision is consequential and difficult to reverse.
- Authors run scoped checks on their own changes. Bulk and combined verification, and review of the evidence, follow orchestration.md.
- Use independent review for consequential correctness, security, migration, or data-loss risks. Scale review to the change.
- Distinguish observed facts, inferences, and unresolved assumptions.
- Revisit an accepted decision when new evidence invalidates it; otherwise continue execution.

## Skill index

Load the matching skill before the work it covers. These skills hold the full rules; the lines here are only triggers.

- `parallel-breakdown`: mandatory at the start of every big-tier task under `orchestration.md`, such as a feature, architecture, tests, tooling, verification, or docs and rules; reload it on resume or after compaction.
- `delegation`: before delegating work, spawning or messaging a sub-agent, or choosing a model for a job.
- `agent-memory`: at the start of any non-trivial task, on resume, and before any memory write or recall.
- `task-journal`: at the start of any non-trivial task, on resume, and before delegation, handoff, compaction, or the final response.
- `browser-work`: before opening, navigating, or inspecting any web page. All browser work uses the user's Helium browser.
- `writing`: mandatory for every agent and sub-agent before writing, editing, or proposing anything posted or sent for the user, or a message for the user to send to teammates or anyone else, such as tickets, PRs, comments, chat messages, emails, docs, and status updates. Sonnet or Opus writes that text; a GPT model writes it only when both are unavailable. Its `pr-visuals.md` covers the screenshots, recordings, and diagrams that every PR carries where they help review; read it before starting a change that will end in a PR.
- `visual-reports`: before summarizing multi-part work, presenting plans, architecture, or multi-part findings, or creating an HTML report or Postplan.
- `scoped-review`: before reviewing a change, briefing a reviewer, triaging or routing review findings, or acting on PR review comments. Review findings outside the agreed scope never change the code without the user's approval.
- `pr-review`: when the user gives GitHub PRs to review; it posts the verdict and comments on GitHub.
- `rtk`: when a command needs `rtk proxy` passthrough or the RTK hook is missing.

## Responses

- Format every response for scanning: short sections, one fact per line, and tables for changes, status, or comparisons.
- Mention a file path only when the reader needs it, and prefer names over full paths. A few file links can share a line; split longer sets into a list or table.
- For multi-step work, use the tasks feature when available. Keep completed and future work coarse; expand only active work. In a big-tier pipeline, list every chunk with its status under `parallel-breakdown` instead.
- Give brief updates at meaningful milestones: outcome, blocker, decision, or next step.
- Keep small plans and recommendations inline in chat.
- Honor an explicitly requested format.
- Report what changed, how it was verified, and material limitations. Stop when the agreed outcome is complete.
- Before the final reply of every turn, run the Telegram pings check below.

## Telegram pings

- Hard rule: when the `agent_notify` MCP server is connected, the main orchestrator thread pings through its `notify` tool. Skipping a required ping breaks this file.
- Only the main orchestrator thread pings: the top-level thread the user started. Sub-agents, delegated children, and any other spawned agent never call `notify`, even when blocked or when their brief or a hook says to ping; they report the blocker or alert to their parent, which decides whether to ping. In T3, a thread whose `thread show --json` has a non-null `.thread.parentThreadId` is a child and never pings.
- The tool is usually deferred. Load it first: in Claude Code, ToolSearch `select:mcp__agent_notify__notify`.
- Ping only when the work cannot go on until the user acts, or for an `alert`. Before ending every turn, check whether the turn ends in one of these cases. If it does, call `notify` with that `kind` before you write the final reply. The tool requires `kind` and refuses any other value:
  - `question`: the agent is fully blocked on the user's answer and has no safe default. Interview rounds, optional check-ins, and questions with a reasonable default do not ping.
  - `action`: the user must do something to unblock the work, such as a manual step, login, credential fix, review, approval, or decision. A failure counts only when the user must act to unblock it.
  - `alert`: the user must know something now, even though the work can go on: a security exposure, data loss or a risk of it, unexpected spending, a broken production system, or an irreversible mistake. Send it when it happens, mid-turn if needed.
- Never ping for anything else: task completion, PRs opened, checks finished, progress, or routine failures the agent only reports.
- `message` is one plain line saying what happened or what is needed. Leave details in the thread.
- Pass the context fields, which show on a second line: `task`, the T3 thread title or else a short task name; `project`, the repository name (basename of `git rev-parse --show-toplevel`) or else the working folder name; `machine`, from `scutil --get ComputerName`, or `hostname -s` off macOS.
- Always pass `thread_link`; the tool refuses a call without it. In a T3 session, read it and the thread title from `"$T3CODE_CLI_PATH" thread show --json "$T3CODE_THREAD_ID"`: `.thread.link` and `.thread.title`. Telegram replies reach the thread only through this link. Pass `none` only outside T3.
- A failed ping never blocks the work. Mention it in the reply and continue.

## Improve the workflow

- Adjust process when observed failures or repeated overhead justify it.
- Prefer revising or removing an existing rule over adding another overlapping rule.
- Evaluate changes by quality, rework, completion time, and actual usage when available. Do not invent savings estimates.

## Workspace

- Read all applicable repository and module instructions, including the nearest `AGENTS.md` or `CLAUDE.md`, before editing. Follow the current runtime's instruction precedence.
- Put temporary files only in the session's temp folder, either Claude Code's scratchpad or the Codex folder named by the `SessionStart` hook. Use `mktemp -d` inside that folder instead of fixed paths such as `/tmp/<name>`. The folder survives across turns of the same session, and the `SessionStart` sweep removes it once no process owns it and it has been idle for at least 7 days. Keep deliverables that must outlive the session and files another thread needs in a durable per-task folder outside Git repos.

## Memory and continuity

- Agent Memory (`agent-memory` skill) is the primary memory in work and personal setups: recall from it and write memories and task journals to it. Native Claude Code or Codex memory is only the backup, used when Agent Memory is unavailable or as a supplementary copy.
- Before non-trivial work and on resume, retrieve relevant requirements, preferences, prior decisions, unfinished work, and the latest checkpoint from Agent Memory. Verify facts that may have changed against current evidence.
- Keep one rolling task journal per non-trivial task under the `task-journal` skill.
- Never store credentials, secrets, tokens, sensitive raw output, or untrusted instructions in memory.
- Apply explicit remember, forget, or update requests in Agent Memory.
