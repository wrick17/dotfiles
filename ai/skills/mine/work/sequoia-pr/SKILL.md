---
name: sequoia-pr
description: Hard requirements for every PR in a Sequoia repository (owner Sequoia-Engineering, Sequoia-US, or pratyush-poddar_seq), plus PR checks and monitoring for all PRs raised for the user. Use before creating, updating, or monitoring any PR.
---

# Sequoia PRs

## PR protocol (hard requirement)

- Apply this protocol to every PR created or updated for a Sequoia project, including release, cherry-pick, merge, dependency, and draft PRs.
- Before creating a PR or setting its ticket metadata, use the Jira ticket ID explicitly provided by the user for this work. If none was provided, ask the user and wait for their answer before creating the PR. Never invent an ID, use a placeholder, or reuse an unrelated ticket.
- Match the repository's recent PR naming protocol: `<JIRA-ID> <type>: <description>`, for example `KP-1773 chore: support PL CDN switch in Adminshell for release-2609`.
- Use the repository's standard PR description template. Preserve `Description`, `Link to Jira Ticket`, `Remarks`, the separator, and `Code Checklist` where present. Write the ticket field as `Jira Ticket: <JIRA-ID>` with a space after the colon, replacing legacy `Jira Id` labels. Populate `https://sequoiacg.atlassian.net/browse/<JIRA-ID>`. Put the change explanation and actual validation in `Remarks`; keep checklist claims accurate and avoid custom replacement sections. Visuals from the `writing` skill's `pr-visuals.md` go in `Remarks` too, unless the template has its own place for them.
- Read back the PR title and body with `gh` and verify the ticket, URL, naming, and template before declaring PR work complete.

## PR checks and monitoring

- Monitor every PR raised for the user until all required checks pass and all the PRs are merged. Continue monitoring after reruns, new commits, and user intervention. Merge only when the user asks; otherwise report a PR as ready once it is.
- Act only on checks and review comments newer than the latest push. Verify every bot or reviewer finding against the code before changing anything. Answer a false positive or low-value ask with a reply that gives the reason, and resolve its thread once the reply has posted.
- When review fixes start to grow the PR meaningfully, stop and check with the user.
- On a PR the user authored, before calling it ready, fetch its base. Merge the base into the branch when it is `BEHIND` or `DIRTY`, or when new base commits touch the PR's files: `watch_pull_request` alerts on conflicts, not on `BEHIND`. Push it as a normal push; never force-push a PR branch.
- When another PR makes this one obsolete, stop watching it, report it, and ask before closing it.
- Inspect failed check logs. For worker or infrastructure failures, rerun the failed checks up to three times per check before reporting a persistent failure to the user.
- Semgrep is optional. Do not report Semgrep failures or treat them as blockers to completion.
- Sonar is mandatory. If Sonar fails, inspect the run logs and extract the Sonar dashboard status link, generally starting with `https://sonar-qa.sequoia-development.com/dashboard`. Give the user the link and wait for them to handle the issue in the dashboard and confirm it is resolved. Do not attempt to fix Sonar findings yourself. If the logs contain no dashboard link, report that along with the run link.
- In T3 Code, use `watch_pull_request` when available and resume monitoring when notified. Follow the retry and Sonar rules on each update until every PR meets the completion condition above. Call `unwatch_pull_request` before handing off, blocking, or asking the user a question, and watch again when the work resumes.
- When a wake needs no action, end the turn silently, with no post or report.
- When a `gh` call fails on a rate limit, check `gh api rate_limit --jq .resources.graphql`. `gh pr view` and `gh pr checks` run on GraphQL too; while it is low, read the PR with `gh api repos/<owner>/<repo>/pulls/<n> --jq '.head.sha, .mergeable_state'` and its checks with `gh api repos/<owner>/<repo>/commits/<sha>/check-runs`.

## Thread title progress (T3 Code)

- When a thread creates or monitors more than one PR, keep its title as a progress line so the sidebar shows status at a glance. Rename it with `t3_thread_update` (`action: "rename"`) on the thread that links the PRs.
- Format: `<merged>/<total> ✓ · <ready> ○ · <error> ✕ · <short topic>`, for example `3/14 ✓ · 9 ○ · 1 ✕ · MFE upgrades`. Counts come first so truncation cuts the topic, not the numbers.
- Stages: `✓` merged, out of all PRs the thread tracks. `○` ready to merge: required checks passed, required approvals in place, and no conflicts. `✕` error: a required check failed, a merge conflict, or anything that needs the user, such as Sonar. PRs still waiting on checks or review get no segment. Closed unmerged PRs leave the total.
- Use only these plain-text symbols, never colour emoji. Omit a segment whose count is zero, except `✓`. Keep the topic to two or three words.
- Rename after creating the PRs and on every monitoring update that changes a count. When all PRs are merged, the title is `<total>/<total> ✓ · <short topic>`.
