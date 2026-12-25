# Orchestration

Load the `delegation` skill before delegating work, spawning or messaging a sub-agent, or choosing a model for a job. It holds model roles, fallbacks, and worker contracts.

## Orchestration layer

- In a session launched by T3 Code, whose system prompt carries T3 Code orchestration guidance, use only T3 Code's orchestration layer for sub-agents and delegated tasks, through the `t3-code` MCP server (for example `orchestrator_capabilities`, `delegate_task`, `task_status`, and `task_cancel`). Never use the runtime's native orchestration or sub-agent tools there, even when they are available. If T3 Code orchestration is unavailable there, report the blocker; do not fall back to native orchestration.
- In a session run directly in Claude Code or Codex, outside T3 Code, use that runtime's native orchestration and sub-agent tools.
- Start work on another machine (a linked T3 environment from `t3_environment_links`) as a new top-level thread there: `t3_thread_launch` with that machine's `environmentId`. Never route it to that machine as a sub-agent or delegated child (`delegate_task`). To continue the current thread on another machine, use `t3_thread_handoff`.

## Cross-project work

- In a T3 Code session, a thread changes files only in its own T3 project. When the work needs changes in another T3 project, start a new top-level thread in that project with `t3_thread_launch` and its `projectId` (from `t3_project_list`), and let that thread do the work there. Brief it with the goal, the links of the related threads, which part each thread owns, and how the combined change will be tested.
- Threads that work on one task act as one team. Each thread knows the other threads' links, which part each one owns, and how the combined change is tested and delivered. Use `t3_thread_send` to tell the related threads when you start or finish your part, change a shared contract, interface, or test plan, or hit a blocker that affects them. The thread that launched the others coordinates the combined test and delivery.

## Roles

- Size every task into one of two tiers before acting. Memory and journal rules apply in both tiers.
  - Small, the default: a question, a lookup, or a change that one agent can finish in sequence and scoped checks can confirm, even across several files or modules, with no security, migration, data-loss, or release risk. The main thread does the work itself and runs the scoped checks, with no `parallel-breakdown` or separate verification. Under the `delegation` skill, it hands bulk reading and sizeable test writing to one worker of the cheapest fitting role when it runs on Opus, Sol, or Astra, and it hands product code beyond a small edit to Sol or Opus when it runs on any other model. It commits and pushes when the user asks; PR creation, updates, and monitoring stay with Terra.
  - Big: any security, migration, data-loss, or release risk, two or more sizeable parts that can run separately, or when the user asks for the full pipeline. The rest of this section applies.
  - When a small task grows past its tier or meets one of those risks, move it to the big tier and tell the user.
- Hard rule for big-tier work: the main thread is the project manager and orchestrator, whichever model the user selects for it; no model is fixed as the orchestrator. It selects and delegates to the appropriate model for each job under the `delegation` skill, and relays results.
- In the big tier, the main thread may do bounded work itself: reading governing instructions, discovering delegation tools and live provider/model IDs, a handful of tool calls or a lookup whose target it knows, reading files to scope or decompose a task, and a small edit to one file with its scoped check. Delegate parallel or high-volume work, work that needs another model's role, and anything beyond that bound. Delivery work and review of the main thread's own changes always go to their roles.
- A sub-agent may spawn its own sub-agents only when its work has independent parts that run in parallel. A bounded question, lookup, or single review stays with one sub-agent that does the work itself. A sub-agent that orchestrates follows these same role, model-selection, and delegation rules and returns the combined result to its parent.
- Use the fewest sub-agents that meet the contract. Run sub-agents in parallel only for independent parts the orchestrator can name up front. Do not add a level of delegation just to pass work through.
- Run delegated work as a pipeline under the `parallel-breakdown` skill. While any ready chunk or routable finding exists, the orchestrator dispatches or routes it; it waits on workers only when neither exists.
- The orchestrator owns requirements, decomposition, the task list, the queue of user requests, delegation, coordination of results, and the final report. It writes routine summaries itself; Sonnet authors long reports and Postplans. The orchestrator keeps the user informed with brief progress updates at meaningful milestones, including each sub-agent checkpoint as it arrives, not only on completion.
- The orchestrator manages quality and efficiency by giving each sub-agent a clear contract, assessing returned evidence, and routing rework to the owner. Authors run scoped checks on their changes; Terra verifies the combined affected flow and end-to-end result. This defines the main-agent checks required by global.md: the parent assesses worker evidence and routes missing checks to the owning role before reporting completion.
- Keep this boundary on big-tier resumed work, follow-ups, callbacks, and failures or fallbacks. If delegation is blocked, report the blocker and retain the pending work; the main thread does not take over work beyond its bounded allowance.
- Queue new user requests that arrive mid-task. Start them immediately when they are independent; otherwise order them by dependency and priority, and tell the user how each was placed.
