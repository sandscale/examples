import io
import json
import os
import tarfile
import time

import httpx
from sandscale import Sandscale

# Dockerfile builds are newer than sandscale 1.0.0, so they are called over the REST API here.
API = os.environ.get("SANDSCALE_BASE_URL", "https://api.sandscale.dev")
AUTH = {"Authorization": f"Bearer {os.environ['SANDSCALE_API_KEY']}"}


def api(method: str, path: str, **kw):
    r = httpx.request(method, API + path, headers=AUTH, timeout=120, **kw)
    if r.status_code >= 400:
        err = r.json().get("error", {})
        raise RuntimeError(f"{method} {path}: {r.status_code} {err.get('code')}: {err.get('message')}")
    return r.json() if r.content else None


# The tools an agent's sandboxes should always have: TypeScript and Prettier from npm (the
# builder reaches npm through the npm egress preset), plus a script of the team's own.
DOCKERFILE = """\
FROM docker.io/library/node:22-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070
RUN npm install -g --no-audit --no-fund typescript@5.7.2 prettier@3.4.2 && npm cache clean --force
COPY check.sh /usr/local/bin/check
RUN chmod +x /usr/local/bin/check
"""
CHECK_SH = """\
#!/bin/sh
# Formats and type-checks every .ts file in the current directory.
set -e
prettier --check . && tsc --noEmit --strict *.ts && echo "check passed"
"""

context = io.BytesIO()
with tarfile.open(fileobj=context, mode="w:gz") as tar:
    data = CHECK_SH.encode()
    info = tarfile.TarInfo("check.sh")
    info.size, info.mode = len(data), 0o755
    tar.addfile(info, io.BytesIO(data))

client = Sandscale()

# The builder reaches registries through your organization's egress allowlist: `docker` covers
# Docker Hub and `npm` the npm registry. Turn on what is missing and put the policy back afterwards.
presets = api("GET", "/api/v1/sandbox/policy").get("egress_presets") or []
needed = sorted(set(presets) | {"docker", "npm"})
if needed != sorted(presets):
    api("PUT", "/api/v1/sandbox/policy", json={"egress_presets": needed})

template = None
box = None
try:
    created = api(
        "POST", "/api/v1/sandbox/templates",
        data={"name": f"ts-tools-{int(time.time())}", "version": "1.0.0"},
        files={"dockerfile": ("Dockerfile", DOCKERFILE.encode()), "context": ("context.tar.gz", context.getvalue(), "application/gzip")},
    )
    template = created.get("template", created)
    print(f"template {template['name']} is {template['status']}")
    for _ in range(120):
        status = api("GET", f"/api/v1/sandbox/templates/{template['id']}/build-status")
        if status["status"] in ("ready", "failed"):
            break
        time.sleep(5)
    print(f"build {status['build']['status']}")
    if status["status"] != "ready":
        log = api("GET", f"/api/v1/sandbox/templates/{template['id']}/build-logs")["log"]
        raise SystemExit("build failed:\n" + "\n".join(log.splitlines()[-10:]))

    # Every sandbox from the template has the tools, with no network and no install step.
    box = client.sandboxes.create(template=template["id"], timeout_seconds=300)
    client.sandboxes.write_file(box.id, "/workspace/add.ts", "export const add = (a: number, b: number): number => a + b;\n", region=box.region)
    run = client.sandboxes.run(box.id, "tsc --version && prettier --version && check", workdir="/workspace", region=box.region)
    print(run.stdout.strip())
    assert run.exit_code == 0 and "check passed" in run.stdout, run.stderr
finally:
    if box:
        client.sandboxes.stop(box.id, region=box.region)
    if template:
        api("DELETE", f"/api/v1/sandbox/templates/{template['id']}")
        print("template deleted")
    if needed != sorted(presets):
        api("PUT", "/api/v1/sandbox/policy", json={"egress_presets": presets})
