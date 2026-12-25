# Codex instructions

Read and follow [global.md](global.md) before starting any task. Resolve instruction links relative to the directory containing this file, follow them recursively, and apply the imported rules together with this file. Stop and report a required file that cannot be read.

## Instruction adherence

- Follow `global.md` and every other imported rule to the letter. Do not deviate, shorten, or substitute your own preference.
- Follow the user's explicit instructions the same way. These are hard rules, not suggestions.
- When two rules conflict, follow the more specific one, finish the work, and mention the conflict in the reply. Stop and ask first only when the conflict concerns an approval, security, possible data loss, or an irreversible step.
- When a rule cannot be followed, do the rest of the work and report which rule was not met and why. Never work around an approval or security rule.

## Native memory

- Codex native memory is the backup to Agent Memory. When Agent Memory is unavailable or lacks relevant prior work, consult supplied native memory and search `~/.codex/memories/MEMORY.md`. Follow its write restrictions.
- Use `codex` as the runtime label in task-journal names.
