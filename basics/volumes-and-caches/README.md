# Volumes and dependency caches

Keep files between sandboxes with a volume, and skip reinstalling dependencies with a cache
keyed by your lockfile.

## What it shows

- **Volumes.** `volumes.create`, `attach_volume` at a mount path (read-write by one sandbox at a
  time, read-only by any number), `detach_volume` (commits the new version first), then a new
  sandbox attaches the volume read-only and reads what the first one wrote.
- **Caches.** One sandbox with `network="allowlist"` runs `npm install` and `save_cache`s
  `node_modules` under a key the server computes from `package-lock.json` (and the image). A
  second sandbox with no network at all `restore_cache`s it and runs the code.
- Volumes and caches are shared inside your organization and region, never across
  organizations, and count toward your storage allowance. The example deletes its volume; the
  cache expires on its own.

## Run

```bash
export SANDSCALE_API_KEY=...
python3 main.py
```

## Expected output

```text
volume 0c4e...-... created
wrote /workspace/notes/first-run.txt and detached (committed)
a new sandbox reads the volume: ['2026-12-12T14:01:02Z', 'kept']
npm install (network allowlist): exit 0
cache saved: saved=True exists=False size=4014 bytes
cache restored without network: hit=True
is-number(7): true
volume deleted
```

`network="allowlist"` needs a plan with network and the `npm` egress preset in your sandbox
policy.
