from __future__ import annotations

import asyncio
from pathlib import Path

from cop_json.copilot_service import CopilotService
from cop_json.settings import get_settings

settings = get_settings()


SOCKET_PATH = Path("/tmp/page-copilot.sock")


daemon = CopilotService()


async def handle_client(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
) -> None:
    try:
        data = await reader.read()
        prompt = data.decode("utf-8").strip()

        result = await daemon.ask(prompt)

        writer.write(result.encode("utf-8"))
        await writer.drain()

    except Exception as exc:
        writer.write(f"ERROR: {exc}".encode("utf-8"))
        await writer.drain()

    finally:
        writer.close()
        await writer.wait_closed()


async def _main() -> None:
    if SOCKET_PATH.exists():
        SOCKET_PATH.unlink()

    await daemon.start()

    server = await asyncio.start_unix_server(
        handle_client,
        path=str(SOCKET_PATH),
    )

    try:
        async with server:
            await server.serve_forever()
    finally:
        await daemon.stop()
        if SOCKET_PATH.exists():
            SOCKET_PATH.unlink()


def main():
    asyncio.run(_main())


if __name__ == "__main__":
    asyncio.run(main())
