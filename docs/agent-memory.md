# Set up Agent Memory

Agent Memory is the main memory for every agent. `ai/apply` installs the client from the latest [wrick17/agent-memory](https://github.com/wrick17/agent-memory) release, after it checks the release's checksum.

## Add the tokens

Do this once per machine. Never commit tokens to this repo.

1. Save the job token to the `token_file` named in `~/.agent-memory/config.json`.
2. Create a read-scoped token on the memory dashboard and save it to `~/.agent-memory/read-token`.
3. Run `chmod 600 ~/.agent-memory/read-token`.
4. Run `~/.agent-memory/bin/agent-memory doctor`.
5. [Add the MCP server](mcp-servers.md).

## What `ai/apply` sets up

- **Config:** turns on the inject, facts, loop guard, corrections, and tool context settings in `~/.agent-memory/config.json`. Other keys stay as they are. The exact list is in `ai/apply`.
- **Hooks:** registers them in each Claude account and in a managed block in `~/.codex/config.toml`. Restart Codex after that block changes, and approve the hooks in `/hooks`. Codex warns at startup that hooks are defined in two places. That is expected.
- **Daily job:** loads it with `launchctl`. If the plist changes, run `launchctl bootout gui/$(id -u)/com.agent-memory.batch`, then `ai/apply`.

## Privacy

With `facts.synthesis` on, the client sends redacted command digests to Codex on your subscription, at most 3 times per UTC day on each machine. `ai/apply` turns this setting on at every run.

## Troubleshooting

- **Skipped with a Node warning:** install Node 24 or newer, on `PATH` or in fnm.
- **Download or checksum error:** the existing hooks stay in place. Run `ai/apply` again.
- **Testing a local checkout:** set `AGENT_MEMORY_SOURCE` to its path before you run `ai/apply`.
