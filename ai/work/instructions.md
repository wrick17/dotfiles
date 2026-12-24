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

- Pass `profile: "work"` on every Agent Memory call that has no `memory_id`, including quick lookups.
- A recall whose `read_set` lacks `work` has not searched work memory; do not report "nothing found" from it.

## Heavy jobs

For work tasks, on top of Machine load in `global.md`:

- Before a heavy job, name what it has to prove, then run the cheapest job that proves it: one test, a small example project, a few apps, or everything. For example, while changing a shared package, rebuild only the apps that exercise the change; try an Aggregator feature that does not depend on real MFEs in a small example project.
- Judge that scope each time from what you are testing. Run the full set when the change calls for it, usually once, as the final check.
- The rules in `global.md` under Implement and verify for repeating passed checks and rerunning after a failure cover every heavy job, builds included.

## Box

- Launch Box in the user's cmux terminal by running exactly `box`, without RTK, subcommands, flags, or arguments. Never launch it through the agent's internal terminal execution tools. This is an exception to the global RTK rule.
- Use the Box MCP server for all other configuration and control.
