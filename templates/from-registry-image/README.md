# Template from a registry image

Use any container image as a sandbox template.

## What it shows

- `templates.create(name, image)` with a public image by tag. Sandscale checks the image at its
  registry (manifests only, a linux/amd64 variant, at most 10 GiB compressed) and records it
  pinned to the digest the tag names now; the recorded reference never changes.
- Sandboxes started from the template boot the image as a Firecracker microVM; the worker pulls
  it by digest and verifies every layer.
- Docker Hub, GHCR, Quay and ECR Public are open to every plan for public images. Private images
  and other registries take a registry credential from Sandscale Vault on Pro and up.

## Run

```bash
export SANDSCALE_API_KEY=...
python3 main.py
```

## Expected output

```text
template py313-slim-1797083400 -> docker.io/library/python@sha256:168d3a5d...
Debian GNU/Linux 13 (trixie)
Python 3.13.11
template deleted
```

The first start of a new image takes longer while the worker converts it; later starts use the cache.
