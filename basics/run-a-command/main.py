from sandscale import Sandscale

client = Sandscale()
box = client.sandboxes.create(template="builtin:base", timeout_seconds=300)
region = box.region

try:
    # A shell command line, with environment variables and a working directory.
    client.sandboxes.run(box.id, "mkdir -p /workspace/app", region=region)
    env = client.sandboxes.run(
        box.id, 'echo "hello $NAME from $(pwd)"', env={"NAME": "sandscale"}, workdir="/workspace/app", region=region
    )
    print(env.stdout.strip())

    # An argv list runs without a shell, so nothing in it is interpreted.
    argv = client.sandboxes.run(box.id, ["printf", "%s\n", "no $shell here"], region=region)
    print(argv.stdout.strip())

    # Standard input.
    stdin = client.sandboxes.run(box.id, "wc -l", stdin="one\ntwo\nthree\n", region=region)
    print(f"lines on stdin: {stdin.stdout.strip()}")

    # A failing command is a result, not an exception: read its exit code.
    failed = client.sandboxes.run(box.id, "echo oops >&2; exit 3", region=region)
    print(f"exit code {failed.exit_code}, stderr: {failed.stderr.strip()}")

    # A command that runs longer than its timeout is ended.
    slow = client.sandboxes.run(box.id, "sleep 30", timeout=2, region=region)
    print(f"timed out: {slow.timed_out}")

    assert env.stdout.strip() == "hello sandscale from /workspace/app"
    assert argv.stdout.strip() == "no $shell here"
    assert stdin.stdout.strip() == "3"
    assert failed.exit_code == 3 and failed.stderr.strip() == "oops"
    assert slow.timed_out
finally:
    client.sandboxes.stop(box.id, region=region)
