# Headless browser

Run a real Chromium with Playwright in a sandbox: end-to-end test a web app, check a page an
agent built, or take screenshots, without a browser on your machine or in your CI image.

## What it shows

- `builtin:browser`, which has Chromium and Playwright for Python and Node, started with
  `memory_mb=2048, cpu_count=2`. Give it at least 1 GB: with the default 512 MB Chromium's
  renderer fails to start and Playwright waits for a page that never loads.
- A small app served inside the sandbox (`start_process` plus `wait_for_port`), driven by
  Playwright: fill a form twice, read the result, take a screenshot and download it.
- No network needed: the page is served on the sandbox's own loopback. To test a public site,
  create the sandbox with `network="allowlist"` or `"full"` where your plan offers it.

## Run

```bash
export SANDSCALE_API_KEY=...
python3 main.py
```

## Expected output

```text
'not-an-email': Invalid email
'ada@example.com': Welcome, ada@example.com
shot.png: 9876 bytes
```
