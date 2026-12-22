#!/usr/bin/env python3
"""Seed independent Claude account files; import shared rules and link the user's own skills from dotfiles; preserve account edits on later runs."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import shlex
import subprocess


AI = Path(__file__).resolve().parent


def skills_in(owner, scope):
    folder = AI / "skills" / owner / scope
    return sorted(s for s in folder.iterdir() if s.is_dir()) if folder.is_dir() else []


def is_agent_memory(command, client):
    # Matches the installed `bin/agent-memory` and the older hand-written `bin/agent-memory.mjs` entries.
    return "agent-memory" in command and " hook " + client in command


def provision(config, profile, default_model, refresh=False, agent_memory=None):
    """agent_memory: (node, hooks) with the Claude hooks printed by `agent-memory install`, or None to leave its entries alone."""
    config = config.expanduser().absolute()
    if config.is_symlink():
        raise ValueError("Account directory must be independent, not a symlink")
    config.mkdir(parents=True, exist_ok=True)
    backup = Path.home() / ".local/state/claude-account-backups" / (
        datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + config.name
    )
    replacements = {}
    for scope in ("common", "work", "personal"):
        for skill in skills_in("third-party", scope):
            local = str(config / "skill-library" / scope / skill.name)
            replacements[str(skill.resolve())] = local
            try:
                relative = skill.resolve().relative_to((AI / "skills").resolve())
            except ValueError:
                continue
            replacements["~/skills/" + str(relative)] = local
            replacements[str(Path.home() / "skills" / relative)] = local
        for prefix in ("~/skills/", str(Path.home() / "skills") + "/", str(AI / "skills") + "/"):
            replacements[prefix + "third-party/" + scope] = str(config / "skill-library" / scope)
    replacements = sorted(replacements.items(), key=lambda pair: len(pair[0]), reverse=True)

    def localize(text):
        for old, new in replacements:
            text = text.replace(old, new)
        return text

    def save(path):
        if not path.exists() and not path.is_symlink():
            return
        backup.mkdir(parents=True, exist_ok=True, mode=0o700)
        target = backup / path.relative_to(config)
        target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        shutil.copy2(path, target, follow_symlinks=False) if not path.is_dir() or path.is_symlink() else shutil.copytree(path, target, symlinks=True)
        if not target.is_symlink() and target.is_file():
            target.chmod(0o600)

    def write(path, text):
        if path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1 and path.read_text() == text:
            return
        save(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_name(path.name + ".isolation-tmp")
        with temp.open("x", encoding="utf-8") as stream:
            os.chmod(temp, 0o600)
            stream.write(text)
        temp.replace(path)

    def snapshot(source, target):
        if source.is_dir():
            if target.is_symlink():
                save(target)
                target.unlink()
            target.mkdir(parents=True, exist_ok=True)
            for child in source.iterdir():
                if child.name not in (".git", "__pycache__", ".DS_Store"):
                    snapshot(child, target / child.name)
        elif not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                text = source.read_text()
            except UnicodeDecodeError:
                shutil.copy2(source, target)
            else:
                target.write_text(localize(text))
                target.chmod(source.stat().st_mode & 0o777)

    for scope in ("common", profile):
        library = config / "skill-library" / scope
        if refresh and library.is_dir():
            save(library)
            shutil.rmtree(library)
        snapshot(AI / "skills/third-party" / scope, library)

    skills = config / "skills"
    if skills.is_symlink():
        raise ValueError("Skill directory must be independent, not a symlink")
    skills.mkdir(exist_ok=True)
    if not any(skills.iterdir()):
        for scope in ("common", profile):
            for skill in skills_in("third-party", scope):
                if (skill / "SKILL.md").is_file():
                    snapshot(skill, skills / skill.name)
    # Materialize third-party links, including nested links, without touching plugins or the user's own skills.
    mine = (AI / "skills/mine").resolve()

    def materialize(path):
        if path.is_symlink() and path.resolve().is_relative_to(mine):
            return
        if path.is_symlink():
            source = path.resolve(strict=True)
            save(path)
            path.unlink()
            snapshot(source, path)
        elif path.is_dir():
            for child in path.iterdir():
                materialize(child)

    materialize(skills)

    # --refresh-third-party replaces account copies of third-party skills with the current dotfiles version.
    if refresh:
        for scope in ("common", profile):
            for skill in skills_in("third-party", scope):
                target = skills / skill.name
                if target.is_dir() and not target.is_symlink():
                    save(target)
                    shutil.rmtree(target)
                    snapshot(skill, target)

    # The user's own skills stay live: link each one so dotfiles edits apply at once.
    for scope in ("common", profile):
        for skill in skills_in("mine", scope):
            target = skills / skill.name
            if target.is_symlink() and target.resolve() == skill.resolve():
                continue
            if target.exists() or target.is_symlink():
                save(target)
                target.unlink() if target.is_symlink() or not target.is_dir() else shutil.rmtree(target)
            target.symlink_to(skill)
    # Drop links to own skills that were renamed or moved, such as bothq-memory -> agent-memory.
    for target in skills.iterdir():
        if target.is_symlink() and not target.exists() and target.resolve().is_relative_to(mine):
            save(target)
            target.unlink()

    # Rules load straight from dotfiles; drop rule snapshots left by older runs.
    entry = config / "CLAUDE.md"
    text = entry.read_text() if entry.exists() else "# Global Claude Code instructions\n\n@rules/" + profile + "/claude.md\n"
    write(entry, text.replace("@" + str(config / "rules") + "/", "@rules/").replace("@rules/", "@" + str(AI) + "/"))
    rules = config / "rules"
    if rules.exists() or rules.is_symlink():
        save(rules)
        rules.unlink() if rules.is_symlink() else shutil.rmtree(rules)

    settings_path = config / "settings.json"
    settings = json.loads(settings_path.read_text()) if settings_path.exists() else {}
    settings.setdefault("model", default_model)
    settings.setdefault("cleanupPeriodDays", 3650)  # keep transcripts; Claude Code deletes them after 30 days by default
    hooks = settings.setdefault("hooks", {})
    pre = hooks.setdefault("PreToolUse", [])
    if not any(h.get("command") == "rtk hook claude" for group in pre for h in group.get("hooks", [])):
        pre.append({"matcher": "Bash", "hooks": [{"type": "command", "command": "rtk hook claude"}]})

    def register(event, marker, command, timeout, matcher=None, **extra):
        # Update an entry that mentions the script in place, so reruns never duplicate it.
        groups = hooks.setdefault(event, [])
        found = [item for group in groups for item in group.get("hooks", []) if marker in item.get("command", "")]
        for item in found:
            item.update(command=command, **extra)
        if not found:
            groups.append({**({"matcher": matcher} if matcher else {}), "hooks": [{"type": "command", "command": command, "timeout": timeout, **extra}]})

    if profile == "work":
        hook = config / "hooks/claude-session-rules.sh"
        # Rewritten on every run, unlike snapshot(), so edits to the rules reach accounts already set up.
        write(hook, localize((AI / "work/claude-session-rules.sh").read_text()))
        hook.chmod(0o755)
        register("SessionStart", "claude-session-rules.sh", "CLAUDE_CONFIG_DIR=" + shlex.quote(str(config)) + " bash " + shlex.quote(str(hook)), 10)
        # System Controller installs heavy, the machine-wide limit on heavy jobs. Without it the hook does nothing.
        # The marker also matches the entry from when heavy lived in this repo.
        register("PreToolUse", "/heavy", '[ ! -x "$HOME/.local/bin/heavy" ] || exec "$HOME/.local/bin/heavy" --hook', 5, matcher="Bash|Monitor")
    else:
        # The limit is for work setups only; an earlier version registered it for every profile.
        for group in list(pre):
            items = group.get("hooks", [])
            others = [h for h in items if "/heavy" not in h.get("command", "")]
            if len(others) < len(items):
                group["hooks"] = others
                if not others:
                    pre.remove(group)
    # Runs the repo script, not a snapshot, so script edits arrive with a pull.
    temp = "bash " + shlex.quote(str(AI / "common/session-temp.sh")) + " claude"
    # Async: the start hook prints nothing and its process launch is slow during Claude startup, so it must not delay the session.
    register("SessionStart", "session-temp.sh", temp, 30, **{"async": True})
    if "SessionEnd" in hooks:
        kept = []
        for group in hooks["SessionEnd"]:
            items = group.get("hooks", [])
            others = [h for h in items if "session-temp.sh" not in h.get("command", "")]
            if len(others) < len(items):
                if not others:
                    continue
                group = {**group, "hooks": others}
            kept.append(group)
        if kept:
            hooks["SessionEnd"] = kept
        else:
            del hooks["SessionEnd"]
    if agent_memory:
        # Replace every agent-memory entry, so a changed event set or an old hand-written command never lingers.
        node, wanted = agent_memory
        for event in list(hooks):
            kept = []
            for group in hooks[event]:
                items = group.get("hooks", [])
                others = [h for h in items if not is_agent_memory(h.get("command", ""), "claude-code")]
                if len(others) < len(items):
                    if not others:
                        continue
                    group = {**group, "hooks": others}
                kept.append(group)
            if kept != hooks[event]:
                if kept:
                    hooks[event] = kept
                else:
                    del hooks[event]
        # Absolute Node: hooks also run from GUI apps without fnm on PATH. Current installs already start with their stable bin/node
        # link; only the older bare "<bin> hook claude-code" form gets this Node. Doctor matches "<bin> hook claude-code", so bin stays unquoted.
        env = "/usr/bin/env CLAUDE_CONFIG_DIR=" + shlex.quote(str(config)) + " "
        prefix = lambda command: env + ("" if re.match(r"/\S*/bin/node ", command) else shlex.quote(node) + " ") + command
        for event, groups in wanted.items():
            hooks.setdefault(event, []).extend({**g, "hooks": [{**h, "command": prefix(h["command"])} for h in g["hooks"]]} for g in groups)
    write(settings_path, json.dumps(settings, indent=2) + "\n")

    # The tracked post-merge and post-rewrite hooks re-run ai/apply after pulls that change ai/.
    if (AI.parent / ".git").exists():
        git = ["git", "-C", str(AI.parent)]
        hooks_path = subprocess.run(git + ["config", "--get", "core.hooksPath"], capture_output=True, text=True).stdout.strip()
        if not hooks_path:
            # Setting core.hooksPath would silently disable hooks already active in the default hooks directory.
            default = AI.parent / subprocess.run(git + ["rev-parse", "--git-path", "hooks"], capture_output=True, text=True, check=True).stdout.strip()
            active = sorted(h.name for h in default.glob("*") if h.is_file() and os.access(h, os.X_OK) and h.suffix != ".sample")
            if active:
                print("Warning: " + str(default) + " has active hooks (" + ", ".join(active) + "), so core.hooksPath is not set and"
                      " the ai/git-hooks pull hooks are not active. Move them to ai/git-hooks, then run: git config core.hooksPath ai/git-hooks")
            else:
                subprocess.run(git + ["config", "core.hooksPath", "ai/git-hooks"], check=True)
        elif hooks_path != "ai/git-hooks":
            print("Warning: core.hooksPath is " + hooks_path + "; the ai/git-hooks pull hooks are not active")
    print("Provisioned " + str(config))
    if backup.exists():
        print("Backup: " + str(backup))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--profile", choices=("work", "personal"), required=True)
    parser.add_argument("--default-model", required=True)
    parser.add_argument("--refresh-third-party", action="store_true", help="replace account copies of third-party skills, backing them up first")
    args = parser.parse_args()
    provision(args.config, args.profile, args.default_model, args.refresh_third_party)
