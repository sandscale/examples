# Background jobs

Start something long (a training run, a crawl, a dev server, a migration) in a sandbox, get
control back immediately, and check on it whenever you like.

## What it shows

- `start_process` returns at once with a `process_id`; the process, its log and its exit code
  live in the sandbox.
- `process_logs(..., offset=)` reads only what is new since the last read (`next_offset`).
- `list_processes` and `kill_process` to see and stop it.

The sandbox's time to live (`timeout_seconds`) bounds how long a job can run; set it to what the
job needs, and stop the sandbox when you are done with it.

## Run

```bash
export SANDSCALE_API_KEY=...
python3 main.py
```

## Expected output

```text
started p1a2b3c4d (pid 412); the call returned at once
running: 3 new lines, last: processed batch 3
running: 3 new lines, last: processed batch 6
running: 3 new lines, last: processed batch 9
running processes: ['p1a2b3c4d']
stopped: True
final state: exited
```
