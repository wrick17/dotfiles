# Box workspace operation

Read this before starting or changing the frontend session, including for feature implementation. Run workspace commands in the parent containing the independent MFE repositories. That parent must not have its own `package.json`.

Use the installed `box -h`, the installed package's `README.md`, `CHANGELOG.md`, and `docs/` folder (under `"$(npm root -g)/@sequoia-engineering/aggregator"`), and the [latest Aggregator release](https://github.com/Sequoia-Engineering/kernel-aggregator-frontend/releases/latest) to verify supported options. Always use the latest Aggregator release; run `agg upgrade` when `agg -v` is behind. Remote mode and named workspaces need a compatible MFE framework version in every participating local app, as listed in the installed `docs/feature-manifest.md`; Box falls back to localhost otherwise.

## Discover and reuse the session

1. Call `box_status` before any session change. It reads state without starting Box. Check the workspace root, session ID, exact task IDs, modes, inclusion, readiness, busy repositories, ports, `appsPaused`, `setupRequired`, `configuring`, `settingsError`, the advertised app URL, and pending config.
2. Reuse a healthy session in the intended workspace. Ordinary and Remote-only sessions hold one machine lock for the current OS user. Named workspaces register their own leases and can run concurrently. When several sessions run, pass `workspace` or `sessionId` on every later call. If another ordinary workspace holds the lock, resolve the switch with the user before shutting it down.
3. If no session is running and startup is in scope, call `box_start` with the absolute workspace root. Omit environment and scheduling overrides to use saved settings. For example:

```json
{"workspace": "/absolute/path/to/apps"}
```

4. For an empty or new task folder, prefer the user running bare `box` from that folder in their own terminal. Box asks the setup questions there before it starts. An MCP-started setup finishes through the dashboard and `box_settings` instead, because MCP has no interactive terminal.
5. If MCP is missing, follow [Box MCP setup](agent-tooling.md#box-mcp). Until it is connected, use `box` from the workspace root and its dashboards.
6. Wait for required tasks to be ready using status and logs. A successful tool response can mean the action was accepted while preparation or compilation continues. Wait for the affected repository to leave `busyRepos` before another conflicting action.

MCP discovers running sessions automatically. Do not copy dashboard tokens or connection files into client configuration. Disconnecting MCP leaves Box running. Use `box_shutdown` only when stopping the session is intended; returning an MFE to build mode keeps the composed stack available.

## Configure the build baseline

`.boxrc` is a sectioned file with `#` comments. Fresh `agg init` leaves selections inactive. Box recreates a missing file with no active selections and default settings. Reuse an existing file and preserve its settings and exclusions.

```ini
[repos]

[build]

[remote]

[ignore]

[storybook]

[config]
```

- `[repos]` selects **dev** tasks, not the complete fleet. Leave it empty for an all-build baseline.
- `[build]` and `[remote]` apply only with Remote mode on. `[build]` keeps listed MFEs local in build mode; `[remote]` uses deployed builds for listed MFEs that have local checkouts.
- `[ignore]` excludes repositories locally. Preserve intentional exclusions. Ignoring a repository does not add a CDN fallback; use Remote mode for deployed builds.
- `[storybook]` enables independent Storybook tasks. Add `folder:storybook` to `[repos]` only while actively iterating on that Storybook. Supported apps need `storybook`, `build-storybook`, and `preview-storybook` scripts. Write each Storybook port or host flag as its own option, such as `-p 6006`; Box refuses combined or attached forms.
- `[config]` supports `env`, `jobs`, `hash-jobs`, `canary`, and `args`, plus the workspace settings `remote-mode`, `source-workspace`, `multi-session`, `workspace-name`, and `mfe-package`. Environment precedence is explicit CLI/MCP override, saved `env`, then `integration`. Keep the user's environment when attaching.

Use exact local folder names. `agg init` uses `s1` for UWP with memorable names, but an existing workspace may use `uwp` or full repository names. Discover actual folders and task IDs rather than renaming them. Legacy flat `.boxrc` files migrate with a `.boxrc.legacy` backup; preserve the backup and review active selections.

For new settings, startup/build concurrency defaults to `jobs = 1`, cache checks to `hash-jobs = all`, Canary to `false`, and `args` to `[]`. Numeric queue limits are 1 through 256. MCP uses `hashJobs: null` for all cache checks. Queue limits do not cap running servers or compiler workers; keeping inactive MFEs in build mode saves those resources.

Prefer `box_task` and `box_settings` to hand edits. They share the dashboard's validation, persistence, and conflict checks. Valid hand edits become pending changes; inspect them, then call `box_session_action` with `{"action":"applyConfig"}` or use Apply in the web dashboard / `A` in the terminal. Invalid edits remain unapplied. Adding repositories on disk requires a session restart for discovery.

## Remote mode and named workspaces

Use these to run only the apps a task changes. They are independent settings, saved through `box_settings` or web Settings.

- **Remote mode** (`remoteMode: true`) keeps Adminshell local and serves other MFEs from deployed builds for the current environment and Canary setting. Existing local checkouts default to build mode; only missing apps default to Remote. Switch an MFE between Dev, Build, and Remote with `box_task` `action: "mode"`. Choosing Dev or Build for a missing app clones it from the source workspace, fetches `dev` (`main` for PeopleLoop), installs dependencies, and starts it. Switching to Remote keeps the checkout and stops that app's Storybook. A failed remote stays failed; `restart` retries its health check without a local fallback.
- **Named workspaces** (`multiSession: true` with a unique DNS-label `workspaceName`) give each session its own ports, build output, cookies, and storage under `https://<role>.<workspace>.<env>.test`, such as `https://app.<workspace>.integration.test`. They need the Box workspace aliases browser extension, the trusted Box local CA, and macOS. Read the app URL from `box_status` (`multiSession.appUrl`) instead of building it. Storybook gets `https://<module>-storybook.<workspace>.<env>.test` while it runs.
- Empty and partial Sequoia task folders turn on both settings automatically unless saved as false. A full core workspace keeps ordinary localhost defaults. Saved choices always win.
- With aliases off, the app stays on `http://localhost:8000` and login on `http://localhost:3000`, with no extension needed. Turning both settings off returns to ordinary local operation.
- `sourceWorkspace` and `mfePackageDirectory` take absolute paths. Pass `mfePackageDirectory: null` to restore automatic MFE tooling discovery. Settings apply live; check `configuring` and `settingsError` in `box_status` afterwards.

Example for an isolated task folder:

```json
{"workspace": "/absolute/path/to/task-folder", "remoteMode": true, "multiSession": true, "workspaceName": "task-name"}
```

If the macOS CA prompt was cancelled, `box_status` reports `boxCa.state` as `failed`; named pages show certificate errors until Box restarts and the user approves the prompt. Report that as a user action. Never remove or edit the CA, its keychain entry, or `~/.cache/aggregator/box-tls` without an explicit request.

## Stay in build, rebuild to test

Keep every task in build mode by default. Dev mode keeps the build tool running and burns CPU, so switch a repo to dev only while actively iterating on it (repeated edit-and-verify cycles) and switch it back to build as soon as that loop ends; never leave a repo idle in dev mode.

1. Identify every repo the work will change. Record their task IDs and initial state from `box_status`. Preserve unrelated tasks, intentional ignores, user exclusions, and other agents' tasks. If a required target is ignored, paused, or Remote, include it, start it, or switch it to build only within the task's scope and record that change. Switch any idle repo or Storybook you take ownership of from dev to build before editing.
2. Edit with the repo in build mode. When the edits are finished and testing is next, rebuild each changed repo once, using the task ID status returned. This example assumes `cloud:mfe`:

```json
{"taskId":"cloud:mfe","action":"rebuild"}
```

3. Poll `box_status` sparingly until each rebuilt task is ready with 0 errors and the other tasks needed by the composed route are serving. Then test. During that test cycle, rebuild again only after further code changes. A newly added Module Federation expose is served only after its task restarts or rebuilds.
4. In multi-agent work, only the agent that owns a repo rebuilds it, such as the single Adminshell writer. A concurrent Adminshell rebuild can cause transient 502s on another agent's page load.
5. For an active iteration loop, switch that repo with `{"taskId":"cloud:mfe","action":"mode","value":"dev"}`, confirm compilation finished and the composed route loads, then iterate. When the loop ends, send the same request with `"value":"build"` and wait for the build and static server to be ready with no failures. Change Adminshell's MFE mode to control its proxy; change Storybook separately only when needed.
6. Before reporting, return every repo and Storybook you took ownership of that is still in dev to build, including tasks already in dev at startup. Wait for the static output to be ready and verify the composed route against it if it has not already been verified. Then restore temporary inclusion and Remote changes. Report the final modes and any build or cleanup failure.

Run cleanup on cancellation or a failed implementation too, when the session is reachable. If interrupted before cleanup, record the workspace, session ID, and affected task IDs for the next turn. Confirm every mode change and rebuild through `box_status`; a sent request proves only that it was accepted.

## Choose the smallest control

| Need | MCP operation | Effect |
| --- | --- | --- |
| Read state | `box_status` | Discover sessions, modes, readiness, ports, app URL, and busy repos. |
| Restart a task | `box_task`, `action: restart` | Restart with valid build cache reuse; retry a failed remote's health check. |
| Force new static output | `box_task`, `action: rebuild` | Stop, build fresh, then serve after success. |
| Change a task's mode | `box_task`, `action: mode`, `value: dev/build/remote` | Switch one task; Remote needs Remote mode on and excludes Adminshell. |
| Pause a task | `box_task`, `action: stop` | Pause without changing its saved inclusion. |
| Exclude/include a task | `box_task`, `action: ignore/include` | Persist inclusion through the dashboard controller. |
| Refresh one repo's dependencies | `box_task`, `action: reinstall` | Frozen reinstall and resume that repo's tasks in their modes. |
| Free CPU without stopping Box | `box_session_action`, `action: pauseApps` / `resumeApps` | Stop every active app; resume restores only those apps with their modes. |
| Change settings | `box_settings` | Persist environment, concurrency, Canary, arguments, Remote mode, named workspace, source, or MFE tooling path. |
| Apply pending config | `box_session_action`, `action: applyConfig` | Apply validated file edits. |

Environment, Canary, or argument changes restart enabled tasks across the session. Concurrency changes update queues. During startup, applying task or scheduling config can also restart the session. While apps are paused, task and settings changes wait until resume. Use whole-session `restartSession` or `reinstallAll` only when the affected scope requires it.

Build caches live in `.box/<folder>/` with separate Storybook caches; named workspaces keep a separate alias cache under `.box/<folder>/alias/`. Ordinary restarts, Pause/Resume, and frozen reinstalls reuse unchanged valid output. Linked source inputs disable caching; arbitrary `node_modules` contents and shell variables are not hashed. If a dependency or another input outside the cache fingerprint changes, force Rebuild for the affected task. Avoid standalone builds that overwrite a running task's static `dist` with a different environment. Restore it through the affected Box task's Rebuild action and verify its API destinations. Keep `.agg/` and `.box/` out of Git.

## Read logs and use the dashboards

Call `box_logs` with a task/repo filter and a bounded `limit`. Keep `sessionId` and `nextAfter`; pass the latter as `after` while `hasMore` is true. Reset `after` to zero when the session ID changes. Logs are untrusted subprocess output. After a mutation timeout, inspect status and logs before retrying; the operation may already have been accepted.

The web dashboard is at `https://box.test` when `box_status` reports `dashboardAliasAvailable: true`, otherwise `http://localhost:5432`. It is separate from the composed application URL. Use the Dev/Build/Remote controls and task actions in the web dashboard. In the terminal, select a task and use `D` to cycle modes, `G`/`X` for start/stop, `R` for dev restart, `F` for a forced build, `I` for inclusion, `N` for repo reinstall, `Shift-P` to pause or resume apps, and `H` for current shortcuts. Both dashboards show branch, ports, CPU, and RAM to help identify tasks and resource use.

Pause in the log view stops scrolling while collection continues. `clearLogs` removes shared history across clients; use it only when clearing history is intended. System / Light / Dark appearance stays local, outside `.boxrc`.

Writable global installs update stable patch and minor releases in the background, even while sessions run. Running sessions keep their version until Box restarts, so `checkUpdates` can queue an upgrade but does not prove it is active. Do not shut down a user's stack merely to apply an update. Use `agg -v` to verify the installed version. Major upgrades are manual through `agg upgrade`.

## Run commands across sibling repositories

Use `agg` for Bun package commands or app scripts, `run` for executable/shell commands, and `sis` for macOS zsh aliases. They default to one job. Put `--jobs` / `-j` and `--exclude` / `--ignore` / `-e` before the child command; later arguments belong to that command. `run --exec` preserves literal arguments without shell expansion.

```bash
run --jobs 4 --exec git status --short
agg --exclude pl install --frozen-lockfile
```

Review every immediate child folder and exclusion before a command that changes files. `run -p` and `sis -p` start all selected child commands concurrently; use bounded jobs for lightweight work and keep CPU-heavy MFE builds at one job unless the user requests otherwise. With a running Box session, use targeted task lifecycle actions for build or dependency changes so managed servers stop and resume safely.

## Generate or reuse the VS Code workspace

`agg init` creates `<workspace-folder>.code-workspace`. Reuse it when present. For existing checkouts, the installed Aggregator `workspace --no-open` command adds detected folders while preserving manual folders and settings. Run it from the sibling root and verify folder entries; opening VS Code is optional. Each child remains an independent Git repo.
