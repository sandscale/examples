import time

from sandscale import Sandscale

client = Sandscale()
boxes = []


def start(**kw):
    box = client.sandboxes.create(timeout_seconds=300, **kw)
    boxes.append(box)
    return box


volume = client.volumes.create(f"examples-notes-{int(time.time())}")
print(f"volume {volume.id} created")
try:
    # ---- Volumes: files that outlive a sandbox ----
    writer = start(template="builtin:base")
    client.sandboxes.attach_volume(writer.id, volume.id, "/workspace/notes", region=writer.region)
    client.sandboxes.run(writer.id, "date -u +%FT%TZ > /workspace/notes/first-run.txt && echo kept >> /workspace/notes/first-run.txt", region=writer.region)
    client.sandboxes.detach_volume(writer.id, volume.id, region=writer.region)  # commits the new version
    client.sandboxes.stop(writer.id, region=writer.region)
    print("wrote /workspace/notes/first-run.txt and detached (committed)")

    reader = start(template="builtin:base")
    client.sandboxes.attach_volume(reader.id, volume.id, "/workspace/notes", mode="ro", region=reader.region)
    seen = client.sandboxes.run(reader.id, "cat /workspace/notes/first-run.txt", region=reader.region).stdout
    print(f"a new sandbox reads the volume: {seen.split()}")
    assert seen.strip().endswith("kept")
    client.sandboxes.detach_volume(reader.id, volume.id, region=reader.region)
    client.sandboxes.stop(reader.id, region=reader.region)

    # ---- Dependency caches: install once with network, restore offline ----
    online = start(template="builtin:node", network="allowlist")
    client.sandboxes.run(online.id, "mkdir -p /workspace/app && cd /workspace/app && npm init -y >/dev/null", region=online.region)
    install = client.sandboxes.run(online.id, "cd /workspace/app && npm install --no-audit --no-fund is-number@7.0.0", timeout=180, region=online.region)
    print(f"npm install (network allowlist): exit {install.exit_code}")
    assert install.exit_code == 0, install.stderr
    lockfile = "/workspace/app/package-lock.json"
    saved = client.sandboxes.save_cache(online.id, ecosystem="npm", lockfile=lockfile, region=online.region)
    print(f"cache saved: saved={saved.saved} exists={saved.exists} size={saved.size_bytes} bytes")
    package_json = client.sandboxes.download(online.id, "/workspace/app/package.json", region=online.region)
    package_lock = client.sandboxes.download(online.id, lockfile, region=online.region)
    client.sandboxes.stop(online.id, region=online.region)

    offline = start(template="builtin:node")  # network none
    client.sandboxes.upload(offline.id, "/workspace/app/package.json", package_json, region=offline.region)
    client.sandboxes.upload(offline.id, lockfile, package_lock, region=offline.region)
    restored = client.sandboxes.restore_cache(offline.id, ecosystem="npm", lockfile=lockfile, region=offline.region)
    print(f"cache restored without network: hit={restored.hit}")
    check = client.sandboxes.run(offline.id, "cd /workspace/app && node -e \"console.log('is-number(7):', require('is-number')(7))\"", region=offline.region)
    print(check.stdout.strip())
    assert restored.hit and "true" in check.stdout
finally:
    for box in boxes:
        try:
            client.sandboxes.stop(box.id, region=box.region)
        except Exception:
            pass
    client.volumes.delete(volume.id)
    print("volume deleted")
