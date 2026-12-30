# Set up Claude Code and Codex

## First run on a machine

1. Install RTK, the command proxy that the shared rules require. You also need Node 24 or newer.

	```sh
	brew tap rtk-ai/tap
	brew install rtk-ai/tap/rtk
	rtk config --create
	```

2. [Clone the skill sources and link the skills folder](skills.md#set-up-skills-on-a-machine).
3. Run `ai/apply` with one `--account` per Claude account. Give the config directory, the profile (`work` or `personal`), and the default model.

	```sh
	# Work machine: the Enterprise account only
	~/dotfiles/ai/apply --account ~/.claude work sonnet

	# Personal machine
	~/dotfiles/ai/apply --account ~/.claude personal opus
	```

4. On a personal machine, point Codex at the rules. Create `~/.codex/AGENTS.md`:

	```markdown
	Read and follow [agents.md](/Users/<you>/dotfiles/ai/personal/agents.md) before starting any task. Resolve instruction links relative to each containing file, follow them recursively, and apply all imported rules. Stop and report a required file that cannot be read.
	```

	On the work machine, point OpenCode at the rules. Create `~/.config/opencode/AGENTS.md` with the same text and the path `/Users/<you>/dotfiles/ai/work/agents.md`. Without that file, OpenCode reads `~/.claude/CLAUDE.md` instead. Then merge this into `~/.config/opencode/opencode.jsonc`, with the model IDs your provider lists, because sub-agents otherwise inherit the main model:

	```jsonc
	{
	  "model": "anthropic/claude-sonnet-5-6#medium",
	  "agents": {
	    "explore": { "model": "anthropic/claude-haiku-5-5" },
	    "general": { "model": "anthropic/claude-haiku-5-5" },
	  },
	}
	```

5. Install Ponytail with `~/skills/sync-ponytail`.
6. Restart running agents. In Codex, approve the new hooks in `/hooks`.

## Claude accounts

| Command | Account | Config directory | T3 Code provider |
| --- | --- | --- | --- |
| `cc` | Work (Enterprise) | `~/.claude` | Office (`claudeAgent`) |
| `pc` | Personal (Max) | `~/.plaude` | Claude (`claude`) |

- Sign in with `/login` inside each account. If the personal login expires, run `pc`, sign in again, and restart the T3 session.
- Leave `ANTHROPIC_API_KEY` unset so Claude Code uses the subscription.
- Leave `claude` unaliased. It follows `CLAUDE_CONFIG_DIR`, or the default config when that is unset.
- Remove old `pc` overrides from `~/.secrets.zsh`.
- In T3 Code, set each provider's `homePath` to its config directory and leave `binaryPath` unset. Do not copy `~/.t3` between machines.
- To check which model answered, read the session transcript. The requested model is not proof.

## What `ai/apply` does

- Installs or updates the [Agent Memory](agent-memory.md) client.
- Runs `ai/provision-claude.py` for each account.
- Links `~/.codex/hooks.json` to `ai/common/codex.hooks.json`. If you already have a different file, it warns you, and you merge the entries by hand.
- Links the [Ardia hooks](browser.md) and starts Ardia's hook runner, if Ardia is installed.
- Sets this repo's `core.hooksPath` to `ai/git-hooks`. It warns and changes nothing if you already use other hooks.
- Exits non-zero if any step fails.

It saves the account list to `~/.config/dotfiles/ai-accounts`, so later runs need no arguments. To change the list, pass the full new set of `--account` options.

### When to run it by hand

The git hooks run it when a pull changes `ai/`. A failure prints a warning and never blocks the pull. Run it yourself in these cases:

- After a fresh clone.
- After a hook reports a failure.
- After a `git pull --rebase` that dropped all your local commits, because Git then skips the hooks.

## What provisioning changes in a Claude account

- `CLAUDE.md` imports `ai/<profile>/claude.md`, so rule edits reach every account.
- My skills are linked. Third-party skills are copied.
- Session hooks are registered.
- Your settings, model choice, sign-in, sessions, and plugins stay as they are. The default model applies only when none is set.
- On the work profile, `ai/work/claude-settings.json` overrides the matching settings on every run, and `ai/work/agents/` is copied into the account. They keep work within its $200 monthly credit.
- Changed files are backed up in `~/.local/state/claude-account-backups/`.

## How the rules load

`ai/common/global.md` and `ai/common/orchestration.md` are always loaded, except in work Claude Code and OpenCode sessions, where `ai/work/budget.md` replaces them. So keep them short. Put rules for one kind of task in a skill, and add a trigger line for it to `global.md`.

| Runtime | Entry point |
| --- | --- |
| Claude Code | `ai/<profile>/claude.md` |
| Codex (personal) | `ai/personal/agents.md` |
| OpenCode (work) | `ai/work/agents.md` |

Restart agents after you change an entry point, a skill link, or a hook. Claude Code reloads hooks by itself. Codex does not.

## Session temp folders

`ai/common/session-temp.sh` gives each session a temp folder. When a new session starts, it removes folders that have no running owner and have been idle for at least 7 days.

## Tests

```sh
python3 ~/dotfiles/ai/test-provision-claude.py
python3 ~/dotfiles/ai/common/test-session-temp.py
python3 ~/dotfiles/ai/skills/test-update.py
```
