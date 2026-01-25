"""
Interactive MCP client with simple agent for math operations.

This client connects to the math MCP server over stdio, loads tools,
and uses a custom lightweight agent to route queries to the appropriate
tools. No complex LLM needed - just pattern matching and tool invocation.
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


async def run_agent_loop():
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("✅ MCP session initialized.")

                tools = await load_mcp_tools(session)
                print(f"🔧 Loaded tools: {[tool.name for tool in tools]}")

                # Create our simple custom agent
                agent = SimpleToolAgent(tools)

                print("\n🧠 Math Agent ready! Try these commands:")
                print("  • 'add 5 and 3' or '5 + 3'")
                print("  • 'multiply 4 by 5' or '4 * 5'")
                print("  • 'what is the magic number?'")
                print("  • Type 'quit' to exit\n")
                
                while True:
                    query = input("> ").strip()
                    if query.lower() == "quit":
                        print("👋 Goodbye!")
                        break

                    try:
                        result = await agent.process_query(query)
                        print(f"\n🤖 {result['output']}\n")
                    except Exception as e:
                        print(f"❌ Error while processing query: {e}\n")

    except Exception as e:
        print(f"🚨 Error initializing agent: {e}")


if __name__ == "__main__":
    asyncio.run(run_agent_loop())
