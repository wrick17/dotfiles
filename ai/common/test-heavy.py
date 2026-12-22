#!/usr/bin/env python3
"""Check the heavy-job limit with sleeps, faked load and a fake System Controller, never real load or the real service."""

import fcntl
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
HEAVY = Path(__file__).resolve().with_name("heavy")
loader = importlib.machinery.SourceFileLoader("heavy", str(HEAVY))
heavy = importlib.util.module_from_spec(importlib.util.spec_from_loader("heavy", loader))
loader.exec_module(heavy)
NO_SERVICE = "http://127.0.0.1:1"  # refuses connections, like a machine without the service
# Runs the wrapper as its own process, with fast polling and whatever else a test fakes first.
RUNNER = """
import importlib.machinery, importlib.util, sys
sys.dont_write_bytecode = True
loader = importlib.machinery.SourceFileLoader("heavy", sys.argv[1])
heavy = importlib.util.module_from_spec(importlib.util.spec_from_loader("heavy", loader))
loader.exec_module(heavy)
heavy.POLL = 0.05
exec(sys.argv[2])
sys.exit(heavy.run(sys.argv[3:]))
"""


class FakeService:
    """Answers with reply(path, body, number of earlier calls to that path) -> (status, object), and records every request."""

    def __init__(self, reply):
        self.calls = calls = []
        lock = threading.Lock()

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                with lock:
                    earlier = sum(path == self.path for path, _ in calls)
                    calls.append((self.path, body))
                    status, answer = reply(self.path, body, earlier)
                data = json.dumps(answer).encode()
                try:
                    self.send_response(status)
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                except OSError:
                    pass  # the wrapper stopped waiting for this answer

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()

    def bodies(self, path):
        return [body for called, body in self.calls if called == path]


class HeavyTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        self.env = {k: v for k, v in os.environ.items() if k != "AGENT_HEAVY"} | {
            "AGENT_HEAVY_DIR": str(self.dir), "SHELL": "/bin/sh", "SYSTEM_CONTROLLER_URL": NO_SERVICE}

    def service(self, reply):
        service = FakeService(reply)
        self.addCleanup(service.close)
        self.env["SYSTEM_CONTROLLER_URL"] = service.url
        return service

    def start(self, *args, fake="", **kw):
        return subprocess.Popen([sys.executable, "-c", RUNNER, str(HEAVY), fake, *args], env=self.env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, **kw)

    def finish(self, job):
        out, err = job.communicate(timeout=20)
        return job.returncode, out, err

    def hold_slots(self):
        for slot in range(heavy.SLOTS):
            lock = open(self.dir / str(slot), "a+")
            self.addCleanup(lock.close)
            fcntl.flock(lock, fcntl.LOCK_EX)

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
        self.assertEqual(run("--wait", "5", "--cpu", "2", "--", "sh", "-c", "echo $0 $1", "--wait", "x").stdout, "--wait x\n")
        self.assertEqual(run("printf", "%s ", "--cpu", "--", "y").stdout, "--cpu -- y ")
        self.assertEqual(run("--minutes", "3", input="echo script\n").stdout, "script\n")
        for bad in (["--nope", "true"], ["--cpu", "0", "true"], ["--wait", "nan", "true"], ["--reservation", "x", "true"], []):
            with self.subTest(bad):
                result = run(*bad, input="")
                self.assertEqual((result.returncode, result.stdout), (2, ""))
        # Three levels would deadlock on two slots if nested calls claimed their own.
        self.assertEqual(run(f"{HEAVY} '{HEAVY} echo deep'").stdout, "deep\n")

    def test_slots_follow_load_and_memory(self):
        slot = lambda lock: lock and int(Path(lock.name).name)
        with patch.object(heavy, "LOCKS", self.dir), patch.object(heavy.os, "cpu_count", return_value=8), \
                patch.object(heavy, "memory_critical", return_value=False) as critical, patch.object(heavy.os, "getloadavg") as load:
            load.return_value = (99, 0, 0)
            first = heavy.fallback_slot()
            self.assertEqual(slot(first), 0)  # one job may run whatever the load
            self.assertIsNone(heavy.fallback_slot())
            load.return_value = (1, 0, 0)
            second = heavy.fallback_slot()
            self.assertEqual(slot(second), 1)
            self.assertIsNone(heavy.fallback_slot())  # both slots taken, even on an idle machine
            first.close()
            critical.return_value = True
            self.assertIsNone(heavy.fallback_slot())
            critical.return_value = False
            first = heavy.fallback_slot()
            self.assertEqual(slot(first), 0)
            first.close()
            second.close()

    def test_service_decides_when_the_job_starts(self):
        def reply(path, body, earlier):
            if path == "/claim" and earlier < 3:
                return 200, {"state": "wait", "ticket": 12, "ahead": 2, "why": "needs 4 cores, 1.5 free", "next_free_s": 240,
                             "running": ["#9 claude bun test in ~/x. Note: release build"], "waiting": ["#11 codex tsc in ~/y, high. Note: demo"]}
            return 200, {"state": "run"}

        service = self.service(reply)
        self.env |= {"http_proxy": NO_SERVICE, "HTTP_PROXY": NO_SERVICE, "T3CODE_THREAD_ID": "thread-1", "CLAUDECODE": "1", "CODEX_THREAD_ID": "c"}
        script = "cat $AGENT_HEAVY_DIR/0; echo secret-word >&2; exit 7\n"
        job = self.start("--cpu", "2", "--memory", "1.5", "--minutes", "3", "--high", "--note", " user waits ", "--reservation", "9", stdin=subprocess.PIPE, cwd=self.dir)
        out, err = job.communicate(script, timeout=20)
        self.assertEqual(job.returncode, 7)
        self.assertIn("needs 4 cores, 1.5 free. Ahead of it: 2. Next running job should end in about 4m.\n"
                      "  Running:\n    #9 claude bun test in ~/x. Note: release build\n"
                      "  Waiting ahead of it:\n    #11 codex tsc in ~/y, high. Note: demo\n", err)
        # The job also holds a slot lock, which names only the program.
        self.assertRegex(out, rf"^pid {job.pid} since \S+ in \S+: sh$")
        claims = service.bodies("/claim")
        self.assertEqual(len(claims), 4)
        self.assertTrue(all(claim == claims[0] for claim in claims))
        claim = claims[0]
        self.assertEqual({k: v for k, v in claim.items() if k != "id"}, {
            "pid": job.pid, "folder": os.path.realpath(self.dir), "text": script.strip(), "digest": hashlib.sha256(script.strip().encode()).hexdigest(),
            "agent": "codex", "thread": "thread-1", "cpu": 2, "memory_gb": 1.5, "minutes": 3, "high": True, "note": "user waits", "reservation": 9, "running": False})
        self.assertEqual(service.bodies("/end"), [{"id": claim["id"], "code": 7}])

    def test_long_commands_keep_the_request_small(self):
        service = self.service(lambda path, body, earlier: (200, {"state": "run"}))
        script = "true " + "x" * 300_000
        job = self.start("--note", "n" * 300_000, stdin=subprocess.PIPE)
        job.communicate(script, timeout=20)
        claim = service.bodies("/claim")[0]
        self.assertEqual((claim["high"], len(claim["note"])), (False, 1000))
        self.assertEqual((len(claim["text"]), claim["digest"]), (10_000, hashlib.sha256(script.encode()).hexdigest()))

    def test_jobs_that_never_start(self):
        waiting = {"state": "wait", "ticket": 1, "ahead": 1, "why": "full", "next_free_s": None, "running": []}
        ran = self.dir / "ran"
        for answer, code, expected in (((200, waiting), 75, "Your place is kept for 10 minutes"), ((200, {"state": "cancelled"}), 75, "cancelled"),
                                       ((400, {"error": "unknown reservation 9"}), 2, "unknown reservation 9")):
            with self.subTest(expected):
                service = self.service(lambda path, body, earlier: answer)
                result, out, err = self.finish(self.start("--wait", "0.005", "touch", str(ran)))
                self.assertEqual((result, out), (code, ""))
                self.assertIn(expected, err)
                self.assertEqual("heavy: NOT RUN" in err, code == 75)
                self.assertEqual(service.bodies("/end"), [])
        self.env["SYSTEM_CONTROLLER_URL"] = NO_SERVICE
        self.hold_slots()
        result, _, err = self.finish(self.start("--wait", "0.005", "touch", str(ran)))
        self.assertEqual(result, 75)
        self.assertIn("heavy: NOT RUN", err)
        self.assertNotIn("place is kept", err)
        self.assertFalse(ran.exists())

    def test_failing_service_falls_back_and_learns_about_the_job_later(self):
        # Three bad answers, then the job starts on a slot and reports itself until the service accepts it.
        service = self.service(lambda path, body, earlier: (500, {}) if path == "/claim" and earlier < 5 else (200, {"state": "run"}))
        code, _, _ = self.finish(self.start("sleep", "0.6"))
        self.assertEqual(code, 0)
        claims = service.bodies("/claim")
        self.assertEqual([claim["running"] for claim in claims], [False] * 3 + [True] * 3)
        self.assertEqual({claim["id"] for claim in claims}, {claims[0]["id"]})
        self.assertEqual(service.bodies("/end"), [{"id": claims[0]["id"], "code": 0}])

    def test_a_slow_service_is_not_an_absent_one(self):
        # Two time-outs are not enough for the slots; the third answer decides.
        fake = """
answers = iter([TimeoutError(), TimeoutError(), (200, {"state": "run"})])
def ask(path, body, timeout=2):
    if path == "/claim":
        print("ask", flush=True)
        answer = next(answers)
        if isinstance(answer, Exception):
            raise answer
        return answer
    return 200, {}
heavy.ask = ask
"""
        self.assertEqual(self.finish(self.start("echo", "job", fake=fake))[:2], (0, "ask\nask\nask\njob\n"))

    def test_malformed_replies_count_as_failures(self):
        for extra in ({"running": 1}, {"waiting": "text"}):
            with self.subTest(extra):
                service = self.service(lambda path, body, earlier: (200, {"state": "wait", **extra}))
                self.assertEqual(self.finish(self.start("echo", "job"))[:2], (0, "job\n"))
                self.assertGreaterEqual(len(service.bodies("/claim")), 3)

    def test_exit_codes_of_the_command_are_not_mistaken_for_ours(self):
        service = self.service(lambda path, body, earlier: (200, {"state": "run"}))
        for code in (75, 76):
            result, _, err = self.finish(self.start(f"exit {code}"))
            self.assertEqual(result, 1)
            self.assertIn(f"itself exited {code}", err)
            self.assertNotIn("NOT RUN", err)
        self.assertEqual([body["code"] for body in service.bodies("/end")], [1, 1])

    def test_lock_files_never_show_a_raw_command(self):
        self.hold_slots()
        good = "pid 1 since 12:00:00 in /x y: bun"
        for text, shown in ((good, True), ("pid 1 since 12:00:00 in /x: bun test --token secret", False),
                            ("pid 1 since 12:00:00 in /x: sh -c 'curl -H Auth: secret", False), ("pid 1 since 12:00:00 in /\x1b[2Jsecret: bun", False)):
            with self.subTest(text):
                (self.dir / "0").write_text(text)
                code, _, err = self.finish(self.start("--wait", "0.005", "true"))
                self.assertEqual(code, 75)
                self.assertEqual(good in err, shown)
                self.assertNotIn("secret", err)
        folder = self.dir / "a\x1b\nb"
        folder.mkdir()
        self.env["SYSTEM_CONTROLLER_URL"] = self.service(lambda path, body, earlier: (200, {"state": "run"})).url
        self.env["AGENT_HEAVY_DIR"] = str(self.dir / "free")
        self.assertRegex(self.finish(self.start("cat $AGENT_HEAVY_DIR/0", cwd=folder))[1], r"/a\?\?b: sh$")

    def test_waiting_on_slots_returns_to_the_service(self):
        self.hold_slots()
        service = self.service(lambda path, body, earlier: (500, {}) if earlier < 6 else (200, {"state": "run"}))
        self.assertEqual(self.finish(self.start("echo", "job"))[:2], (0, "job\n"))
        self.assertEqual(len(service.bodies("/claim")), 7)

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

    # Normal while the job waits for its turn, critical once it runs.
    CRITICAL = """
checks = []
def critical():
    if not heavy.started:
        return False
    checks.append(1)
    open(heavy.LOCKS / "checks", "w").write(str(len(checks)))
    return True
heavy.started = False
supervise = heavy.supervise
def start(*args, **kw):
    heavy.started = True
    return supervise(*args, **kw)
heavy.supervise, heavy.memory_critical = start, critical
"""

    def stopped_after(self, expected):
        pid = self.dir / "pid"
        code, _, err = self.finish(self.start(f"sleep 60 & echo $! > {pid}; wait", fake=self.CRITICAL))
        self.assertEqual(code, 76)
        self.assertIn("exit 76", err)
        self.assert_dies(self.wait_for(pid))
        self.assertEqual(int((self.dir / "checks").read_text()), expected)

    def test_lasting_critical_memory_stops_the_whole_job(self):
        self.stopped_after(8)

    def test_second_slot_gives_way_first_without_the_service(self):
        lock = open(self.dir / "0", "a+")
        self.addCleanup(lock.close)
        fcntl.flock(lock, fcntl.LOCK_EX)
        with patch.object(self, "CRITICAL", self.CRITICAL + "heavy.os.getloadavg = lambda: (0, 0, 0)\n"):
            self.stopped_after(3)

    def test_service_picks_the_job_to_stop(self):
        service = self.service(lambda path, body, earlier: (200, {"stop": earlier >= 12}) if path == "/yield" else (200, {"state": "run"}))
        self.stopped_after(15)  # asked from the third check on, and kept running past eight while the answer was no
        self.assertEqual(service.bodies("/end")[0]["code"], 76)

    def test_service_that_lost_its_data_learns_about_the_job_again(self):
        service = self.service(lambda path, body, earlier: (200, {"state": "run"}) if path != "/yield" else (404, {}) if earlier == 0 else (200, {"stop": True}))
        self.stopped_after(4)
        self.assertEqual([claim["running"] for claim in service.bodies("/claim")], [False, True])
        self.assertEqual(service.bodies("/end")[0]["code"], 76)

    def test_silent_service_does_not_keep_a_job_alive(self):
        self.service(lambda path, body, earlier: (500, {}) if path == "/yield" else (200, {"state": "run"}))
        self.stopped_after(8)


if __name__ == "__main__":
    unittest.main()
