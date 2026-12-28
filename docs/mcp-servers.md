# Add the MCP servers

`ai/apply` does not manage MCP servers. Add them once for Codex and once per Claude account.

| Server | Gives agents |
| --- | --- |
| `agent_memory` | Shared memory. The rules require it everywhere. |
| `agent_notify` | A `notify` tool that messages me on Telegram |
| `ardia` | Control of the [Ardia browser](browser.md) |

## Claude Code

Repeat this for each config directory:

```sh
export CLAUDE_CONFIG_DIR=~/.plaude
claude mcp add --scope user --transport http agent_memory https://memory.wrick17.com/mcp
claude mcp add --scope user --transport http agent_notify https://notify.wrick17.com/mcp
claude mcp add --scope user ardia -- ~/.local/bin/ardia mcp
claude mcp login agent_memory
claude mcp login agent_notify
claude mcp list
```

Servers are saved in that directory's `.claude.json`. Sessions with no `CLAUDE_CONFIG_DIR` read `~/.claude.json` instead, which is a separate file.

## Codex

```sh
codex mcp add agent_memory --url https://memory.wrick17.com/mcp
codex mcp add agent_notify --url https://notify.wrick17.com/mcp
codex mcp add ardia -- ~/.local/bin/ardia mcp
codex mcp login agent_memory
codex mcp login agent_notify
```

## Other servers

- `homeassistant` and `t3-code` also need `claude mcp login <name>`. Home Assistant uses a URL client ID with a matching local callback port.
- `openai-api-key-local-confirmation` runs a script from the OpenAI Developers plugin. Update its path when the plugin version changes.
- claude.ai connectors, such as Vercel, are managed by Claude. T3 Code adds its own tools to the sessions it starts.
- BothQ (`bothq`) is a read-only archive. Nothing writes to it.
