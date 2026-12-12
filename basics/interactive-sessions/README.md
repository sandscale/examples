# Interactive sessions

Keep a process running between calls with its standard input open: a REPL, a shell, a
debugger. An agent writes to it and reads its output across many tool calls.

## What it shows

- `POST .../sessions {"command", "pty"}` starts a process that the sandbox keeps (on a PTY or
  on pipes).
- `POST .../sessions/{id}/input {"data"}` writes to its standard input; `{"eof": true}` closes it.
- `GET .../sessions/{id}?offset=&wait=` reads output past an absolute offset, waiting up to 20 s
  for more. The last 1 MiB of output is kept, so a client can reconnect and continue.
- State lives in the process: the example builds a running total in a Python REPL over four calls.

For a live terminal there is also a WebSocket (`.../sessions/{id}/connect`, subprotocol
`sandbox-session.v1`). Sessions are newer than the 1.0.0 SDKs, so this example uses the REST API.

## Run

```bash
export SANDSCALE_API_KEY=...
python3 main.py
```

## Expected output

```text
session ses_b4672315d37f900ae7eba0e9 started (pid 303)
total is 42
running: False, exit code: 0
```
