# Work instructions for OpenCode

Read and follow [budget.md](budget.md) and [instructions.md](instructions.md) before starting any task. Resolve links relative to the directory containing this file, and apply both files together with this one. Stop and report a required file that cannot be read.

- Use the `explore` sub-agent for searching and reading, and `general` for other delegated work. Both must run on Haiku. A sub-agent with no configured model inherits the main model, so if one runs on anything else, stop delegating and tell the user.
- Prefix shell commands with `rtk` to keep their output small. Use `rtk proxy <command>` when you need the exact output, such as for instruction files.
