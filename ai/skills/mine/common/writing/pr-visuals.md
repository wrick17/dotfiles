# PR visuals

Show the change in the PR, so a reviewer, human or agent, understands it before reading the diff. This applies to every PR raised for the user, drafts included.

## Pick what shows the change

| Change | Visual |
|---|---|
| Visible UI | Before and after screenshots, side by side in a table |
| Interaction, animation, or a multi-step flow | Short screen recording of the flow |
| Architecture, data flow, state, or module boundaries | Diagram, as a `mermaid` block: GitHub renders it and agents read its source |
| Performance or other measured results | Before and after table, or a chart when there is a trend |
| CLI or terminal output | Before and after output in code blocks |

Use every row that fits. Leave visuals out only when none would help a reviewer, such as a version bump or a typo fix.

## Capture

- Take the before state from the base branch and the after state from the PR head, with the same data, viewport, theme, and zoom. Capture the before state ahead of the change when it is cheap to do then.
- Crop to the change, at a resolution where it is easy to see. Look at each capture yourself: a before and after pair must show a visible difference.
- Use test data. Redact personal data, customer data, and secrets. On a public repo, anyone can open an uploaded file.
- Record as H.264 `.mp4` where possible, and keep it to the flow under review. GitHub's limits are 10 MB per image, and 10 MB per video, or 100 MB when the repo owner is on a paid plan.
- Keep the files in the session temp folder, never in a commit or on a helper branch.
- Give the capture paths, with a line on what each shows, to whoever writes the PR text and whoever opens the PR.

## Place

- Put visuals in the PR body, next to the text they support. Fold extras in `<details>`.
- Introduce each one with a line that says what to look for, and give every image alt text that states what it shows.

## Upload

1. **`gh`:** use it for the upload even in T3 Code, where the PR itself is created with the T3 PR tools. Write the body to a file with local references such as `![Bar chart with the border gap](./before.png)`, then run `gh pr edit <n> --body-file body.md --attach ./before.png --attach ./after.png`. `gh` replaces each reference with the uploaded URL. `gh pr create` and `gh pr comment` take `--attach` too. It needs `gh` 2.99 or later and push access to the repo.
2. **T3 Code, when `gh` cannot upload:** use a T3 PR tool that takes files if there is one. Otherwise open the PR in the T3 Code browser (`preview_*`), edit its description, upload the files with `preview_act` action `upload`, and save.
3. **Neither works:** open the PR without the files, and give the user their local paths and the exact error.

Then read the body back and confirm that every reference is a GitHub URL and no local path is left. Start later body edits from the live body, so the uploaded links stay.
