# Docker inside a sandbox

Build and run containers inside a sandbox: test a Dockerfile an agent wrote, run a
docker-compose stack, or build images from untrusted sources, without giving anything access to
your Docker daemon.

## What it shows

- `builtin:docker`, whose Docker daemon starts with the sandbox (its own daemon, in its own
  microVM; nothing reaches the host).
- A static C program compiled in the sandbox, packed into a `FROM scratch` image, built and run,
  all with no network, so there is no base image to pull.
- With `network="allowlist"` and the `docker` egress preset (or `"full"`), `docker pull` and
  `FROM` with public base images work too.

## Run

```bash
export SANDSCALE_API_KEY=...
python3 main.py
```

## Expected output

```text
docker: Docker 26.1.5+dfsg1
compile: (no output)
build: sha256:3f1c...
run: hello from a container in a sandbox
images: hello:local 776kB
```
