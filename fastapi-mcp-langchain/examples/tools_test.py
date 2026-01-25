"""
Simple test runner that connects to the math MCP server over stdio,
loads tools via `load_mcp_tools`, and invokes `add`, `multiply`, and
`magic_number` with straightforward inputs to verify functionality.

Run from project root:
    python examples/tools_test.py
"""
import asyncio
import sys
from pathlib import Path
from typing import Any

from langchain_mcp_adapters.tools import load_mcp_tools
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Get absolute path to server
SCRIPT_DIR = Path(__file__).parent.parent
SERVER_PATH = str(SCRIPT_DIR / "servers" / "math_server.py")


async def run_tool_tests() -> None:
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[SERVER_PATH],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await load_mcp_tools(session)
            print("✅ Loaded tools:", [getattr(t, "name", repr(t)) for t in tools])

            # Run a few known-tool checks
            for t in tools:
                name = getattr(t, "name", None) or getattr(t, "tool_name", None) or repr(t)
                print(f"\n--- Testing tool: {name} ---")

                try:
                    result = await invoke_tool_with_fallback(t, name)
                except Exception as e:
                    result = f"ERROR: {e}"

                print("Result:", result)


async def invoke_tool_with_fallback(tool: Any, name: str) -> Any:
    """Try several calling conventions to invoke the tool.

    The adapters returned by `load_mcp_tools` may expose async `ainvoke`,
    sync `invoke`/`__call__`, or expect a single `input` dict. We try a
    few patterns for the known math tools.
    """
    # Helper tries
    async def try_ainvoke(payload):
        if hasattr(tool, "ainvoke"):
            return await tool.ainvoke(payload)
        raise AttributeError("no ainvoke")

    def try_call(payload):
        if callable(tool):
            return tool(**payload) if isinstance(payload, dict) else tool(payload)
        raise AttributeError("not callable")

    if name == "add":
        for attempt in (lambda: try_ainvoke({"a": 2, "b": 3}), lambda: try_call({"a": 2, "b": 3})):
            try:
                return await attempt()
            except Exception:
                pass

    if name == "multiply":
        for attempt in (lambda: try_ainvoke({"a": 4, "b": 5}), lambda: try_call({"a": 4, "b": 5})):
            try:
                return await attempt()
            except Exception:
                pass

    if name == "magic_number":
        for attempt in (lambda: try_ainvoke({}), lambda: try_call({})):
            try:
                return await attempt()
            except Exception:
                pass

    # Generic fallbacks
    # Try calling with a single 'input' key
    try:
        return await try_ainvoke({"input": "test"})
    except Exception:
        pass

    try:
        return try_call({"input": "test"})
    except Exception:
        pass

    return "Could not invoke tool"


if __name__ == "__main__":
    asyncio.run(run_tool_tests())
