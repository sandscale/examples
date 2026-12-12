# Parallel experiments, one sandbox each

Try several approaches to one task at the same time, each in its own sandbox, and keep the best.
The pattern behind best-of-N agents, evaluations and "try two approaches to one ticket".

## What it shows

- `Promise.all` over `sandboxes.create`: three microVMs start concurrently, labelled with the
  experiment they run (`labels` show up in the console and in lists).
- Each experiment gets the same harness and its own solution; results are compared at the end.
- Each sandbox is stopped in `finally` as soon as its experiment ends, whatever happened.
- Your plan caps how many sandboxes run at once. When the cap is reached, `create` fails with
  `sandscale_limit_reached` (402); `createWhenFree` waits for a slot, so the experiments queue
  instead of failing.

To start N copies of one prepared sandbox instead of N fresh ones, see [fork](../../basics/fork).

## Run

```bash
export SANDSCALE_API_KEY=...
node index.ts
```

## Expected output

```text
iterative        0.00 ms  (sandbox 4f1c..., stopped)
memoized         0.02 ms  (sandbox 9a0e..., stopped)
naive-recursion  212.40 ms  (sandbox 1b7d..., stopped)
winner: iterative
```
