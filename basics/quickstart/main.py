from sandscale import Sandscale

client = Sandscale()  # reads SANDSCALE_API_KEY from the environment

box = client.sandboxes.create(template="builtin:python", timeout_seconds=300)
print(f"sandbox {box.id} is {box.status}")
try:
    run = client.sandboxes.run(box.id, 'python3 -c "print(6 * 7)"', region=box.region)
    print(f"stdout: {run.stdout.strip()}")
    print(f"exit code: {run.exit_code}")
    assert run.exit_code == 0 and run.stdout.strip() == "42", "unexpected result"
finally:
    client.sandboxes.stop(box.id, region=box.region)
    print("stopped")
