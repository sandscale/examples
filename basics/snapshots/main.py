from sandscale import Sandscale

client = Sandscale()

# 1. Prepare a sandbox once.
base = client.sandboxes.create(template="builtin:python", timeout_seconds=300)
try:
    client.sandboxes.write_file(base.id, "/workspace/lib/greeting.py", 'def greet(n):\n    return f"hello {n}"\n', region=base.region)
    client.sandboxes.write_file(base.id, "/workspace/state.txt", "prepared\n", region=base.region)
    # 2. Snapshot /workspace.
    snap = client.sandboxes.snapshot(base.id, label="prepared-workspace", region=base.region)
    print(f"snapshot {snap.id} is {snap.status}")
finally:
    client.sandboxes.stop(base.id, region=base.region)

# 3. Start a new sandbox from the snapshot.
restored = client.sandboxes.create(snapshot_id=snap.id, timeout_seconds=300)
try:
    run = client.sandboxes.run(
        restored.id,
        "cat /workspace/state.txt && cd /workspace/lib && python3 -c \"from greeting import greet; print(greet('snapshot'))\"",
        region=restored.region,
    )
    print(run.stdout.strip())
    assert "prepared" in run.stdout and "hello snapshot" in run.stdout, "snapshot not restored"
finally:
    client.sandboxes.stop(restored.id, region=restored.region)
    client.snapshots.delete(snap.id)
    print("snapshot deleted")
