import time

from sandscale import Sandscale

client = Sandscale()

# Any public image on Docker Hub, GHCR, Quay or ECR Public, by tag or digest. Sandscale checks it at
# its registry and records it pinned to the digest the tag names now, so every start is identical.
template = client.templates.create(name=f"py313-slim-{int(time.time())}", image="docker.io/library/python:3.13-slim")
print(f"template {template.name} -> {template.raw.get('image')}")
box = None
try:
    box = client.sandboxes.create(template=template.id, timeout_seconds=300)
    run = client.sandboxes.run(box.id, ". /etc/os-release && echo \"$PRETTY_NAME\" && python3 -V", region=box.region)
    print(run.stdout.strip())
    assert run.exit_code == 0 and "Python 3.13" in run.stdout
finally:
    if box:
        client.sandboxes.stop(box.id, region=box.region)
    client.templates.delete(template.id)
    print("template deleted")
