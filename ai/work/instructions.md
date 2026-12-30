# Work instructions

## Work skills

- Use `~/skills/mine/common`, `~/skills/mine/work`, `~/skills/third-party/common`, and `~/skills/third-party/work`.
- Load the matching skill before the work it covers:
  - `github-accounts`: before any Git or GitHub operation that touches a remote.
  - `sequoia-pr`: before creating or updating any PR. Its Sequoia PR protocol is a hard requirement.
  - `atlassian`: only when the user asks to use Jira or Confluence. A ticket ID or link alone is not a request.
  - `figma`: only when the user asks to use Figma. A link alone is not a request.
  - `jenkins`: only when the user asks to use Jenkins. A link alone is not a request.
  - `sequoia-feature-workspace`: when starting, resuming, or cleaning up a new Sequoia app feature.
  - `sequoia-frontend`: for Sequoia frontend work, according to its task triggers.

## Agent Memory

- Pick the profile under the `agent-memory` skill: `work` for Sequoia repos and for work tasks outside any repo, `personal` for every other repo, such as dotfiles. Pass it on every call that has no `memory_id`, including quick lookups.
- On a work task, a recall whose `read_set` lacks `work` has not searched work memory; do not report "nothing found" from it.

## Box

- Launch Box in the user's cmux terminal by running exactly `box`, without RTK, subcommands, flags, or arguments. Never launch it through the agent's internal terminal execution tools. This is an exception to the global RTK rule.
- Use the Box MCP server for all other configuration and control.
