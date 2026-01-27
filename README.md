# learning-mcp

This workspace contains example MCP servers and clients based on the tutorial.

Prerequisites

- A Python virtual environment with the required packages installed. You mentioned you already set up `.venv` and installed dependencies.

Windows (PowerShell) quick commands

Activate venv:

```powershell
.\.venv\Scripts\Activate.ps1
```

Run the Math MCP server (stdio):

```powershell
python math_mcp_server.py
```

In another terminal, run the client that talks to the server via stdio:

```powershell
python math_client.py
```

Run the BMI server over HTTP (streamable-http):

```powershell
python bmi_mcp_server.py
```

LangGraph examples

- `langgraph_agent.py` — example integrating MCP client with LangGraph (requires Google API key and LangGraph dependencies).
- `multi_mcp_langgraph.py` — example using a `MultiServerMCPClient` to connect to multiple MCP servers.

Notes

- Replace `YOUR_GOOGLE_API_KEY` in the LangGraph examples before running.
- Ensure the `.venv` is activated so `python` points to the environment with installed dependencies.

# learning-mcp
