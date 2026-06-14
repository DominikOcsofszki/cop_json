from __future__ import annotations

import asyncio
from pathlib import Path

from copilot import CopilotClient, PermissionHandler, define_tool
from copilot.session import SystemMessageReplaceConfig

from cop_json.models.page_model import WebsitePage
from cop_json.settings import get_settings

settings = get_settings()

PAGE_JSON = Path("app/assets/page.json")

SYSTEM_TEMPLATE = """
You do not know how to generate WebsitePage JSON.

The only way to satisfy a request is to call page_generator.

If you do not call page_generator, the task has failed.
"""


@define_tool(
    description="""
    REQUIRED.
    Must be called for every user request.
    Generates and saves the WebsitePage.
    """
)
async def page_generator(page: WebsitePage) -> str:
    ...
    PAGE_JSON.parent.mkdir(parents=True, exist_ok=True)

    PAGE_JSON.write_text(
        page.model_dump_json(indent=2),
        encoding="utf-8",
    )
    print(page.model_dump_json(indent=2))

    return "saved"


class CopilotService:
    def __init__(self) -> None:
        self._client: CopilotClient | None = None
        self._session = None

    async def start(self) -> None:
        self._client = CopilotClient()

        await self._client.start()

        self._session = await self._client.create_session(
            model="gpt-5.4-mini",
            provider={
                "type": "openai",
                "base_url": "https://api.openai.com/v1",
                "api_key": settings.openai_api_key,
            },
            tools=[page_generator],
            available_tools=["page_generator"],
            on_permission_request=PermissionHandler.approve_all,
            reasoning_summary="none",
            reasoning_effort="low",
            context_tier="default",
            system_message=SystemMessageReplaceConfig(
                mode="replace",
                content=SYSTEM_TEMPLATE,
            ),
        )

    async def ask(self, prompt: str) -> str:
        if self._session is None:
            raise RuntimeError("Service not started")
        response = await self._session.send_and_wait(prompt)

        return response.data.content or ""

    async def stop(self) -> None:
        if self._session is not None:
            await self._session.disconnect()

        if self._client is not None:
            await self._client.stop()


async def main() -> None:
    service = CopilotService()
    await service.start()

    try:
        while True:
            prompt = input("> ")

            if prompt.lower() in {"exit", "quit"}:
                break

            result = await service.ask(prompt)
            print(result)

    finally:
        await service.stop()


if __name__ == "__main__":
    asyncio.run(main())
