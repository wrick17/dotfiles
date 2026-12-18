#!/usr/bin/env python3
"""Check session-temp.sh ownership cleanup against a disposable temp root."""

import fcntl
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import time
import unittest


SCRIPT = Path(__file__).with_name("session-temp.sh")
DEAD_PID = 999999  # above macOS and Linux default pid_max, so never a running process
OLD_START = "Mon Jan 1 00:00:00 2026"


def age(path):
    old = time.time() - 8 * 86400
    for entry in [path, *path.rglob("*")]:
        os.utime(entry, (old, old), follow_symlinks=False)


def start_time(pid):
    # The form the script stores: C locale, UTC, single-spaced.
    out = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True,
                         env={**os.environ, "LC_ALL": "C", "TZ": "UTC"}).stdout
    return " ".join(out.split())


class SessionTempTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)  # background deletes may still run
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.claude = self.base / f"claude-{os.getuid()}" / "project"
        self.claude.parent.mkdir(mode=0o700)  # Claude creates its root at startup
        self.config = self.base / "config"
        (self.config / "sessions").mkdir(parents=True)
        # HOME too, so the script's default ~/.claude registry is the fixture's, not the machine's.
        (self.base / "home").mkdir()
        self.env = {**os.environ, "SESSION_TEMP_BASE": str(self.base), "CLAUDE_CONFIG_DIR": str(self.config),
                    "HOME": str(self.base / "home")}
        # Register the machine's running claude processes, as Claude does, so they do not look like booting resumes.
        listing = subprocess.run(["ps", "-axo", "pid=,comm="], capture_output=True, text=True).stdout
        for line in listing.splitlines():
            pid, _, comm = line.strip().partition(" ")
            if comm.strip().rsplit("/", 1)[-1] == "claude":
                self.register(int(pid), "other")

    def register(self, pid, session_id, start=None, config=None):
        entry = {"pid": pid, "sessionId": session_id, "procStart": start or start_time(pid)}
        ((config or self.config) / "sessions" / f"{pid}.json").write_text(json.dumps(entry))

    def hook(self, runtime, environment=None, **event):
        result = subprocess.run(["bash", str(SCRIPT), runtime], input=json.dumps(event), capture_output=True, text=True,
                                env={**self.env, **(environment or {})})
        self.assertEqual(result.returncode, 0)
        return result.stdout

    def owner(self, runtime):
        """A command named after the runtime, which the script takes as the owning agent process."""
        owner = self.base / "bin" / runtime
        if not owner.exists():
            owner.parent.mkdir(exist_ok=True)
            owner.symlink_to("/bin/bash")
        return str(owner)

    def as_owner(self, runtime, *events):
        """Run events in order from one long-lived owner process."""
        steps = []
        for index, event in enumerate(events):
            if isinstance(event, str):
                steps.append(event)
                continue
            (self.base / f"event{index}.json").write_text(json.dumps(event))
            steps.append(f"bash {shlex.quote(str(SCRIPT))} {runtime} < {shlex.quote(str(self.base / f'event{index}.json'))}")
        command = "; ".join(steps) + "; :"  # the trailing no-op stops bash from exec-ing the last step
        result = subprocess.run([self.owner(runtime), "-c", command], capture_output=True, text=True, env=self.env)
        self.assertEqual(result.returncode, 0)
        return result.stdout

    def session(self, name, pid=None, start="", config=None):
        folder = self.claude / name
        folder.mkdir(parents=True)
        if pid is not None:
            (folder / ".session-owner").write_text(f"{pid}\n{start}\n{config or self.config}\n")
        return folder

    def sweep(self, environment=None):
        self.hook("claude", environment, hook_event_name="SessionStart", session_id="current", source="startup")

    def assert_removed(self, *folders):
        for _ in range(100):
            if not any(folder.exists() for folder in folders):
                return
            time.sleep(0.05)
        for folder in folders:
            self.assertFalse(folder.exists(), folder)

    def test_session_end_preserves_folder_and_marker(self):
        # Claude creates its folder lazily, so SessionStart creates it from the cwd slug.
        own = self.base / f"claude-{os.getuid()}" / "-work-my-app" / "current"
        marker = own / ".session-owner"
        scratch = own / "scratch"
        start = {"hook_event_name": "SessionStart", "session_id": "current", "source": "startup", "cwd": "/work/my.app"}
        end = {"hook_event_name": "SessionEnd", "session_id": "current"}
        for reason in ("logout", "other", None):
            with self.subTest(reason=reason):
                snapshot = self.base / "before-end"
                self.as_owner("claude", start, f"printf notes > {shlex.quote(str(scratch))}",
                              f"cp -pR {shlex.quote(str(own))} {shlex.quote(str(snapshot))}",
                              end if reason is None else {**end, "reason": reason})
                for path in (own, scratch, marker):
                    before = snapshot / path.relative_to(own)
                    self.assertEqual(path.stat().st_mtime, before.stat().st_mtime, path)
                    if path.is_file():
                        self.assertEqual(path.read_bytes(), before.read_bytes())
                shutil.rmtree(snapshot)

        dead = self.session("dead", DEAD_PID, OLD_START)
        age(dead)
        self.hook("claude", **{**end, "session_id": "dead", "reason": "other"})
        self.assertTrue((dead / ".session-owner").is_file())

    def test_resume_from_another_process_keeps_scratch_and_reclaims_marker(self):
        folder = self.session("current")
        start = {"hook_event_name": "SessionStart", "session_id": "current"}
        end = {"hook_event_name": "SessionEnd", "session_id": "current", "reason": "other"}
        scratch = folder / "scratch"
        marker = folder / ".session-owner"
        first_pid = self.as_owner("claude", start, 'printf "%s\\n" "$$"',
                                  f"printf notes > {shlex.quote(str(scratch))}", end).strip()
        self.assertEqual(marker.read_text().splitlines()[0], first_pid)
        second_pid = self.as_owner("claude", start, 'printf "%s\\n" "$$"').strip()
        self.assertNotEqual(first_pid, second_pid)
        self.assertEqual(scratch.read_text(), "notes")
        self.assertEqual(marker.read_text().splitlines()[0], second_pid)

    def test_resume_that_cannot_get_the_lock_still_keeps_its_folder(self):
        resumed = self.session("resumed", DEAD_PID, OLD_START)
        age(resumed)
        with (self.claude.parent / ".session-temp.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)  # another start's long sweep holds the lock past the 2 s wait
            self.as_owner("claude", {"hook_event_name": "SessionStart", "session_id": "resumed"})
        self.sweep()
        time.sleep(0.5)  # a delete would run in the background
        self.assertTrue((resumed / ".session-owner").is_file())

    def test_live_owner_refreshes_marker(self):
        folder = self.session("current")
        marker = shlex.quote(str(folder / ".session-owner"))
        old = self.base / "old-time"
        old.touch()
        age(old)
        start = {"hook_event_name": "SessionStart", "session_id": "current"}
        began = time.time()
        before = self.as_owner("claude", start, f"touch -r {shlex.quote(str(old))} {marker}",
                               f"cat {marker}", start)
        self.assertEqual((folder / ".session-owner").read_text(), before)
        self.assertGreaterEqual((folder / ".session-owner").stat().st_mtime, int(began))

    def test_session_start_reclaims_only_folders_of_dead_owners_in_any_locale(self):
        me = os.getpid()
        dead = self.session("dead", DEAD_PID, OLD_START)
        reused = self.session("reused", me, OLD_START)
        live = self.session("live", me, start_time(me))
        # A new live process resumed this session under another known account dir and has not claimed it yet.
        other = self.base / "other-config"
        (other / "sessions").mkdir(parents=True)
        for entry in (self.config / "sessions").iterdir():  # so only the missing resume entry can tell
            (other / "sessions" / entry.name).write_bytes(entry.read_bytes())
        resumed = self.session("resumed", DEAD_PID, OLD_START, other)
        self.register(me, "resumed")
        unmarked = self.session("unmarked")
        outside = self.base / "outside" / "victim"  # a slug dir symlinked out of the root
        outside.mkdir(parents=True)
        (outside / ".session-owner").write_text(f"{DEAD_PID}\n{OLD_START}\n{self.config}\n")
        project_link = self.claude.parent / "link"
        project_link.symlink_to(outside.parent)
        session_link = self.claude / "link"
        session_link.symlink_to(outside)
        self.session("current")
        for folder in (dead, reused, live, resumed, unmarked, outside, self.claude / "current"):
            age(folder)
        # The live marker was written in C/UTC; a hook in another locale and zone must still match it.
        self.sweep({"LC_ALL": "fr_FR.UTF-8", "TZ": "Asia/Tokyo"})
        self.assert_removed(dead, reused)
        for kept in (live, resumed, unmarked, project_link, session_link, outside / ".session-owner", self.claude / "current"):
            self.assertTrue(kept.exists(), kept)

    def test_sweep_keeps_recent_dead_owner_folders(self):
        recent = self.session("recent", DEAD_PID, OLD_START)
        nested = self.session("nested", DEAD_PID, OLD_START)
        recent_marker = self.session("recent-marker", DEAD_PID, OLD_START)
        nested_file = nested / "sub" / "x"
        nested_file.parent.mkdir()
        nested_file.touch()
        (recent_marker / "old-file").touch()
        age(nested)
        age(recent_marker)
        nested_file.touch()
        (recent_marker / ".session-owner").touch()
        self.sweep()
        for kept in (recent, nested_file, recent_marker):
            self.assertTrue(kept.exists(), kept)

    def test_unregistered_claude_process_blocks_the_sweep(self):
        dead = self.session("dead", DEAD_PID, OLD_START)
        age(dead)
        self.session("current")
        booting = subprocess.Popen([self.owner("claude"), "-c", "read -r stop; :"], stdin=subprocess.PIPE)
        self.addCleanup(booting.stdin.close)
        self.addCleanup(booting.wait)
        self.addCleanup(booting.kill)
        self.register(booting.pid, "other", OLD_START)  # stale entry from an earlier process with this PID
        self.sweep()
        self.assertTrue(dead.exists())
        booting.kill()
        booting.wait()
        self.sweep()
        self.assert_removed(dead)

    def test_sweep_touches_only_its_own_trash(self):
        root = self.claude.parent
        dead = self.session("dead", DEAD_PID, OLD_START)
        age(dead)
        self.session("current")
        # Unmarked folders that only look like trash, including the name a fixed trash path would use.
        lookalikes = [root / ".trash-valuable", root / ".trash.valuable", root / ".trash-dead", root / ".trash"]
        for folder in lookalikes:
            folder.mkdir()
            (folder / "keep").touch()
        leftover = root / ".trash.leftover"  # a container from a delete that did not finish
        leftover.mkdir()
        (leftover / ".session-temp-trash").touch()
        self.sweep()
        self.assert_removed(dead, leftover)
        time.sleep(0.5)
        for folder in lookalikes:
            self.assertEqual([entry.name for entry in folder.iterdir()], ["keep"], folder)

    def test_unsafe_session_id_deletes_nothing(self):
        dead = self.session("dead", DEAD_PID, OLD_START)
        age(dead)
        self.hook("claude", hook_event_name="SessionStart", session_id="../project", cwd="/work/my.app")
        self.assertTrue(dead.exists())

    def test_codex_start_names_the_folder_and_end_preserves_it(self):
        output = self.as_owner("codex", {"hook_event_name": "SessionStart", "session_id": "019a-codex", "source": "startup"},
                               {"hook_event_name": "SessionEnd", "session_id": "019a-codex", "reason": "other"})
        folder = self.base / f"codex-{os.getuid()}" / "019a-codex"
        self.assertIn(f"Session temp folder: {folder}", output)
        self.assertIn("persists across turns", output)
        self.assertNotIn("deleted when the session ends", output)
        self.assertTrue((folder / ".session-owner").is_file())

    def test_codex_start_leaves_a_symlinked_session_folder_alone(self):
        outside = self.base / "outside"
        outside.mkdir()
        marker = outside / ".session-owner"
        owner = f"{DEAD_PID}\n{OLD_START}\n{self.config}\n"
        marker.write_text(owner)
        age(outside)
        before = marker.stat().st_mtime
        root = self.base / f"codex-{os.getuid()}"
        root.mkdir(mode=0o700)
        (root / "019a-codex").symlink_to(outside)
        self.as_owner("codex", {"hook_event_name": "SessionStart", "session_id": "019a-codex"})
        self.assertEqual(marker.stat().st_mtime, before)
        self.assertEqual(marker.read_text(), owner)

    def test_codex_sweep_respects_other_processes_and_retention(self):
        root = self.base / f"codex-{os.getuid()}"
        dead, recent = root / "dead", root / "recent"
        for folder in (dead, recent):
            folder.mkdir(parents=True)
            (folder / ".session-owner").write_text(f"{DEAD_PID}\n{OLD_START}\n{self.config}\n")
        age(dead)

        # Hide pre-existing Codex processes from the sweep guard, while using real fixture processes.
        codex = self.owner("codex")
        ps = shutil.which("ps")
        listing = subprocess.check_output([ps, "-axo", "pid=,comm="], text=True)
        existing = [pid for pid, comm in (line.split(maxsplit=1) for line in listing.splitlines())
                    if Path(comm).name == "codex"]
        if existing:
            wrapper = self.base / "bin" / "ps"
            pattern = "|".join(existing)
            wrapper.write_text(f"#!/bin/sh\nif [ \"$*\" = '-axo pid=,comm=' ]; then\n"
                               f"  {shlex.quote(ps)} \"$@\" | awk '$1 !~ /^({pattern})$/'\n"
                               f"else\n  exec {shlex.quote(ps)} \"$@\"\nfi\n")
            wrapper.chmod(0o700)
            self.env["PATH"] = f"{wrapper.parent}:{self.env['PATH']}"

        other = subprocess.Popen([codex, "-c", "read -r stop; :"], stdin=subprocess.PIPE)
        start = {"hook_event_name": "SessionStart", "session_id": "current"}
        try:
            self.as_owner("codex", start)
            self.assertTrue(dead.exists())
        finally:
            other.communicate(b"stop\n", timeout=5)
        self.as_owner("codex", start)
        self.assert_removed(dead)
        self.assertTrue(recent.exists())


if __name__ == "__main__":
    unittest.main()
