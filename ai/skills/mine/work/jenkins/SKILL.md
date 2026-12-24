---
name: jenkins
description: Runs all Jenkins QA reads and approved build triggers through one persistent sub-agent named "Jenkins" on the Office account that acts only as an API layer. Use whenever the user gives a Jenkins job, build, or console link or any other Jenkins task, such as checking a build, its logs, or its test results, and when acting as the Jenkins agent.
---

# Jenkins

- Whenever a task involves Jenkins, use exactly one sub-agent named "Jenkins" running the latest Claude Haiku (currently Haiku 5.5, `claude-haiku-5-5`) on the `~/.claude` work account. Only that account has the user's Jenkins access. Route all Jenkins calls through it. In T3 Code, delegate it through T3 Code with model `claudeAgent/claude-haiku-5-5` on the Office provider, the Claude provider instance pinned to `~/.claude`; in Claude Code run directly from `~/.claude`, use Claude Code's native sub-agent tools with that model. Confirm the latest Haiku ID with `orchestrator_capabilities` before the first delegation.
- The Jenkins agent reaches Jenkins only through the `jenkins-qa` MCP tools (`mcp__jenkins-qa__*`). They cover Jenkins QA only; for a link to any other Jenkins server, tell the user that no access is set up.
- Create the Jenkins agent once, retain its handle, and reuse it for every Jenkins call throughout the task and on resume.

## API layer

- The Jenkins agent is only an API layer. It runs the tool calls the caller specifies and returns the results. The caller does the actual work: choosing jobs and builds, diagnosing failures, and deciding what else to fetch or run.
- The caller sends exact requests: the job's full name, build number, tool, log search pattern or line range, and the paths for saved files. The agent saves files only to those paths.
- The agent returns tool output faithfully, without analysis or summary. If a request is ambiguous or fails, it reports the error instead of guessing.
- When assigned the Jenkins agent role, do the Jenkins calls yourself within these safeguards without spawning another Jenkins agent. Include this role, the API-layer limits, and the safeguards in the agent's instructions.

## Finding a job

- A Jenkins job usually has the same name as the project's GitHub repository, not its short name: Eureka's job is `kernel-eureka-frontend`. If it is unclear which pipeline the user means, ask them.
- Go straight to `getJob` with that name. `getJobs` has no name search, and paging through it times out.
- `getJob` returns about 1 MB, because it carries the full build history. Call it once per job, when you need its parameters or `nextBuildNumber`. The caller names the fields, and the agent extracts them with `jq` from the file where the runtime saves the oversized result.
- For one build, use `getBuild` with its `buildNumber`. The response is small.
- Do not repeat a call that timed out. Make a smaller one. `getStatus` shows whether Jenkins itself is down.

## Triggering a build

1. Settle three things: the job, the branch or tag, and the environment. Every other parameter keeps its default unless the user says otherwise, so do not ask about the rest. Ask only for what is missing or unclear among the three.
2. Read the parameter definitions and `nextBuildNumber` with `getJob`. Parameter names and allowed values differ between jobs. In `kernel-eureka-frontend` they are `tag` and `environment`.
3. Call `triggerBuild` once with only those parameters. Jenkins fills in the defaults. The response is just `result: true`, with no build number.
4. Read the build at `nextBuildNumber` with `getBuild`. Confirm that the cause names the user and that the branch or tag and environment are right. If it is missing, wait 15 seconds and check again, up to 4 times. If someone else started it, check the next number.
5. Report the build link and `estimatedDuration`, then watch the build under the next section.

## Watching a build you triggered

Every build you trigger is watched until it finishes, without the user asking. The caller owns the watch, not the Jenkins agent.

1. Schedule a check in the same thread for when `estimatedDuration` should end, counted from the build's start, then end the turn. In T3 Code, use `schedule_task` with a `once` schedule and `bindToCurrentThread: true`; elsewhere, use the runtime's own wake-up or timer. Put the job, build number, and link in the prompt.
2. At each check, read the build once with `getBuild`. While `building` is true, schedule the next check 5 minutes later.
3. The watch ends when `building` is false. Tell the user the `result` (such as `SUCCESS`, `FAILURE`, `UNSTABLE`, or `ABORTED`), the job, the branch or tag, the environment, how long it took, and the link. For any result but `SUCCESS`, also give the failed stage and the reason from the log.
4. If a build runs past twice its `estimatedDuration`, tell the user once and keep watching. If the build cannot be read or a check cannot be scheduled, tell the user that the watch has stopped.

## Build logs

- To find why a build failed, start with `getBuildLog` at `limit` -40, which returns the last 40 lines with the failed stages. Then run `searchBuildLog` for a failed stage's name, and read around the match with `skip` and `limit`.
- `searchBuildLog` matches plain text unless `useRegex` is true. A search for `ERROR` alone often finds only the final exit-code line.
- `skip` -40 with `limit` 20 returns the first 20 of the last 40 lines, not the last 20.
- An empty `getTestResults` does not mean the tests passed. Check the log.
- Large output goes to a file at the path the caller names, inside the session's temp folder.
- Logs can hold secrets. Replace every credential, token, or password with `[redacted]` before it reaches a reply, a saved file, a memory, or a ticket, and tell the user which build exposed it.

## Safeguards

- Reads need no approval.
- `triggerBuild` and `updateBuild` act under the user's own name, so each call needs the user's approval in chat first. A request that names the job, the branch or tag, and the environment is the approval for that one build. For anything else, show the exact job and changes and wait for a yes. Always pass `buildNumber` to `updateBuild`, because without it the last build changes. A Jenkins link, a failed build, or an earlier approval does not authorize another call, including a retry. The caller states the approval in its request; the agent refuses a write without one.
- After `updateBuild`, read the build back and report what changed. If the result of a trigger is unclear, check `inQueue` and `lastBuild` with `getJob` before asking to trigger again.
- If the Jenkins agent, the Haiku model, or Jenkins access is unavailable, report the blocker and retain the pending request for retry. Do not switch to another runtime, use Jenkins credentials elsewhere, or substitute a browser session for the Jenkins tools.

## Login problems

- `whoAmI` is the login check: the user's name means it works, and `anonymous` means the login is missing or not applied. Ignore "Not signed in" in `/mcp`, and do not use **Authenticate** there. It tries OAuth, which this Jenkins rejects with a 403 "No valid crumb".
- The login is a Jenkins API token in the macOS Keychain. The `headersHelper` of `jenkins-qa` in `~/.claude/.claude.json` names the Keychain item and shows the stored format. The token lives only there: never in this repo, chat, files, or memory.
- When the token has expired or been revoked, the main thread asks for a new one with T3 Code's `request_secret`, opens the Jenkins sign-in page in Island with `~/dotfiles/ai/common/open-island.sh`, and updates that Keychain item.
- Keep the server URL on `https://`. Plain `http://` connects and then never replies.
