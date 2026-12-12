# SSH into a sandbox

Open a real SSH session to a sandbox with a short-lived certificate, pinning the sandbox's host
key, with no SSH port open anywhere.

## What it shows

- `ssh_certificate` signs your public key for this one sandbox (key ID
  `<person>:<sandbox>:<serial>`, minutes of validity) and returns the `known_hosts` line, so the
  host key is pinned before the first connection.
- Each session is a WebSocket on the API origin (subprotocol `keystone-ssh.v1`) carrying the
  SSH bytes; `ws_proxy.py` is a 30-line `ProxyCommand` for it. The guest checks the certificate,
  the authority and the principal for every connection.
- Shell and exec with a PTY work; port forwarding does not.

The Sandscale CLI does all of this for you: `sandscale sandbox ssh <id>`.

## Run

```bash
export SANDSCALE_API_KEY=...
pip install -r ../../requirements.txt   # sandscale, websockets
python3 main.py
```

Your organization's SSH policy must allow it (`PUT /api/v1/sandbox/policy/ssh`).

## Expected output

```text
certificate 861365b3-...:1a2d4a38-...:42 valid until 2026-12-12T14:10:00Z
connected as root to sandbox
Linux 6.1.155+
```
