---
name: scoped-review
description: Keeps code review inside the agreed scope so it never causes scope creep. Use before reviewing a change, briefing or messaging a reviewer, triaging or routing review findings, acting on PR review comments, or re-reviewing a fix. Applies on top of any review recipe, such as /code-review or ponytail-review.
---

# Scoped review

A review checks that the change does what was agreed without breaking anything. It does not redesign the change. The **scope** is the agreed outcome, the constraints, and the diff, as set during requirements discovery or in the worker's contract. Review recipes such as `/code-review` and `ponytail-review` decide how to find issues. This skill decides which findings act on the change.

## Brief the reviewer

Every review brief states:

- The agreed scope: outcome, constraints, completion criteria.
- The diff or commit range under review.
- The review effort, sized to the change below.
- That findings come back in the format below, classed by the table below, and that only blocking findings, allowed fixes, and drift reverts the user chooses change the code.

A review without a stated scope is anchored on the diff alone. Every finding must point at a changed line, or at a requirement the change misses.

### Size the review

Pick the effort from the diff's size and risk, within the caps in the `delegation` skill:

- `low`: a small change with no security, migration, data-loss, or release risk.
- `medium`: routine changes.
- `high`: security, migration, data-loss, or release risk, or a large cross-module change.

When Opus is the reviewer, shift the result down as the `delegation` skill's Opus rule says.

Never use `max` or `ultra` unless the user asks for it.

### Finding format

Each finding is one entry:

- Class, from the table below.
- Location: `file:line` in the diff, or the requirement it concerns.
- Failure: the input or state, its source, and the wrong result. Blocking findings need a **reachable** one, as defined under the class table; other classes give one when they have it.
- Fix: the smallest correct fix, for blocking and allowed findings only.

The orchestrator keeps the reviewer's class unless the finding fails the blocking test below, then moves it and says why in the report.

## Classify every finding

| Class | What it is | What happens |
|---|---|---|
| **Blocking** | A correctness bug, regression, security hole, or data-loss risk in the changed code or something it affects, or a gap in the agreed scope. | Route it to the author under the `delegation` skill. |
| **Drift** | A change in the diff that the agreed scope does not cover: an extra file, behaviour, refactor, or dependency. | Ask the user whether to keep it or revert it. Route a revert to the author. |
| **Allowed** | On changed lines only: a typo, a wrong comment, or a lint or format error the repository's checks report. | Route it to the author with the blocking batch. No user approval needed. |
| **Pre-existing** | A reachable bug in code the change did not touch or make worse. | Report and save it as a follow-up. Leave it out of this change. A security or data-loss bug gets an `alert` under Telegram pings in `global.md`. |
| **Follow-up** | A refactor, redesign, new feature, extra test, or naming or style change the agreed scope does not need. | Report and save it. Do not route it. |

A finding is blocking only when its failure is **reachable**. Name three things:

- The input or state.
- Its source: a real caller in the repository, or data crossing a trust boundary (user input, network, files, environment, a public API the repository exposes).
- The wrong result.

An input that breaks the code's contract is unreachable when nothing delivers it. Contracts include declared types, documented preconditions, and the values every caller passes. Example: `const add = (a, b) => a + b` returns `"12"` for `add("1", "2")`. That is a bug only when some caller passes strings, such as raw form values.

- Reachable failure: blocking, or pre-existing in untouched code.
- Suspected failure: read the callers and sources before classifying. Drop the finding when none delivers the input.
- No failure, such as a design or style point: follow-up.

The repository's own rules and conventions apply to changed lines. Breaking one there is blocking. Applying a rule to unchanged code is a follow-up.

## Route

- The orchestrator classifies findings before routing them. It sends blocking and allowed findings, and reverts the user chose for drift, to authors in one batch.
- Pre-existing and follow-up findings go to the user in the final report. They enter the scope only when the user adds them.
- An author fixes only the findings they receive. When the smallest correct fix spreads beyond the agreed scope, the author stops and reports it, and the orchestrator asks the user.

## Save follow-ups

- Save each pre-existing and follow-up finding to Agent Memory under the `agent-memory` skill, with the repository, location, and failure, so a later task can pick it up.
- On work tasks, offer to file them as Jira tickets under the `atlassian` skill. File only the ones the user picks.

## Re-review

- A re-review covers the fix diff and the code it can affect, checked against the original blocking findings.
- New findings on code the fix did not touch are pre-existing or follow-up. They go to the report and do not reopen the change.
- After one fix round, only a regression introduced by the fix blocks delivery.

## PR review comments

Comments from human reviewers belong to the user's team, so the agent does not decline them. Triage them with the same table. Blocking and allowed comments go to the author. For a comment that asks for out-of-scope work, draft a reply that proposes a follow-up, under the `writing` skill, and ask the user before posting it or doing the work.

## Report

End every review or triage with five lists: blocking (fixed or still open), drift (kept or reverted), allowed (fixed), pre-existing, and follow-up, the last two with where they were saved. Write "none" for an empty list.

Done when every finding has a class, only blocking findings, allowed fixes, and drift reverts the user chose changed the code, and the user has every drift decision, pre-existing item, and follow-up.
