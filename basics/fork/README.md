# Fork a running sandbox

Do the expensive setup once, then fork the running sandbox into several copies and try a
different approach in each: best-of-N, evaluations, rollouts.

## What it shows

- `POST /api/v1/sandbox/instances/{id}/fork {"count": N}` copies a running microVM's memory and
  disk into N new sandboxes. Processes keep running in every child (the TypeScript version
  starts a counter before the fork and finds it still counting in each child).
- The parent pauses for well under a second (`parent_stopped_ms`) and is unchanged afterwards.
- Every child is an ordinary sandbox: run commands in it, read its files, stop it.
- Only the person who owns the parent can fork it, and every child counts against your
  concurrent sandbox limit like any start.

Fork is newer than `@sandscale/sdk` 1.0.0 and `sandscale` 1.0.0, so the examples call the REST
route with a few lines of `fetch` / `httpx`.

## Run

```bash
export SANDSCALE_API_KEY=...
node index.ts
python3 main.py
```

## Expected output

```text
forked 2 of 2 children; parent paused 56 ms
4459e65f def solve(x): return x * 2 -> 42 | counter still running at 13
9a1c03d2 def solve(x): return x + x -> 42 | counter still running at 13
parent unchanged -> 21
```

Each child receives a copy of the parent's environment and of anything a command wrote in it
(the API answers a `fork_env_copied` notice); Sandscale Vault values are issued again per child.
