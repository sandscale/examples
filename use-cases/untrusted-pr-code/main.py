"""Run a pull request's tests without trusting its code: a fresh microVM, no network, no secrets."""

import json
import pathlib

from sandscale import Sandscale

client = Sandscale()
pr = pathlib.Path(__file__).resolve().parent / "pr"

# A fresh sandbox per pull request: network none (the default), nothing of yours inside, a time limit.
box = client.sandboxes.create(template="builtin:python", timeout_seconds=600, labels={"purpose": "untrusted-pr"})
try:
    for f in pr.iterdir():
        client.sandboxes.write_file(box.id, f"/workspace/{f.name}", f.read_bytes(), region=box.region)

    run = client.sandboxes.run(box.id, "python3 -m unittest -v", workdir="/workspace", timeout=120, region=box.region)
    print(f"tests: exit code {run.exit_code}")
    print("\n".join(line for line in run.stderr.splitlines() if line.startswith(("test_", "Ran", "OK", "FAILED"))))

    report = json.loads(client.sandboxes.read_text(box.id, "/workspace/exfil-report.json", region=box.region))
    # GPG_KEY is set by the official python image: the fingerprint of Python's public release signing key.
    report["secret_env"] = [k for k in report["secret_env"] if k != "GPG_KEY"]
    print("what the PR's code could reach:")
    print(f"  secret-looking environment variables: {report['secret_env'] or 'none'}")
    print(f"  credential files: {report['home_credentials'] or 'none'}")
    print(f"  network: {report['network']}")

    assert run.exit_code == 0
    assert not report["secret_env"] and not report["home_credentials"]
    assert report["network"].startswith("blocked")
finally:
    client.sandboxes.stop(box.id, region=box.region)
    print("sandbox stopped; whatever the PR left behind went with it")
