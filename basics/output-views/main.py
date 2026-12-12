import os

import httpx
from sandscale import Sandscale

# Output views are newer than sandscale 1.0.0, so they are called over the REST API here.
API = os.environ.get("SANDSCALE_BASE_URL", "https://api.sandscale.dev")


def api(method: str, path: str, body=None, **params):
    r = httpx.request(method, API + path, json=body, params=params or None, timeout=120,
                      headers={"Authorization": f"Bearer {os.environ['SANDSCALE_API_KEY']}"})
    if r.status_code >= 400:
        err = r.json().get("error", {})
        raise RuntimeError(f"{method} {path}: {r.status_code} {err.get('code')}: {err.get('message')}")
    return r.json() if r.content else None


client = Sandscale()
box = client.sandboxes.create(template="builtin:python", timeout_seconds=300)

# A noisy "build": 5,000 lines of log, one real error near the end.
NOISY = (
    "import sys\n"
    "for i in range(5000):\n"
    "    print(f'compiling module_{i}.c ... ok')\n"
    "print('Traceback (most recent call last):', file=sys.stderr)\n"
    "print('  File \"build.py\", line 42, in <module>', file=sys.stderr)\n"
    "print('ValueError: missing symbol: parse_config', file=sys.stderr)\n"
    "sys.exit(2)\n"
)

try:
    client.sandboxes.write_file(box.id, "/workspace/build.py", NOISY, region=box.region)

    # 1. An errors view in the exec body: only the lines that look like errors come back.
    res = api("POST", f"/api/v1/sandbox/instances/{box.id}/exec",
              {"command": ["python3", "build.py"], "workdir": "/workspace", "timeout_sec": 60, "view": {"kind": "errors"}})
    view = res["view"]
    print(f"exit {res['exit_code']}; {view['total_lines']} lines in total; errors view:")
    for line in view["lines"]:
        print(f"  {line['stream']}:{line['n']}: {line['text']}")
    assert any("missing symbol" in line["text"] for line in view["lines"])

    # 2. Views of the same run read later: the last lines, and a search.
    run_id = res["run_id"]
    tail = api("GET", f"/api/v1/sandbox/runs/{run_id}/output", view="tail", lines=3, stream="stdout")
    print("tail of stdout:", [line["text"] for line in tail["view"]["lines"]])
    found = api("GET", f"/api/v1/sandbox/runs/{run_id}/output", view="search", pattern="module_4242.c", stream="stdout")
    print(f"search 'module_4242.c': {found['view']['match_count']} match at line {found['view']['lines'][0]['n']}")
    assert tail["view"]["lines"][-1]["text"].startswith("compiling module_4999.c")
    assert found["view"]["match_count"] == 1
finally:
    client.sandboxes.stop(box.id, region=box.region)
