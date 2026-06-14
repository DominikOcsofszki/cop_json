from __future__ import annotations

import asyncio
import sys
from pathlib import Path

SOCKET_PATH = Path("/tmp/page-copilot.sock")


async def ask_daemon(prompt: str) -> str:
    reader, writer = await asyncio.open_unix_connection(str(SOCKET_PATH))

    writer.write(prompt.encode("utf-8"))
    await writer.drain()
    writer.write_eof()

    data = await reader.read()

    writer.close()
    await writer.wait_closed()

    return data.decode("utf-8")


async def _main() -> None:
    if not SOCKET_PATH.exists():
        raise RuntimeError(
            "Copilot daemon is not running. Start it with: uv run copilot_daemon.py"
        )

    prompt = " ".join(sys.argv[1:]).strip()

    if not prompt:
        prompt = input("> ")

    result = await ask_daemon(prompt)
    print(result)


def main():
    asyncio.run(_main())


if __name__ == "__main__":
    asyncio.run(main())
