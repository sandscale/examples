"""ssh ProxyCommand: carries one SSH connection over the sandbox's keystone-ssh.v1 WebSocket."""

import asyncio
import os
import sys

import websockets


async def main(url: str) -> None:
    headers = {"Authorization": f"Bearer {os.environ['SANDSCALE_API_KEY']}"}
    async with websockets.connect(url, subprotocols=["keystone-ssh.v1"], additional_headers=headers, max_size=None) as ws:
        loop = asyncio.get_running_loop()
        reader = asyncio.StreamReader()
        await loop.connect_read_pipe(lambda: asyncio.StreamReaderProtocol(reader), sys.stdin)
        out = sys.stdout.buffer

        async def up() -> None:
            while chunk := await reader.read(65536):
                await ws.send(chunk)
            await ws.close()

        async def down() -> None:
            async for message in ws:
                out.write(message if isinstance(message, bytes) else message.encode())
                out.flush()

        tasks = [asyncio.create_task(up()), asyncio.create_task(down())]
        await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        for t in tasks:
            t.cancel()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
