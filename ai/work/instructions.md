# Work instructions

## Work skills

- Use `~/skills/mine/common`, `~/skills/mine/work`, `~/skills/third-party/common`, and `~/skills/third-party/work`.
- Load the matching skill before the work it covers:
  - `github-accounts`: before any Git or GitHub operation that touches a remote.
  - `sequoia-pr`: before creating, updating, or monitoring any PR. Its Sequoia PR protocol is a hard requirement.
  - `atlassian`: for anything Atlassian, such as a Jira ticket ID or URL or a Confluence page.
  - `figma`: for anything Figma, such as a Figma file, frame, or prototype link.
  - `jenkins`: for anything Jenkins, such as a job, build, or console link.
  - `sequoia-feature-workspace`: when starting, resuming, or cleaning up a new Sequoia app feature.
  - `sequoia-frontend`: for Sequoia frontend work, according to its task triggers.

## Agent Memory

- Pick the profile under the `agent-memory` skill: `work` for Sequoia repos and for work tasks outside any repo, `personal` for every other repo, such as dotfiles. Pass it on every call that has no `memory_id`, including quick lookups.
- On a work task, a recall whose `read_set` lacks `work` has not searched work memory; do not report "nothing found" from it.

## Box

- Launch Box in the user's cmux terminal by running exactly `box`, without RTK, subcommands, flags, or arguments. Never launch it through the agent's internal terminal execution tools. This is an exception to the global RTK rule.
- Use the Box MCP server for all other configuration and control.
