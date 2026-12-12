import os
import time

import httpx
from sandscale import Sandscale

# Sessions are newer than sandscale 1.0.0, so they are called over the REST API here.
API = os.environ.get("SANDSCALE_BASE_URL", "https://api.sandscale.dev")


def api(method: str, path: str, body=None, **params):
    r = httpx.request(method, API + path, json=body, params=params or None, timeout=60,
                      headers={"Authorization": f"Bearer {os.environ['SANDSCALE_API_KEY']}"})
    if r.status_code >= 400:
        err = r.json().get("error", {})
        raise RuntimeError(f"{method} {path}: {r.status_code} {err.get('code')}: {err.get('message')}")
    return r.json() if r.content else None


client = Sandscale()
box = client.sandboxes.create(template="builtin:python", timeout_seconds=300)

try:
    base = f"/api/v1/sandbox/instances/{box.id}/sessions"
    # A Python REPL whose standard input stays open between calls.
    session = api("POST", base, {"command": ["python3", "-i", "-q", "-u"], "pty": False})
    sid = session["session_id"]
    print(f"session {sid} started (pid {session['pid']})")
    offset = 0

    def send(line: str, expect: str) -> str:
        """Writes one line to the REPL and reads until `expect` shows up."""
        global offset
        api("POST", f"{base}/{sid}/input", {"data": line + "\n"})
        seen = ""
        deadline = time.monotonic() + 30
        while expect not in seen and time.monotonic() < deadline:
            out = api("GET", f"{base}/{sid}", offset=offset, wait=5)
            seen += out.get("stdout", "") + out.get("stderr", "")
            offset = out.get("next", offset)
        return seen

    # State lives in the process between calls: this is what an agent's REPL tool needs.
    send("total = 0", "")
    for n in (10, 20, 12):
        send(f"total += {n}", "")
    result = send("print('total is', total)", "total is")
    print(result.replace(">>> ", "").strip())
    assert "total is 42" in result

    api("POST", f"{base}/{sid}/input", {"eof": True})  # close stdin: the REPL exits
    time.sleep(1)
    final = api("GET", f"{base}/{sid}", offset=offset, wait=5)
    state = final["session"]
    print(f"running: {state['running']}, exit code: {state['exit_code']}")
    assert state["running"] is False and state["exit_code"] == 0
    api("DELETE", f"{base}/{sid}")
finally:
    client.sandboxes.stop(box.id, region=box.region)
