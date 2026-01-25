"""
Minimal stdio client example with simple agent.

Connects to the math MCP server over stdio and runs a multi-step query
using the custom SimpleToolAgent.
"""
import asyncio
import sys
from pathlib import Path

from langchain_mcp_adapters.tools import load_mcp_tools
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from simple_agent import SimpleToolAgent

# Get absolute path to server
SCRIPT_DIR = Path(__file__).parent.parent
SERVER_PATH = str(SCRIPT_DIR / "servers" / "math_server.py")

server_params = StdioServerParameters(
    command=sys.executable,  # Use same Python as current process
    args=[SERVER_PATH],
)


async def run_agent():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("✅ Connected to MCP server")

            tools = await load_mcp_tools(session)
            print(f"🔧 Loaded tools: {[tool.name for tool in tools]}")

            agent = SimpleToolAgent(tools)
            
            # Run a sample query
            query = "What is 3 times 10 plus 5?"
            print(f"\n📝 Query: {query}")
            
            # First multiply 3 * 10
            result1 = await agent.process_query("multiply 3 by 10")
            print(f"🤖 {result1['output']}")
            
            # Then add 5
            if result1.get('success'):
                result2 = await agent.process_query(f"add {result1['result']} and 5")
                print(f"🤖 {result2['output']}")
                return result2
            
            return result1


if __name__ == "__main__":
    result = asyncio.run(run_agent())
    print(result)
