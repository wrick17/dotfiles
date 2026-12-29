---
name: delegation
description: Model roles by cost (Luna, Haiku, Terra, Sonnet, Sol, Opus, Astra), escalation, review pairs, usage-limit fallbacks, and worker contracts. Use before delegating work, spawning or messaging a sub-agent, choosing a model or effort for a job, routing a correction, or handling an unavailable or usage-limited model.
---

# Delegation

Apply with the always-loaded orchestration core (`orchestration.md`), which sets the orchestration layer and the main thread's role.

## Model selection

Give each job to the cheapest role that can finish it well. Relative cost per token: Astra 2, Opus 1, Sol and Sonnet 1/2, Terra 1/4, Luna and Haiku 1/40. Within one provider, usage limits run out in about that proportion. Codex and Claude have separate limits, so check them under Provider limits before choosing a role.

**Through 3 January 2027, inclusive, read every mention of Sol in these rules as the latest Astra, at the effort Sol would have had.** This overrides the Astra line under Roles that keeps it for named cases. Work already running on Sol finishes there. All other roles and the Provider limits rules stay, so Opus still covers while Codex is `tight` or `out`. From 4 January 2027 this paragraph no longer applies and Sol has its roles back; whoever notices may delete it.

Use the latest version of each model unless the user or a task-specific rule says otherwise. Resolve identifiers from the live provider catalog instead of pinning versions.

### Roles

Only Opus and Sol write or change product code, fixes, refactors, and merge-conflict resolutions included. Terra and Sonnet write tests and do the supporting work.

- Luna: gathering and mechanical work with a clear expected output. Searches, inventories, reading many files or long logs to return facts with `file:line` evidence, collecting command output, format conversion, and running linters and formatters. Luna writes no code, makes no design or review judgments, and does no delivery.
- Haiku: connector reads under the `atlassian`, `figma`, and `jenkins` skills, and extracting or summarizing long tickets, docs, and logs. Where the catalog offers Haiku only on the Office work account, never send it personal work; Luna takes that. On a machine whose personal account offers Haiku, use it for either. Keep its prompts under 100K tokens, where the price rises.
- Terra: test writing, verification, and all delivery work.
  - Tests: test cases, fixtures, and test helpers to an agreed spec or an existing suite's pattern. When a test exposes a product bug, Terra reports it with the evidence and leaves the fix to the code's author.
  - Verification: full and cross-module test runs, automated UI testing, and checking the combined affected flow.
  - Delivery includes commits, push, and history rewrites; PR creation, updates, monitoring, babysitting, review follow-up triage, CI reruns and triage, retries, and merge; packaging, installation, release, publication, deployment, and their verification. These stay with Terra even within a complex task. The exception is a small-tier task under `orchestration.md`, where the main thread commits and pushes itself when the user asks.
  - Batch Git operations across repositories or branches: fetch, pull, syncing or rebasing branches onto their base, and branch cleanup.
- Sonnet: all text posted or sent for the user, long reports, and Postplans, under the `writing` skill; codebase research that needs judgment, such as explaining how a subsystem works; test writing when Terra is busy or the cases need more judgment; and docs pages. Sonnet does not review code. Other roles, including Terra in PR and delivery work, get posted text from a Sonnet writer and post it verbatim.
- Sol: all coding to a settled design or an existing pattern, from routine features, ports, refactors, renames, known-cause fixes, and review findings to concurrency, performance, and cross-module changes; merge conflicts; and review of Opus-authored code.
- Opus: coding and design with an open question. Review of Sol-authored code. Architecture, module and interface design, visual and interaction design, and bugs whose cause is still unknown after a first diagnosis. It writes the first end-to-end path of a feature only when the design depends on it, then Sol builds the rest. Other work goes to a cheaper role even inside an Opus-led feature: code with a settled design to Sol, tests to Terra, docs pages to Sonnet, and inventories to Luna.
- Astra: only when the user or a task-specific rule names it, and never as a second researcher or implementer beside Opus unless the user asks for both. Its standing roles are high-risk review, below, and judging in `hill-climb`.

### Routing

- Delegate only when the job repays its contract. A lookup of a few tool calls costs less in the main thread than in any worker.
- Split a mixed job by role: Luna gathers, Opus settles the design when one is open, Sol builds, Terra or Sonnet writes the tests, and Terra verifies.
- During implementation, authors run only the build-and-load checks from `global.md`. In the test phase they run only scoped checks for the code they changed. Terra owns the full suite, and delivery after any author's contribution.
- When work fails its check, return it once with the failing evidence, one effort level higher if the cap allows. If it fails again, move it one role up with that evidence: Luna or Haiku to Terra or Sonnet, Terra or Sonnet to Sol, Sol to Opus. Move it to Opus at once when it turns out to need a design decision. Delivery work never moves up; report the blocker.
- Route a code fix to the role that authored the code, or to Opus when the fix needs a new design decision.
- These roles cover work beyond the main thread's own allowance in `orchestration.md`. Workers do their assigned work themselves without another delegation level. Apply the roles at every step, including resumed work, CI callbacks, PR and release monitoring, and follow-ups.

### Effort

- Choose effort from the task's difficulty and risk, capped at `high` for every model: low for mechanical work, medium for routine work, and high for complex, ambiguous, or high-risk work. Never use `xhigh` or `max`.
- Opus runs one level lower than that scale: `low` for mechanical and routine work, and `medium` for complex, ambiguous, or high-risk work. Give it `high` only when the problem is exceptionally complicated and `medium` would not be enough.
- Luna runs at `high` by default, where OpenAI suggests starting it; its tokens are cheap. Use `medium` for plain collection.

### Review

- A different agent from the author reviews consequential work. Routine work with passing checks needs no separate review.
- Sol reviews Opus-authored code, and Opus reviews Sol-authored code. Tests need a review only when they carry consequential risk; Sol does it.
- For security, migration, data-loss, or release risk, Astra replaces Sol as the reviewer of Opus-authored code.
- Brief reviewers and route their findings under the `scoped-review` skill.

## Fallbacks

- If the required model is unavailable or cannot complete its work, report the blocker and ask before changing the role or model unless the user already explicitly authorized that exception. Keep pending work with its assigned role; never expand a role's scope implicitly because another role is unavailable. Moving failed work up a role under Routing needs no approval.
- Partners: Opus and Sol cover for each other, Sonnet and Terra cover for each other, and Luna and Haiku cover for each other. Connector reads stay with Haiku, posted text follows the `writing` skill, and personal work never goes to the Office account.
- Provider limits, below, are the authorized exception.
- Native orchestration outside T3 Code reaches only its own provider's models. There, assign each role whose model it cannot reach to that model's partner.

## Provider limits

Codex runs Luna, Terra, Sol, and Astra. Claude runs Haiku, Sonnet, and Opus. The main thread runs `python3 <this skill's folder>/limits.py` before its first delegation in a task, and again before a later one when the last check is over 30 minutes old. It prints one state per account:

- `spare` or `ok`: use the normal roles.
- `tight`: the account is on pace to run out before its reset, or nearly has. While the other provider is `spare` or `ok`, give new work to the partner role there: Terra to Sonnet, Luna to Haiku, Sol to Opus, and the reverse. Workers already running finish where they are.
- `out`: move in-flight and pending work to the partner too. The partner takes over the full role, delivery included.
- `unknown`, or the script fails: use the normal roles.

Apply these limits to a switch:

- Coding moves only between Sol and Opus. If both are `out`, stop the coding work and tell the user.
- Office is a separate account. Its state decides only Haiku work on that account; connector reads stay there until it is `out`.
- Where Haiku is only on the Office account, Sonnet at `low` covers Luna's personal work.
- When Codex is `tight`, Opus does Astra's and Sol's reviews, each as a fresh agent that did not write the code.
- When Claude is `tight`, Sonnet still writes posted text until Claude is `out`.
- When both providers are `tight`, keep the normal roles, delegate only what is needed, prefer the cheaper role and lower effort, and tell the user.
- Tell the user when a switch starts and ends. Return to the normal roles once the account is `spare` or `ok`.
- Never use a limit reset credit or buy usage. Mention an available one when its provider is `tight` or `out`.

## Worker contracts

- Inside T3 Code, delegate every sub-agent through T3 Code's orchestration layer, including same-provider work, and discover provider and model IDs with `orchestrator_capabilities`. Outside T3 Code, use the runtime's native sub-agent tools.
- Set the model and effort explicitly in every spawn or delegation call, and verify the child's runtime selection after it starts.
- Give Luna and Haiku a self-contained contract with one job: the machine and folder to work in, the exact steps or pattern, the output format, and what to do when a step fails.
- Prioritize blockers, consequential uncertainties, and the critical path before supporting work.
- Give each worker a compact contract: objective, relevant context, owned files or state, constraints, dependencies, completion condition, and required evidence. Mention that the worker may spawn its own sub-agents only when the task has independent parts worth splitting. For Opus, Sonnet, or Haiku, spell out the contract in the task itself: the instruction file paths, skills, and specific rules that apply, prohibited actions where material, and the verification evidence to return. When the worker writes or drafts anything posted or sent for the user, name the `writing` skill in its contract. State that the worker never sends Telegram pings and reports blockers and alerts to its parent instead. Do not rely on inherited context or generic "follow the rules" wording. This applies to initial tasks and follow-ups.
- When the worker may run tests, builds, or other heavy work, put this in its contract, for native sub-agents too, because some types do not load the rules: use all the CPU and memory it needs, start no heavy work while `~/.local/state/benchmark-notice` exists, pause when its parent says so, and ask its parent before any performance benchmark (the `performance-benchmark` skill).
- Pass only necessary history. Include relevant user decisions and constraints even when starting a fresh context.
- Assign one writer per shared file or mutable resource. Agree on shared interfaces before parallel implementation.
- Start a new sub-agent for every independent review or re-check. While a worker is available and the work still fits its role, send it corrections and follow-ups on its own output, and its next ready chunk when the worker is idle and that chunk touches the same module or files so its context carries over (in T3, `t3_thread_send` to its thread). Never queue a ready chunk behind a busy worker; start a fresh worker for it unless it shares files with that worker's current chunk. For any other task, start a fresh worker, and pass the needed history when it replaces a worker that is gone or out of context.
- Queue each review or test finding behind the author's current chunk (in T3, `t3_thread_send` mode `queue`). Steer it in at once (mode `steer`) only when it blocks a pending chunk that depends on it, or when it is a security or data-loss problem. Classify corrections and follow-ups by model role before routing them; return delivery work to Terra.
- Avoid duplicate investigations unless an independent assessment addresses a concrete risk.
- Workers report each checkpoint to their parent as they reach it, such as diagnosis done, implementation done, checks passing or failing, PR opened, or a blocker, in a line or two.
- Workers return concise findings or changes, evidence pointers, check results, and unresolved issues. Keep bulky logs out of the main thread. The orchestrator checks that evidence against the delegated rules and routes corrections before accepting completion.
- Run the dispatch check from `parallel-breakdown` before every wait. When the pipeline in `orchestration.md` has nothing to dispatch or route, wait for completion notifications or use an appropriate blocking wait. Check status when intervention is needed, rather than repeatedly polling. Relay checkpoint events to the user as they arrive.
- Stop obsolete or unnecessary work. Close or release finished agents when supported; do not claim resources were released without evidence.
