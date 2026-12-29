#!/usr/bin/python3
"""Ardia tab.opened hook: move a tab that an agent opened into the window's "Agents" group.
Ardia marks tabs opened through `ardia browse` or its MCP server with openedBy; the user's own tabs have none."""

import json
import os
from pathlib import Path
import subprocess
import time

ARDIA = str(Path.home() / ".local/bin/ardia")


def ardia(*args):
    return subprocess.run([ARDIA, *args], capture_output=True, text=True, check=True, timeout=10).stdout


def opened_by_agent(tab):
    tabs = json.loads(ardia("--session", "agents-group", "browse", "tab", "list", "--json"))["data"]["tabs"]
    return any(t["appTabId"] == tab and t["openedBy"] for t in tabs)


def move_to_agents(tab, window, profile):
    # By id: Ardia refuses a name that two groups share.
    for group in json.loads(ardia("groups", "--json")):
        if (group["name"], group["window"], group["profile"], group["pinned"]) == ("Agents", window, profile, False):
            if tab not in group["tabs"]:
                ardia("tabs", "move", tab, "--group", group["id"])
            return
    ardia("groups", "create", tab, "--name", "Agents", "--unpinned", "--collapsed")


def retry(step, *args, tries):
    """Ardia's control socket resets connections for a second or so at times; each try re-reads the state first."""
    for left in reversed(range(tries)):
        try:
            return step(*args)
        except (subprocess.SubprocessError, ValueError, TypeError):
            if not left:
                raise
            time.sleep(0.5)


def main():
    tab, window, profile = (os.environ[f"ARDIA_{key}"] for key in ("TAB_ID", "WINDOW_ID", "PROFILE"))
    for _ in range(3):  # the openedBy mark can land just after the event
        if retry(opened_by_agent, tab, tries=6):
            retry(move_to_agents, tab, window, profile, tries=12)
            return
        time.sleep(0.3)


if __name__ == "__main__":
    main()
