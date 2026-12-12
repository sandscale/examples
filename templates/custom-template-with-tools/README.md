# A custom template with tools preinstalled

Bake the tools your agents always need into a template, so every sandbox starts ready to work,
with no install step and no network.

## What it shows

- A multipart `POST /api/v1/sandbox/templates` with a `dockerfile` and a gzip tar `context` (the
  files the Dockerfile `COPY`s), here a team script `check`.
- `RUN npm install -g typescript prettier` during the build: the builder sandbox reaches Docker
  Hub and npm only through the organization's `docker` and `npm` egress presets. The example
  turns on whichever is missing for the build and restores the policy afterwards.
- A sandbox from the template formats and type-checks TypeScript with `network: none`.

## Run

```bash
export SANDSCALE_API_KEY=...
python3 main.py
```

The API key must belong to someone who may change the sandbox policy.

## Expected output

```text
template ts-tools-1797083600 is building
build succeeded
Version 5.7.2
3.4.2
Checking formatting...
All matched files use Prettier code style!
check passed
template deleted
```
