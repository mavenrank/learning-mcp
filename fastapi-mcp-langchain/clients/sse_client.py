"""
SSE (Server-Sent Events) client example.

This client connects to the MCP server over HTTP using SSE transport.
The server must be running first (use: python servers/sse_app.py)

SSE is useful for:
- Remote access over HTTP
- Web browser compatibility
- Firewall-friendly (uses standard HTTP ports)
"""
import asyncio
import sys
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient
from simple_agent import SimpleToolAgent


async def main():
    """Connect to MCP server via SSE and run queries."""
    print("🌐 Connecting to MCP server via SSE (HTTP)...")
    print("   Make sure the SSE server is running:")
    print("   python servers/sse_app.py\n")
    
    try:
        # Create client (no context manager in v0.1.0+)
        client = MultiServerMCPClient(
            {
                "math": {
                    "url": "http://localhost:8000/sse",
                    "transport": "sse",
                },
            }
        )
        
        # Get tools directly
        tools = await client.get_tools()
        print(f"✅ Connected to SSE server")
        print(f"🔧 Loaded tools: {[tool.name for tool in tools]}\n")

        agent = SimpleToolAgent(tools)

        # Test math operations
        print("📝 Testing: 10 + 15")
        result1 = await agent.process_query("add 10 and 15")
        print(f"🤖 {result1['output']}\n")
        
        print("📝 Testing: 7 * 8")
        result2 = await agent.process_query("multiply 7 by 8")
        print(f"🤖 {result2['output']}\n")
        
        print("📝 Testing: magic number")
        result3 = await agent.process_query("what is the magic number?")
        print(f"🤖 {result3['output']}\n")
            
    except Exception as e:
        print(f"❌ Error connecting to SSE server: {e}")
        print("\n💡 Make sure the server is running:")
        print("   python servers/sse_app.py")


if __name__ == "__main__":
    asyncio.run(main())
