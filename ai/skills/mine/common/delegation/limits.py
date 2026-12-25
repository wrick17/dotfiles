#!/usr/bin/env python3
"""Print how each provider's subscription limits are pacing, from `t3 usage limits` (cached, read-only)."""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

RANK = ["spare", "ok", "tight", "out"]


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def state(window, now):
    """(state, percent of the window elapsed or None). None state: the window has reset since the last check."""
    used, reset, minutes = window["usedPercent"], window.get("resetsAt"), window.get("windowDurationMins")
    if reset and when(reset) <= now:
        return None, None
    elapsed = 100 - (when(reset) - now).total_seconds() / 60 / minutes * 100 if reset and minutes else None
    if used >= 98:
        return "out", elapsed
    # Session windows refill within hours, so only their remaining share matters, not their pace.
    if window["kind"] == "session" or elapsed is None:
        return ("tight" if used >= 80 else "ok" if used >= 50 else "spare"), elapsed
    projected = used / max(elapsed, 10) * 100
    return ("tight" if used >= 90 or (used >= 30 and projected > 100) else "spare" if projected < 70 else "ok"), elapsed


def report(data, now):
    lines = []
    for account in data["accounts"]:
        limits = account.get("limits") or {}
        # Model-specific windows (such as Fable's) say nothing about the rest of the plan.
        windows = [w for w in limits.get("windows", []) if w["id"] in ("primary", "secondary", "five_hour", "seven_day", "monthly_spend")]
        parts, states = [], []
        for w in windows:
            s, elapsed = state(w, now)
            if s is None:
                parts.append(f"{w['label']} has reset since the check")
                continue
            states.append(s)
            pace = f" with {elapsed:.0f}% of the window gone" if elapsed is not None else ""
            parts.append(f"{w['label']} {w['usedPercent']:.0f}% used{pace}" + (f", resets {w['resetsAt'][:16]}Z" if w.get("resetsAt") else ""))
        verdict = max(states, key=RANK.index) if states else "unknown"
        age = f"; checked {(now - when(limits['checkedAt'])).total_seconds() / 60:.0f} min ago" if limits.get("checkedAt") else ""
        credits = limits.get("resetCredits") or {}
        reset = f"; {credits['availableCount']} reset credit, next expires {(credits.get('nextExpiresAt') or 'unknown')[:16]}Z" if credits.get("availableCount") else ""
        lines.append(f"{account['displayName']}: {verdict} ({'; '.join(parts) or 'no limits reported'}{age}{reset})")
    return lines


def self_test():
    now = when("2026-12-25T06:00:00Z")
    week = lambda used, reset: {"kind": "weekly", "usedPercent": used, "resetsAt": reset, "windowDurationMins": 10080}
    late, early = "2026-12-26T22:00:00Z", "2026-12-31T20:00:00Z"
    assert state(week(89, late), now)[0] == "tight"
    assert state(week(16, late), now)[0] == "spare"
    assert state(week(70, late), now)[0] == "ok"
    assert state(week(99, late), now)[0] == "out"
    assert state(week(5, early), now)[0] == "spare"  # early in the week, small use is not a trend
    assert state(week(89, "2026-12-25T05:00:00Z"), now)[0] is None
    assert state({"kind": "session", "usedPercent": 85}, now)[0] == "tight"
    print("ok")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
        sys.exit()
    cli = os.environ.get("T3CODE_CLI_PATH") or os.path.expanduser("~/.t3/bin/t3")
    try:
        out = subprocess.run([cli, "usage", "limits"], capture_output=True, text=True, timeout=30, check=True).stdout
        print("\n".join(report(json.loads(out), datetime.now(timezone.utc))))
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Limits unavailable ({type(error).__name__}); use the normal roles")
