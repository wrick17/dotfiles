# Agent skills

| Folder | Holds |
| --- | --- |
| `ai/skills/mine/<profile>` | My own skills |
| `ai/skills/third-party/<profile>` | Skills copied from other repos |

Every machine uses `common`. Work machines add `work`, and personal machines add `personal`.

## Set up skills on a machine

1. Clone the upstream sources. `archify` links into its checkout, so do this before the first `ai/apply`.

	```sh
	mkdir -p ~/dotfiles/ai/skills/third-party/.sources
	cd ~/dotfiles/ai/skills/third-party/.sources
	git clone git@github.com:cursor/plugins.git cursor-plugins
	git clone git@github.com:mattpocock/skills.git mattpocock-skills
	git clone https://github.com/tt-a1i/archify.git archify
	```

2. Link the skills folder. If `~/skills` already exists, link `mine`, `third-party`, `update`, and `sync-ponytail` inside it instead.

	```sh
	ln -s ~/dotfiles/ai/skills ~/skills
	```

3. For Codex, link each skill in `mine/common` and in your profile's `mine` folder:

	```sh
	ln -s ../../skills/mine/common/<skill> ~/.agents/skills/<skill>
	```

For Claude Code, `ai/apply` links my skills into each account. New accounts also get a copy of the third-party skills.

## Update third-party skills

1. Run the update. It merges upstream changes into the vendored copies and moves Ponytail to its newest release.

	```sh
	~/skills/update
	```

2. Resolve what it prints, then review and commit the diff.
	- `NOTE`: a conflict, a file changed on both sides, a skill removed upstream, or a new Ponytail version.
	- `HOST-SPECIFIC`: wording that names a product or model. Make it generic. `~/skills/update --lint` checks again.
3. Refresh the copies in each Claude account. The old ones are backed up.

	```sh
	python3 ~/dotfiles/ai/provision-claude.py ~/.claude --profile work --default-model haiku --refresh-third-party
	```

4. Restart running agents.

Edit the vendored copies, never the checkouts in `.sources`. `sources.json` records where each skill came from. The rstack family, `mf`, and `pdf` have no recorded source, so update them by hand.

## Ponytail

Ponytail is a plugin, not a vendored skill. `sources.json` pins its version. `~/skills/sync-ponytail` installs that version in Claude Code and Codex, then checks that its hook runs. The git hooks run the sync when a pull moves the pin.

If a sync fails, fix the error and run the script again. Its hooks need `node` on the `PATH` of the app that starts the agent.
