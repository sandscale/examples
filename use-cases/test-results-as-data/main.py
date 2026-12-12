"""Run tests in a sandbox and read the results as data: counts, and each failure with file, line and message."""

import os
import pathlib

import httpx
from sandscale import Sandscale

API = os.environ.get("SANDSCALE_BASE_URL", "https://api.sandscale.dev")
project = pathlib.Path(__file__).resolve().parent / "project"

client = Sandscale()
box = client.sandboxes.create(template="builtin:go", timeout_seconds=600)
try:
    for f in project.iterdir():
        client.sandboxes.write_file(box.id, f"/workspace/{f.name}", f.read_text(), region=box.region)
    run = client.sandboxes.run(box.id, "go test -json ./... > report.json", workdir="/workspace", timeout=180, region=box.region)
    print(f"go test exit code: {run.exit_code}")

    r = httpx.get(
        f"{API}/api/v1/sandbox/instances/{box.id}/test-results",
        params={"path": "/workspace/report.json"},
        headers={"Authorization": f"Bearer {os.environ['SANDSCALE_API_KEY']}"},
        timeout=60,
    )
    r.raise_for_status()
    results = r.json()
    print(f"{results['passed']}/{results['total']} passed, {results['failed']} failed")
    for f in results["failures"]:
        print(f"  FAIL {f['name']} at {f.get('file')}:{f.get('line')}: {(f.get('message') or '').strip()}")

    names = " ".join(f["name"] for f in results["failures"])
    assert "rounds_up" in names and "never_negative" in names, names
finally:
    client.sandboxes.stop(box.id, region=box.region)
