#!/usr/bin/env python3
"""Check the heavy-job limit with sleeps and faked load, never real load."""

import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
HEAVY = Path(__file__).resolve().with_name("heavy")
loader = importlib.machinery.SourceFileLoader("heavy", str(HEAVY))
heavy = importlib.util.module_from_spec(importlib.util.spec_from_loader("heavy", loader))
loader.exec_module(heavy)


class HeavyTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        self.env = {k: v for k, v in os.environ.items() if k != "AGENT_HEAVY"} | {"AGENT_HEAVY_DIR": str(self.dir), "SHELL": "/bin/sh"}

    def hook(self, text):
        result = subprocess.run([str(HEAVY), "--hook"], input=text, capture_output=True, text=True, env=self.env)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        return result.stdout

    def test_hook_refuses_heavy_commands_and_fails_open(self):
        for command in (
            "bun test a.test.js",
            "cd x && rtk proxy timeout 300 bunx tsc -p .",
            "HOME=\"$d\" TMPDIR='/t' npm run test:unit",
            "rtk proxy sh -c 'for n in a b; do bun test \"$n\"; done'",
            "node node_modules/typescript/bin/tsc --noEmit",
            "for i in 1 2 3; do (bun test a.test.js > $i.log 2>&1) & done; wait",
            "for s in 1 2; do bun fuzz.mjs $s & done\nwait",
            "bun fuzz.mjs 1 & bun fuzz.mjs 2 &\nwait",
            "printf '%s\\n' a b | xargs -P 4 -I {} sh -c 'node {}'",
        ):
            with self.subTest(command):
                output = json.loads(self.hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})))["hookSpecificOutput"]
                self.assertEqual((output["hookEventName"], output["permissionDecision"]), ("PreToolUse", "deny"))
                self.assertIn(str(HEAVY), output["permissionDecisionReason"])
        for command in (
            "git status && git log --oneline",
            "rg 'vitest|jest' package.json; cat rstest.config.ts",
            "grep -n 'a\\|rstest' x",
            "git commit -m 'Fix bun test, run `bun test a.test.js`'",
            "tsc --version",
            "bun run dev & P=$!; sleep 1; kill $P; wait $P",
            "curl a 2>&1 | tail; wait",
            f"{HEAVY} <<'HEAVY'\nbun test a.test.js\nHEAVY",
        ):
            with self.subTest(command):
                self.assertEqual(self.hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})), "")
        for broken in ("", "[]", '{"tool_input": {}}', '{"tool_input": {"command": 1}}'):
            self.assertEqual(self.hook(broken), "")

    def test_run_passes_through_input_forms_exit_codes_and_nesting(self):
        run = lambda *args, **kw: subprocess.run([str(HEAVY), *args], capture_output=True, text=True, env=self.env, timeout=20, **kw)
        self.assertEqual(run("sh", "-c", "echo \"$1\"; exit 7", "x", "a b").stdout, "a b\n")
        self.assertEqual(run("sh", "-c", "exit 7").returncode, 7)
        self.assertEqual(run("echo a; echo b").stdout, "a\nb\n")
        self.assertEqual(run(input="echo \"it's\"\nnice\n").stdout.split()[0], "it's")
        self.assertGreaterEqual(int(run("ps -o nice= -p $$").stdout), 10)
        self.assertEqual(run("no-such-program-x", "a").returncode, 127)
        # Three levels would deadlock on two slots if nested calls claimed their own.
        self.assertEqual(run(f"{HEAVY} '{HEAVY} echo deep'").stdout, "deep\n")

    def test_slots_follow_load_and_memory(self):
        with patch.object(heavy, "LOCKS", self.dir), patch.object(heavy.os, "cpu_count", return_value=8), \
                patch.object(heavy, "memory_critical", return_value=False) as critical, patch.object(heavy.os, "getloadavg") as load:
            load.return_value = (99, 0, 0)
            slot, first = heavy.claim()
            self.assertEqual(slot, 0)  # one job may run whatever the load
            self.assertIsNone(heavy.claim())
            load.return_value = (1, 0, 0)
            slot, second = heavy.claim()
            self.assertEqual(slot, 1)
            self.assertIsNone(heavy.claim())  # both slots taken, even on an idle machine
            first.close()
            critical.return_value = True
            self.assertIsNone(heavy.claim())
            critical.return_value = False
            slot, first = heavy.claim()
            self.assertEqual(slot, 0)
            first.close()
            second.close()

    def alive(self, pid):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        return True

    def assert_dies(self, pid):
        deadline = time.time() + 5
        while self.alive(pid) and time.time() < deadline:
            time.sleep(0.05)
        self.assertFalse(self.alive(pid))

    def wait_for(self, path):
        deadline = time.time() + 10
        while not (path.exists() and path.read_text().strip()):
            self.assertLess(time.time(), deadline)
            time.sleep(0.05)
        return int(path.read_text())

    def test_terminating_the_wrapper_stops_the_whole_job_and_frees_the_slot(self):
        pid = self.dir / "pid"
        job = subprocess.Popen([str(HEAVY), f"sleep 60 & echo $! > {pid}; wait"], env=self.env, stderr=subprocess.DEVNULL)
        inner = self.wait_for(pid)
        job.send_signal(signal.SIGTERM)
        self.assertEqual(job.wait(timeout=10), 128 + signal.SIGTERM)
        self.assert_dies(inner)
        self.assertEqual(subprocess.run([str(HEAVY), "true"], env=self.env, timeout=20).returncode, 0)

    def test_lasting_critical_memory_stops_the_whole_job(self):
        pid = self.dir / "pid"
        states = iter([False])  # normal when the job starts, critical afterwards
        with patch.object(heavy, "LOCKS", self.dir), patch.object(heavy, "POLL", 0.1), patch.object(heavy.os, "nice"), \
                patch.object(heavy, "memory_critical", side_effect=lambda: next(states, True)), \
                patch.dict(os.environ, self.env, clear=True):
            before = {s: signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)}
            try:
                code = heavy.run([f"sleep 60 & echo $! > {pid}; wait"])
            finally:
                for sig, handler in before.items():
                    signal.signal(sig, handler)
        self.assertEqual(code, 75)
        self.assert_dies(self.wait_for(pid))


if __name__ == "__main__":
    unittest.main()
