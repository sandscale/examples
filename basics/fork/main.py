import os
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
from sandscale import Sandscale

# Fork is newer than sandscale 1.0.0, so it is called over the REST API here.
API = os.environ.get("SANDSCALE_BASE_URL", "https://api.sandscale.dev")


def api(method: str, path: str, body=None):
    r = httpx.request(method, API + path, json=body, timeout=120,
                      headers={"Authorization": f"Bearer {os.environ['SANDSCALE_API_KEY']}"})
    if r.status_code >= 400:
        err = r.json().get("error", {})
        raise RuntimeError(f"{method} {path}: {r.status_code} {err.get('code')}: {err.get('message')}")
    return r.json() if r.content else None


client = Sandscale()
parent = client.sandboxes.create(template="builtin:python", timeout_seconds=300)
children = []

try:
    client.sandboxes.write_file(parent.id, "/workspace/solution.py", "def solve(x): return x\n", region=parent.region)
    fork = api("POST", f"/api/v1/sandbox/instances/{parent.id}/fork", {"count": 2})
    children = [c["id"] for c in fork["children"] if c.get("id")]
    print(f"forked {fork['started']} of {fork['requested']} children; parent paused {fork['parent_stopped_ms']} ms")

    approaches = ["def solve(x): return x * 2", "def solve(x): return x ** 2"]

    def attempt(pair):
        box_id, code = pair
        client.sandboxes.write_file(box_id, "/workspace/solution.py", code + "\n")
        run = client.sandboxes.run(box_id, 'python3 -c "from solution import solve; print(solve(21))"', workdir="/workspace")
        return box_id, code, run.stdout.strip()

    with ThreadPoolExecutor() as pool:
        results = list(pool.map(attempt, zip(children, approaches)))
    for box_id, code, out in results:
        print(f"{box_id[:8]} {code} -> {out}")

    best = max(results, key=lambda r: int(r[2]))
    print(f"best approach: {best[1]}")
    assert sorted(r[2] for r in results) == ["42", "441"]
finally:
    for box_id in children:
        client.sandboxes.stop(box_id)
    client.sandboxes.stop(parent.id, region=parent.region)
