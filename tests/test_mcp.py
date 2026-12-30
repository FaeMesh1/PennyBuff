"""Protocol test using a fresh process and the official MCP Python client."""

import asyncio
import tempfile
import unittest
from importlib.util import find_spec

from meshbrief import __version__, prepare, tool_specs
from meshbrief.server import client_config


@unittest.skipUnless(find_spec("mcp"), "Install the MCP extra for the stdio test.")
class ProtocolTests(unittest.TestCase):
    def test_stdio(self):
        asyncio.run(asyncio.wait_for(self._check(), 60))

    async def _check(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        from mcp.types import TextContent

        def as_text(item: object) -> str:
            if not isinstance(item, TextContent):
                raise AssertionError("Expected an MCP text block.")
            return item.text

        config = client_config()["mcpServers"]["meshbrief"]
        self.assertEqual(set(config), {"command", "args"})
        with tempfile.TemporaryDirectory() as cwd:
            params = StdioServerParameters(cwd=cwd, **config)
            async with stdio_client(params) as (read, write), ClientSession(read, write) as c:
                info = await c.initialize()
                self.assertEqual(info.serverInfo.version, __version__)
                self.assertIn("final English prompt alone", info.instructions or "")
                methods = (await c.list_tools()).tools
                self.assertEqual({t.name for t in methods}, {t["name"] for t in tool_specs()})
                self.assertTrue(all(t.annotations and t.annotations.readOnlyHint for t in methods))
                prompts = await c.list_prompts()
                self.assertEqual(
                    {p.name for p in prompts.prompts}, {"modeling-brief", "review-rubric"}
                )
                brief = "A village on a floating island with 10 houses. No harbor."
                msg = await c.get_prompt("modeling-brief", arguments={"brief": brief})
                self.assertEqual(as_text(msg.messages[0].content), prepare(brief)["writer_input"])
                rubric = await c.get_prompt("review-rubric")
                self.assertIn("buildability", as_text(rubric.messages[0].content))

                async def tool(name, **kwargs):
                    r = await c.call_tool("meshbrief_" + name, kwargs)
                    self.assertFalse(r.isError, r.content)
                    self.assertIsNotNone(r.structuredContent)
                    return r.structuredContent

                invalid = await c.call_tool(
                    "meshbrief_prepare", {"brief": "A house", "unknown": "x"}
                )
                self.assertTrue(invalid.isError)
                self.assertNotIn("Traceback", as_text(invalid.content[0]))
                handoff = await tool("prepare", brief=brief)
                self.assertEqual(handoff, prepare(brief))
                self.assertEqual(
                    (await tool("search", query="p01", section="palettes"))["total"], 1
                )
                draft = "Create a 3D scene of 10 houses around a single wind court on a floating island."
                delivery = await tool("finish", brief=brief, draft=draft)
                self.assertEqual(delivery["prompt"], draft)
                edit = await tool("prepare", brief="Change the roof material.", draft=draft)
                self.assertEqual(edit["mode"], "revision")
                checked = await tool(
                    "finish", brief="Use copper roofs.", draft=draft, keep="12 houses."
                )
                self.assertIn("12", str(checked["flags"]))
                self.assertEqual(checked["prompt"], draft)

                panel = await tool(
                    "blind",
                    brief=brief,
                    drafts={"north": draft, "south": draft.replace("court", "garden")},
                )
                votes = []
                for packet in panel["packets"]:
                    rows = {
                        slot: {
                            "fidelity": 7,
                            "invention": 7,
                            "composition": 7,
                            "buildability": 7,
                            "ready": True,
                            "note": "Transport test for the wind court.",
                        }
                        for slot in packet["drafts"]
                    }
                    votes.append(
                        {
                            "packet_id": packet["packet_id"],
                            "rows": rows,
                            "pick": "tie",
                            "color": "tie",
                            "shape": "tie",
                            "space": "tie",
                            "idea": "tie",
                        }
                    )
                report = await tool("tally", key=panel["key"], ballots=votes)
                self.assertEqual(report["decision"], "tie")
                self.assertEqual(report["readings"], 2)
