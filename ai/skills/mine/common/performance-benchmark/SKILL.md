---
name: performance-benchmark
description: Steps for running a performance benchmark alone on the machine and for pausing while another thread runs one. Use before any performance benchmark, when another thread announces a benchmark, or when `~/.local/state/benchmark-notice` exists before heavy work.
---

# Performance benchmark

A benchmark needs the whole machine to itself. Machine load in `global.md` defines heavy work and the notice file, `~/.local/state/benchmark-notice`.

## Run a benchmark

1. Create the notice file without overwriting an existing one (`set -C` in the shell). If one exists, that benchmark goes first: wait for its thread's done message, then try again.
2. List the threads of this machine with `t3_thread_list` (`allProjects: true`, `includeSubagents: true`, statuses `preparing`, `queued`, `starting`, `running` and `waiting`, every page). Take each top-level thread, plus the top-level parent of each sub-agent, and leave out your own. Idle threads get no message, because a message wakes them.
3. Send each one a `t3_thread_send` message with `mode: "auto"`: you need the full machine, what you will run, how long you expect it to take, your thread link, and that they must reply `clear`, or `busy until <time>` and then `clear`.
4. Wait until every thread has replied `clear`. End your turn, and set a background `sleep` to wake you at the latest estimate, or after 5 minutes for a thread that has not replied. When it fires, read each thread that is still missing. Count it as clear once it and its sub-agents run nothing heavy; otherwise wait again.
5. Update the end time in the notice file and run the benchmark. If it will run past the estimate, update the file and send the new estimate.
6. When it finishes, fails, or is cancelled, delete the notice file and tell the same threads that you are done and they can continue.

## Pause for another benchmark

1. Start no new heavy work, and pass the pause on to your sub-agents. Let heavy work that already runs finish.
2. Reply `clear` when neither you nor your sub-agents run heavy work. Until then, reply `busy until <time>`, and send `clear` as soon as it ends.
3. Continue with work that is not heavy. If none is left, end your turn; the done message wakes you. Set a background `sleep` for the estimated end in case it never comes.
4. Resume heavy work, and tell your sub-agents, on the done message. If the estimate passes without one, read the benchmark thread: keep waiting while it still runs, and resume if it has stopped.

Pause the same way when you find the notice file before heavy work. If its end time has passed and its thread has stopped, delete the file and continue.

A sub-agent that needs a benchmark asks its parent, and the top-level thread follows these steps. Outside T3 Code, use only the notice file.
