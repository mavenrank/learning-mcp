"""HTTP REST API server for MCP math tools."""
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))
from math_server import mcp

app = FastAPI(title="MCP HTTP Server", version="1.0.0")

class ToolRequest(BaseModel):
    """Request to call a tool."""
    tool_name: str
    arguments: Dict[str, Any]

class ToolResponse(BaseModel):
    """Response from tool execution."""
    success: bool
    result: Any
    error: Optional[str] = None

class ToolInfo(BaseModel):
    """Information about a tool."""
    name: str
    description: str
    parameters: Dict[str, Any]

@app.get("/")
async def root():
    """API information."""
    return {
        "name": "MCP HTTP Server",
        "version": "1.0.0",
        "description": "REST API for MCP math tools",
        "endpoints": {
            "/tools": "List available tools (GET)",
            "/tools/call": "Call a tool (POST)",
            "/health": "Health check (GET)",
        }
    }

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "message": "Server is running"}

@app.get("/tools", response_model=List[ToolInfo])
async def list_tools():
    """List all available tools."""
    # Hardcoded tool definitions matching math_server.py
    tools = [
        {
            "name": "add",
            "description": "Add two numbers",
            "parameters": {
                "a": {"type": "int", "required": True},
                "b": {"type": "int", "required": True}
            }
        },
        {
            "name": "multiply",
            "description": "Multiply two numbers",
            "parameters": {
                "a": {"type": "int", "required": True},
                "b": {"type": "int", "required": True}
            }
        },
        {
            "name": "magic_number",
            "description": "Return the magic number",
            "parameters": {}
        }
    ]
    
    return tools

@app.post("/tools/call", response_model=ToolResponse)
async def call_tool(request: ToolRequest):
    """Execute a tool with given arguments."""
    tool_name = request.tool_name
    arguments = request.arguments
    
    # Map tool names to actual functions
    tool_map = {
        "add": lambda a, b: a + b,
        "multiply": lambda a, b: a * b,
        "magic_number": lambda: 5
    }
    
    # Check if tool exists
    if tool_name not in tool_map:
        raise HTTPException(
            status_code=404,
            detail=f"Tool '{tool_name}' not found. Available tools: {list(tool_map.keys())}"
        )
    
    try:
        # Call the tool
        result = tool_map[tool_name](**arguments)
        
        return {
            "success": True,
            "result": result,
            "error": None
        }
    except TypeError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid arguments for tool '{tool_name}': {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error executing tool '{tool_name}': {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    print("🌐 Starting MCP HTTP REST API server...")
    print("📖 API docs available at: http://127.0.0.1:8001/docs")
    print("🔧 Interactive API at: http://127.0.0.1:8001/redoc")
    uvicorn.run(app, host="127.0.0.1", port=8001)
