# Dotfiles

My terminal, browser, and AI agent setup for macOS: ZSH, Ghostty, Finicky, Claude Code, and Codex.

## Set up the terminal

Back up your `.zshrc` first, and clone the repo to `~/dotfiles`. The AI hooks need that path.

```sh
brew install fzf zoxide eza fd thefuck stow starship
git clone --depth=1 https://github.com/romkatv/powerlevel10k.git ~/powerlevel10k
git clone git@github.com:wrick17/dotfiles.git ~/dotfiles
cd ~/dotfiles && stow .
touch ~/.hushlogin ~/.secrets.zsh
source ~/.zshrc
p10k configure
```

Put secrets such as `GITHUB_TOKEN` in `~/.secrets.zsh`.

## Set up the AI agents and browser

1. [Set up Claude Code and Codex](docs/ai-setup.md).
2. [Set up Agent Memory](docs/agent-memory.md).
3. [Set up Ardia and Finicky](docs/browser.md).
4. [Add the MCP servers](docs/mcp-servers.md).

After that, `git pull` applies changes under `ai/` by itself.

## Everyday commands

| Command | Does |
| --- | --- |
| `cc` | Starts Claude Code on the work account |
| `pc` | Starts Claude Code on the personal account |
| `~/dotfiles/ai/apply` | Applies the AI setup again |
| `~/skills/update` | [Updates the third-party skills](docs/skills.md#update-third-party-skills) |

## What is where

| Path | Holds |
| --- | --- |
| `.zshrc`, `.alias.zsh`, `.config/` | Terminal config |
| `.finicky.js` | Which browser opens each link |
| `ai/common`, `ai/work`, `ai/personal` | Agent rules |
| `ai/skills` | [Agent skills](docs/skills.md) |
| `docs/` | Setup guides |
