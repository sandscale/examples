import asyncio
import os

import httpx
import websockets
from sandscale import Sandscale

API = os.environ.get("SANDSCALE_BASE_URL", "https://api.sandscale.dev")
AUTH = {"Authorization": f"Bearer {os.environ['SANDSCALE_API_KEY']}"}

client = Sandscale()
box = client.sandboxes.create(template="builtin:python", timeout_seconds=300)
region = box.region

try:
    # A small web app inside the sandbox, listening on port 8000.
    client.sandboxes.write_file(box.id, "/workspace/site/index.html", "<h1>hello from a sandbox</h1>\n", region=region)
    client.sandboxes.start_process(box.id, "python3 -m http.server 8000 --bind 127.0.0.1", workdir="/workspace/site", region=region)
    assert client.sandboxes.wait_for_port(box.id, 8000, timeout=30, region=region), "server did not start"

    # Expose it to yourself. Nothing listens on the internet: the sandbox keeps network none.
    exposure = client.sandboxes.expose_port(box.id, 8000, ttl_seconds=600, region=region)
    print(f"port 8000 exposed as {exposure.id}, until {exposure.expires_at}")

    # 1. One HTTP request through Sandscale (what an agent without a WebSocket uses).
    r = httpx.post(f"{API}/api/v1/sandbox/instances/{box.id}/ports/{exposure.id}/request",
                   json={"method": "GET", "path": "/"}, headers=AUTH, timeout=60)
    r.raise_for_status()
    answer = r.json()
    print(f"HTTP request route: status {answer['status']}, body {answer.get('body', '').strip()!r}")
    assert answer["status"] == 200 and "hello from a sandbox" in answer.get("body", "")

    # 2. A raw TCP connection carried by a WebSocket (what `sandscale sandbox port-forward` does).
    async def raw_tcp() -> bytes:
        url = API.replace("https://", "wss://") + exposure.raw["connect_path"]
        async with websockets.connect(url, subprotocols=["keystone-port-forward.v1"], additional_headers=AUTH) as ws:
            await ws.send(b"GET / HTTP/1.0\r\nHost: localhost\r\n\r\n")
            data = b""
            try:
                while True:
                    data += await asyncio.wait_for(ws.recv(), timeout=10)
            except (websockets.ConnectionClosed, asyncio.TimeoutError):
                pass
            return data

    response = asyncio.run(raw_tcp())
    print(f"WebSocket tunnel: {response.split(b'\r\n', 1)[0].decode()}")
    assert response.startswith(b"HTTP/1.0 200") and b"hello from a sandbox" in response

    client.sandboxes.close_port(box.id, exposure.id, region=region)
    print("port closed")
finally:
    client.sandboxes.stop(box.id, region=region)
