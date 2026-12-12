# Template from a Dockerfile

Hand Sandscale a Dockerfile and get a template. The build runs in an isolated builder sandbox
of your organization, never on your machine.

## What it shows

- `POST /api/v1/sandbox/templates {"name", "dockerfile", "build_args"}` answers 202 with the
  template `building`.
- `GET .../build-status` moves through `queued`, `building`, `exporting`, `verifying` and
  `succeeded`; Sandscale boots one sandbox from the result before it marks the template `ready`.
- `GET .../build-logs` has the build log (after your DLP rules) when something fails.
- The builder has your organization's egress allowlist, so the example turns on the `docker`
  preset (Docker Hub) for the build and restores the policy afterwards. Packages a `RUN`
  downloads need their hosts on the allowlist too. The base image is pinned by digest.

Dockerfile builds are newer than `@sandscale/sdk` 1.0.0, so this example uses `fetch`. To send
files the Dockerfile copies, see [custom-template-with-tools](../custom-template-with-tools).

## Run

```bash
export SANDSCALE_API_KEY=...
node index.ts
```

## Expected output

```text
template greeter-1797083500000 is building
build queued
build building
build exporting
build verifying
build succeeded
howdy from a Dockerfile template (Python 3.13.11)
template deleted
```

A build takes one to three minutes.
