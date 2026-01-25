"""
Multi-server client example with simple agent.

Demonstrates connecting to multiple MCP servers (math and text) and
routing queries to the appropriate tools.
"""
import asyncio
import sys
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient
from simple_agent import SimpleToolAgent

# Get absolute paths to servers
SCRIPT_DIR = Path(__file__).parent.parent
MATH_SERVER = str(SCRIPT_DIR / "servers" / "math_server.py")
TEXT_SERVER = str(SCRIPT_DIR / "servers" / "text_server.py")


async def main():
    # Create client (no context manager in v0.1.0+)
    client = MultiServerMCPClient(
        {
            "math": {
                "command": sys.executable,  # Use same Python as current process
                "args": [MATH_SERVER],
                "transport": "stdio",
            },
            "text": {
                "command": sys.executable,  # Use same Python as current process
                "args": [TEXT_SERVER],
                "transport": "stdio",
            },
        }
    )
    
    # Get tools directly
    tools = await client.get_tools()
    print(f"✅ Connected to multiple MCP servers")
    print(f"🔧 Loaded tools: {[tool.name for tool in tools]}\n")

    agent = SimpleToolAgent(tools)

    # Test math operations
    print("📝 Testing: (3 + 5) * 12")
    result1 = await agent.process_query("add 3 and 5")
    print(f"🤖 {result1['output']}")
    
    if result1.get('success'):
        result2 = await agent.process_query(f"multiply {result1['result']} by 12")
        print(f"🤖 {result2['output']}\n")
    
    # Test text operations if text server is available
    print("📝 Testing: Remove vowels from 'Hello World'")
    text_result = await agent.process_query("remove vowels from 'Hello World'")
    print(f"🤖 {text_result['output']}")


if __name__ == "__main__":
    asyncio.run(main())
