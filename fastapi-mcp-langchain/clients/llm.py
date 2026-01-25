"""
Simple LLM initializer used by the tutorial examples.

This module provides `initialize_azure_model()` which returns a lightweight
stub LLM compatible with simple agent usage in these examples. Replace with
your real LangChain/Azure initialization when you want to connect to a real
model.
"""
import asyncio
from typing import Any, Dict


class MockModel:
    async def ainvoke(self, request: Dict[str, Any]) -> Dict[str, Any]:
        # Expecting {'messages': <str>}
        msg = request.get("messages")
        if not isinstance(msg, str):
            return {"output": ""}

        # Very small helpers: try to compute simple arithmetic expressions
        try:
            # Only allow digits and arithmetic symbols
            safe_chars = set("0123456789+-*/(). %")
            if set(msg) <= safe_chars:
                # Evaluate in a very restricted namespace
                result = eval(msg, {"__builtins__": {}}, {})
                return {"output": str(result)}
        except Exception:
            pass

        # Default behavior: echo
        await asyncio.sleep(0)  # make it async
        return {"output": f"Echo: {msg}"}

    def bind_tools(self, tools: Any):
        """Accept tools from an agent and return a bound model.

        Some agent factories call `bind_tools` (or similar) on the LLM to
        attach tool-call capabilities. Provide a minimal implementation that
        stores the tools and returns `self` so the mock can be used by
        `create_agent` or similar helpers.
        """
        self._tools = tools
        return self

    # Backwards compatibility: some libs use a different name
    def bindtools(self, tools: Any):
        return self.bind_tools(tools)

    # Optional synchronous wrapper used by some adapters
    def invoke(self, request: Dict[str, Any]) -> Dict[str, Any]:
        return asyncio.get_event_loop().run_until_complete(self.ainvoke(request))


def initialize_azure_model():
    """Return a lightweight mock model.

    Replace this with your real LangChain or Azure OpenAI initializer as
    needed. The mock supports `ainvoke({"messages": str})`.
    """
    return MockModel()
