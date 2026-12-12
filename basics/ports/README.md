# Ports

Reach a server running inside a sandbox without opening the sandbox to the internet.

## What it shows

- `start_process` runs `python3 -m http.server` in the background and `wait_for_port` waits for it.
- `expose_port` opens port 8000 to you alone, through Sandscale, for a limited time. The sandbox
  keeps `network: none`.
- Two ways in:
  1. `POST .../ports/{exposure}/request` sends one HTTP request and returns status, headers and
     body (what an agent that cannot hold a WebSocket uses).
  2. `connect_path` is a WebSocket (subprotocol `keystone-port-forward.v1`) whose binary messages
     are the bytes of one TCP connection to the port; `sandscale sandbox port-forward` uses it.
- `close_port` ends the exposure; it also ends at its time to live or with the sandbox.

## Run

```bash
export SANDSCALE_API_KEY=...
pip install -r ../../requirements.txt   # sandscale, websockets
python3 main.py
```

## Expected output

```text
port 8000 exposed as aef8fb19-..., until 2026-12-12 14:20:00+00:00
HTTP request route: status 200, body '<h1>hello from a sandbox</h1>'
WebSocket tunnel: HTTP/1.0 200 OK
port closed
```
