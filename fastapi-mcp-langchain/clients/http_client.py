"""HTTP client for MCP server using REST API."""
import sys
import asyncio
import httpx
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))
from simple_agent import SimpleToolAgent

class HTTPMCPClient:
    """Client for MCP server using HTTP REST API."""
    
    def __init__(self, base_url: str = "http://localhost:8001"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def get_tools(self):
        """Fetch available tools from HTTP server."""
        response = await self.client.get(f"{self.base_url}/tools")
        response.raise_for_status()
        tools_data = response.json()
        
        # Convert to tool objects compatible with SimpleToolAgent
        tools = []
        for tool_info in tools_data:
            # Create a tool function that calls the HTTP endpoint
            # Use closure to capture tool_name
            def make_tool_func(name):
                async def tool_func(**kwargs):
                    return await self.call_tool(name, kwargs)
                return tool_func
            
            tool_func = make_tool_func(tool_info["name"])
            
            # Set attributes for SimpleToolAgent compatibility
            tool_func.name = tool_info["name"]
            tool_func.description = tool_info["description"]
            tools.append(tool_func)
        
        return tools
    
    async def call_tool(self, tool_name: str, arguments: dict):
        """Call a tool via HTTP POST."""
        response = await self.client.post(
            f"{self.base_url}/tools/call",
            json={"tool_name": tool_name, "arguments": arguments}
        )
        response.raise_for_status()
        result = response.json()
        
        if result["success"]:
            return result["result"]
        else:
            raise Exception(result.get("error", "Unknown error"))
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()

async def main():
    """Connect to MCP server via HTTP and run queries."""
    print("🌐 Connecting to MCP server via HTTP REST API...")
    print("   Make sure the HTTP server is running:")
    print("   python servers/http_server.py\n")
    
    client = HTTPMCPClient("http://localhost:8001")
    
    try:
        # Check server health
        response = await client.client.get(f"{client.base_url}/health")
        if response.status_code != 200:
            print("❌ Server is not healthy")
            return
        
        # Get tools
        tools = await client.get_tools()
        print(f"✅ Connected to HTTP server")
        print(f"🔧 Loaded tools: {[tool.name for tool in tools]}\n")

        agent = SimpleToolAgent(tools)

        # Test math operations
        print("📝 Testing: 12 + 18")
        result1 = await agent.process_query("add 12 and 18")
        print(f"🤖 {result1['output']}\n")
        
        print("📝 Testing: 9 * 7")
        result2 = await agent.process_query("multiply 9 by 7")
        print(f"🤖 {result2['output']}\n")
        
        print("📝 Testing: magic number")
        result3 = await agent.process_query("what is the magic number?")
        print(f"🤖 {result3['output']}\n")
        
        print("✅ All HTTP tests completed!")
        
    except httpx.ConnectError:
        print("❌ Error connecting to HTTP server")
        print("   Make sure the server is running:")
        print("   python servers/http_server.py")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())
