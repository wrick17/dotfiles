# Dotfiles repository rules

These rules apply to work in this repository. The shared agent rules live under `ai/`.

## Announce rule and skill changes

- After you commit a change to agent rules or skills in this repo (instruction files, skills, hooks, or provisioning under `ai/`), tell the other active T3 Code threads, before or after the push.
- Active means every thread that is neither settled nor snoozed, whatever its status. List them right before you send with `t3_thread_list` (`allProjects: true`, `settled: false`, `snoozed: false`, every page). Skip this thread and every sub-agent thread (`parentThreadId` is set), because a message restarts a finished sub-agent.
- Send each one a short `t3_thread_send` message with `mode: "auto"`: the commit, the changed files, and an instruction to re-read those files and reload any changed skill before its next step.
