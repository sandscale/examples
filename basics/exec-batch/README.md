# Several commands at once

Run test shards in parallel inside one sandbox and get every exit code and output back in one
answer.

## What it shows

- `POST .../exec/batch {"commands": [...]}` starts up to 64 commands and waits for all of them.
- At most the sandbox's parallelism run at once (2 per vCPU, at least 2, at most 16;
  `max_parallel` lowers it). This example asks for 2 vCPUs, so four 2-second shards finish in
  about 4 seconds instead of 8.
- Results come back in order with `exit_code`, `duration_ms`, `stdout` and `stderr`, plus the
  counts `succeeded`, `failed` and `not_started`. `fail_fast` stops the rest after a failure;
  `"wait": false` returns a `batch_id` to read later.

Batches are newer than `@sandscale/sdk` 1.0.0, so this example calls the route with `fetch`.

## Run

```bash
export SANDSCALE_API_KEY=...
node index.ts
```

## Expected output

```text
shard 1: exit 0 in 2061 ms
shard 2: exit 0 in 2058 ms
shard 3: exit 1 in 2063 ms (AssertionError: 2 != 3)
shard 4: exit 0 in 2060 ms
3 passed, 1 failed, 4 at a time, 2.9s wall clock
```
