import os
import time

import httpx
from sandscale import Sandscale

# The warm pool policy is set over the REST API (the SDK's generic call works too).
API = os.environ.get("SANDSCALE_BASE_URL", "https://api.sandscale.dev")
TEMPLATE = "builtin:python"


def api(method: str, path: str, body=None):
    r = httpx.request(method, API + path, json=body, timeout=60,
                      headers={"Authorization": f"Bearer {os.environ['SANDSCALE_API_KEY']}"})
    if r.status_code >= 400:
        err = r.json().get("error", {})
        raise RuntimeError(f"{method} {path}: {r.status_code} {err.get('code')}: {err.get('message')}")
    return r.json() if r.content else None


client = Sandscale()
before = api("GET", "/api/v1/sandbox/policy/warm-pool")
print(f"pools before: {before['pools']} (at most {before['max_per_template']} per template)")
others = [{"template": p["template"], "size": p["size"]} for p in before["pools"] if p["template"] != TEMPLATE]
box = None
try:
    # Keep one builtin:python sandbox started ahead of time.
    api("PUT", "/api/v1/sandbox/policy/warm-pool", {"pools": others + [{"template": TEMPLATE, "size": 1}]})
    deadline = time.monotonic() + 240
    idle = 0
    while time.monotonic() < deadline:
        pool = next(p for p in api("GET", "/api/v1/sandbox/policy/warm-pool")["pools"] if p["template"] == TEMPLATE)
        idle = pool.get("idle", 0)
        if idle >= 1:
            break
        time.sleep(5)
    print(f"warm members waiting: {idle}")
    assert idle >= 1, "the pool did not fill within 4 minutes"

    # A plain start of the template claims the waiting member.
    started = time.monotonic()
    box = client.sandboxes.create(template=TEMPLATE, timeout_seconds=300)
    print(f"sandbox {box.id} ready in {time.monotonic() - started:.2f}s")
    run = client.sandboxes.run(box.id, "ls -A /workspace | wc -l", region=box.region)
    print(f"files in /workspace: {run.stdout.strip()} (a clean member)")
finally:
    if box:
        client.sandboxes.stop(box.id, region=box.region)
    api("PUT", "/api/v1/sandbox/policy/warm-pool", {"pools": [{"template": p["template"], "size": p["size"]} for p in before["pools"]]})
    print("pool policy restored")
