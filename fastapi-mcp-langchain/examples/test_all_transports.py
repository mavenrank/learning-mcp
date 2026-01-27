"""
Comprehensive test of all MCP transport modes.

This script tests:
1. stdio transport (direct)
2. SSE transport (requires server)
3. HTTP transport (requires server)

Run from project root: python examples/test_all_transports.py
"""
import asyncio
import sys
import time
import httpx
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_mcp_adapters.client import MultiServerMCPClient
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from clients.simple_agent import SimpleToolAgent
from clients.http_client import HTTPMCPClient


async def test_stdio():
    """Test stdio transport."""
    print("\n" + "="*60)
    print("🔧 Testing stdio transport")
    print("="*60)
    
    script_dir = Path(__file__).parent.parent
    server_path = str(script_dir / "servers" / "math_server.py")
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[server_path],
    )
    
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("✅ stdio: Connected")
                
                tools = await load_mcp_tools(session)
                print(f"✅ stdio: Loaded {len(tools)} tools")
                
                agent = SimpleToolAgent(tools)
                
                # Test add
                result = await agent.process_query("add 10 and 20")
                print(f"✅ stdio: {result['output']}")
                assert result['success'] and result['result'] == 30
                
                # Test multiply
                result = await agent.process_query("multiply 5 by 6")
                print(f"✅ stdio: {result['output']}")
                assert result['success'] and result['result'] == 30
                
                # Test magic number
                result = await agent.process_query("magic number")
                print(f"✅ stdio: {result['output']}")
                assert result['success'] and result['result'] == 5
                
        print("✅ stdio: All tests passed!\n")
        return True
    except Exception as e:
        print(f"❌ stdio: Error - {e}\n")
        return False


async def test_sse():
    """Test SSE transport."""
    print("\n" + "="*60)
    print(" 🌐 Testing SSE transport")
    print("="*60)
    print("⚠️  SSE server must be running: python servers/sse_app.py")
    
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
        print(f"✅ SSE: Connected to server")
        print(f"✅ SSE: Loaded {len(tools)} tools")
        
        agent = SimpleToolAgent(tools)
        
        # Test add
        result = await agent.process_query("add 15 and 25")
        print(f"✅ SSE: {result['output']}")
        assert result['success'] and result['result'] == 40
        
        # Test multiply
        result = await agent.process_query("multiply 7 by 8")
        print(f"✅ SSE: {result['output']}")
        assert result['success'] and result['result'] == 56
        
        # Test magic number
        result = await agent.process_query("what is the magic number?")
        print(f"✅ SSE: {result['output']}")
        assert result['success'] and result['result'] == 5
        
        print("✅ SSE: All tests passed!\n")
        return True
    except Exception as e:
        print(f"❌ SSE: Error - {e}")
        print("   Make sure SSE server is running: python servers/sse_app.py\n")
        return False


async def test_http():
    """Test HTTP transport."""
    print("\n" + "="*60)
    print("🌐 Testing HTTP transport")
    print("="*60)
    print("⚠️  HTTP server must be running: python servers/http_server.py")
    
    client = HTTPMCPClient("http://localhost:8001")
    
    try:
        # Check server health
        response = await client.client.get(f"{client.base_url}/health")
        if response.status_code != 200:
            print("❌ HTTP: Server is not healthy\n")
            return False
        
      Test HTTP (requires server)
    print("⏳ Waiting 2 seconds before HTTP test...")
    await asyncio.sleep(2)
    results['http'] = await test_http()
    
    #   # Get tools
        tools = await client.get_tools()
        print(f"✅ HTTP: Connected to server")
        print(f"✅ HTTP: Loaded {len(tools)} tools")
        
        agent = SimpleToolAgent(tools)
        
        # Test add
        result = await agent.process_query("add 20 and 30")
        print(f"✅ HTTP: {result['output']}")
        assert result['success'] and result['result'] == 50
        
        # Test multiply
        result = await agent.process_query("multiply 8 by 9")
        print(f"✅ HTTP: {result['output']}")
        assert result['success'] and result['result'] == 72
        
        # Test magic number
        result = await agent.process_query("what is the magic number?")
        print(f"✅ HTTP: {result['output']}")
        assert result['success'] and result['result'] == 5
        
        print("✅ HTTP: All tests passed!\n")
        return True
    except httpx.ConnectError:
        print("❌ HTTP: Connection error")
        print("   Make sure HTTP server is running: python servers/http_server.py\n")
        return False
    except Exception as e:
        print(f"❌ HTTP: Error - {e}\n")
        return False
    finally:
        await client.close()


async def main():
    """Run all transport tests."""
    print("\n" + "="*60)
    print("🧪 MCP Transport Mode Tests")
    print("="*60)
    
    results = {}
    
    # Test stdio (always works)
    results['stdio'] = await test_stdio()
    
    # Test SSE (requires server)
    print("⏳ Waiting 2 seconds before SSE test...")
    await asyncio.sleep(2)
    results['sse'] = await test_sse()
    
    # Summary
    print("\n" + "="*60)
    print("📊 Test Summary")
    print("="*60)
    
    for transport, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{transport.upper()}: {status}")
    
    total = len(results)
    passed = sum(results.values())
    
    print(f"\nTotal: {passed}/{total} transports working")
    
    if passed == total:
        print("\n🎉 All transport modes are working!")
    else:
        print("\n⚠️  Some transport modes failed. See details above.")
    
    print("\n" + "="*60)
    print("Transport Comparison:")
    print("  • stdio:  Fast, local only, auto-starts server")
    print("  • SSE:    Remote access, requires running server, streaming")
    print("  • HTTP:   Remote access, requires running server, REST API")
    print("="*60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
