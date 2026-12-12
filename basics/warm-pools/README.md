# Warm pools

Keep sandboxes of a template started ahead of time so the next start is a claim, not a boot.

## What it shows

- `PUT /api/v1/sandbox/policy/warm-pool {"pools": [{"template": "builtin:python", "size": 1}]}`
  sets the organization's pools (an administrator's setting, audited).
- `GET /api/v1/sandbox/policy/warm-pool` reports each pool's waiting members (`idle`) and the
  bounds (`max_per_template`, `max_per_org`, `idle_ttl_seconds`).
- A plain `create` of that template claims the oldest waiting member after checking it is
  clean; it then belongs to you and ends like any sandbox. A member is never listed or
  reachable before it is claimed, and never returned to a pool.
- The example puts the organization's pool policy back the way it found it.

## Run

```bash
export SANDSCALE_API_KEY=...   # a key of a person who may change sandbox policy
python3 main.py
```

## Expected output

```text
pools before: [] (at most 4 per template)
warm members waiting: 1
sandbox 2e8af51c-... ready in 0.4s
files in /workspace: 0 (a clean member)
pool policy restored
```

Warm members count toward your organization's sandboxes while they wait (up to 30 minutes).
