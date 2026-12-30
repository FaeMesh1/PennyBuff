"""Run a local MCP handshake, then deliver a fixed example draft as a client would."""

import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from meshbrief.server import client_config


async def main() -> None:
    server = client_config()["mcpServers"]["meshbrief"]
    params = StdioServerParameters(**server)
    async with stdio_client(params) as (reader, writer), ClientSession(reader, writer) as session:
        await session.initialize()
        brief = "A stone gate with a sheltered bench."
        task = await session.call_tool("meshbrief_prepare", {"brief": brief, "kind": "building"})
        if task.isError or not task.structuredContent:
            raise RuntimeError("The agent could not prepare the commission.")
        # In a live conversation, let the host agent read task.structuredContent["writer_input"]
        # and write the draft. The static text below keeps this example local and repeatable.
        draft = (
            "Create a 3D model of a stone gate with a deep barrel-vaulted opening. "
            "Thicken the left pier into a covered bench recess. Let the lowest course turn "
            "up into the seat, leaving the gate's full clear width and swing unobstructed."
        )
        result = await session.call_tool("meshbrief_finish", {"brief": brief, "draft": draft})
        if result.isError or not result.structuredContent:
            raise RuntimeError("No delivery returned.")
        delivery = result.structuredContent
        if delivery["flags"]:
            raise ValueError("The writer should resolve flagged details before delivery.")
        print(delivery["prompt"])


if __name__ == "__main__":
    asyncio.run(main())
