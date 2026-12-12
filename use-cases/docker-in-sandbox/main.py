"""Build and run a container image with Docker inside a sandbox, with no network and no registry."""

from sandscale import Sandscale

HELLO_C = '#include <stdio.h>\nint main(void) { puts("hello from a container in a sandbox"); return 0; }\n'
DOCKERFILE = "FROM scratch\nCOPY hello /hello\nENTRYPOINT [\"/hello\"]\n"

client = Sandscale()
box = client.sandboxes.create(template="builtin:docker", timeout_seconds=600)
try:
    client.sandboxes.write_file(box.id, "/workspace/app/hello.c", HELLO_C, region=box.region)
    client.sandboxes.write_file(box.id, "/workspace/app/Dockerfile", DOCKERFILE, region=box.region)

    steps = [
        ("docker", "docker version --format 'Docker {{.Server.Version}}'"),
        ("compile", "gcc -static -O2 -o hello hello.c"),
        ("build", "docker build -q -t hello:local ."),
        ("run", "docker run --rm hello:local"),
        ("images", "docker images hello --format '{{.Repository}}:{{.Tag}} {{.Size}}'"),
    ]
    out = {}
    for name, cmd in steps:
        r = client.sandboxes.run(box.id, cmd, workdir="/workspace/app", timeout=300, region=box.region)
        out[name] = r.stdout.strip()
        print(f"{name}: {out[name] or r.stderr.strip()[-300:] or '(no output)'}")
        assert r.exit_code == 0, f"{name} failed"
    assert out["run"] == "hello from a container in a sandbox"
finally:
    client.sandboxes.stop(box.id, region=box.region)
