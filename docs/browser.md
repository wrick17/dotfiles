# Set up Ardia and Finicky

Finicky (`.finicky.js`) opens work sites in Island and every other link in [Ardia](https://ardia.dev/).

1. Install Ardia and Finicky, and make Finicky the default browser in macOS.
2. In Ardia, turn on the **Command Line** plugin in **Settings > Plugins**. It installs `~/.local/bin/ardia`.
3. Turn off Little Ardia, so links open as tabs in the main window:

	```sh
	ardia call settings.set --params '{"values":{"openLinksInLittleArdia":false}}'
	```

4. [Add the `ardia` MCP server](mcp-servers.md).
5. Run `ai/apply`. It links `~/.config/ardia/hooks.json` to `ai/common/ardia-hooks.json` and starts Ardia's hook runner at login.

## How agents use the browser

Agents work in background tabs in an "Agents" tab group, in the window you have open. An Ardia hook, `ai/common/ardia-group-agent-tab.py`, moves each tab an agent opens into that group and leaves your own tabs alone. Its log is `~/Library/Logs/Ardia/hooks.log`. Agents don't take focus, and they close their tabs when they finish. The full rules are in the [`browser-work` skill](../ai/skills/mine/common/browser-work/SKILL.md).
