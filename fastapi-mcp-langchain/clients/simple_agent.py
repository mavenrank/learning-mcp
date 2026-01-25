"""
Simple custom agent that routes user queries to MCP tools.

This agent parses natural language queries, identifies the appropriate tool
to call, extracts parameters, and invokes the tool directly without needing
a full LLM. Perfect for demo/testing scenarios.
"""
import asyncio
import re
from typing import Any, Dict, List, Optional


class SimpleToolAgent:
    """Lightweight agent that routes queries to tools based on pattern matching."""
    
    def __init__(self, tools: List[Any]):
        """Initialize with a list of tools from load_mcp_tools."""
        self.tools = tools
        self.tool_map = {}
        
        # Build a map of tool names to tool objects
        for tool in tools:
            name = getattr(tool, "name", None) or getattr(tool, "tool_name", None)
            if name:
                self.tool_map[name.lower()] = tool
    
    async def process_query(self, query: str) -> Dict[str, Any]:
        """Process a user query and return a result."""
        query_lower = query.lower().strip()
        
        # Pattern matching for different operations
        if "add" in query_lower or "sum" in query_lower or "plus" in query_lower or "+" in query:
            return await self._handle_add(query)
        elif "multiply" in query_lower or "times" in query_lower or "product" in query_lower or "*" in query or "×" in query:
            return await self._handle_multiply(query)
        elif "magic" in query_lower:
            return await self._handle_magic_number()
        elif "remove vowel" in query_lower or "no vowel" in query_lower:
            return await self._handle_remove_vowels(query)
        elif "uppercase" in query_lower or "upper case" in query_lower or "caps" in query_lower:
            return await self._handle_uppercase(query)
        elif "reverse" in query_lower:
            return await self._handle_reverse(query)
        else:
            # Build dynamic help based on available tools
            available_ops = []
            if "add" in self.tool_map:
                available_ops.append("  - Addition: 'add 5 and 3' or '5 + 3'")
            if "multiply" in self.tool_map:
                available_ops.append("  - Multiplication: 'multiply 4 by 5' or '4 * 5'")
            if "magic_number" in self.tool_map:
                available_ops.append("  - Magic number: 'what is the magic number?'")
            if "remove_vowels" in self.tool_map:
                available_ops.append("  - Remove vowels: 'remove vowels from Hello'")
            if "uppercase" in self.tool_map:
                available_ops.append("  - Uppercase: 'uppercase Hello World'")
            if "reverse" in self.tool_map:
                available_ops.append("  - Reverse: 'reverse Hello'")
            
            help_text = "I understand these operations:\n" + "\n".join(available_ops) if available_ops else "No tools available"
            return {
                "success": False,
                "output": f"{help_text}\n\nYour query: '{query}'"
            }
    
    def _extract_numbers(self, text: str) -> List[int]:
        """Extract integer numbers from text."""
        # Find all numbers in the text
        numbers = re.findall(r'-?\d+', text)
        return [int(n) for n in numbers]
    
    async def _handle_add(self, query: str) -> Dict[str, Any]:
        """Handle addition queries."""
        numbers = self._extract_numbers(query)
        
        if len(numbers) < 2:
            return {
                "success": False,
                "output": f"Need two numbers to add. Found: {numbers}"
            }
        
        a, b = numbers[0], numbers[1]
        tool = self.tool_map.get("add")
        
        if not tool:
            return {"success": False, "output": "Add tool not available"}
        
        try:
            result = await self._invoke_tool(tool, {"a": a, "b": b})
            return {
                "success": True,
                "output": f"🧮 {a} + {b} = {result}",
                "tool_used": "add",
                "result": result
            }
        except Exception as e:
            return {"success": False, "output": f"Error calling add: {e}"}
    
    async def _handle_multiply(self, query: str) -> Dict[str, Any]:
        """Handle multiplication queries."""
        numbers = self._extract_numbers(query)
        
        if len(numbers) < 2:
            return {
                "success": False,
                "output": f"Need two numbers to multiply. Found: {numbers}"
            }
        
        a, b = numbers[0], numbers[1]
        tool = self.tool_map.get("multiply")
        
        if not tool:
            return {"success": False, "output": "Multiply tool not available"}
        
        try:
            result = await self._invoke_tool(tool, {"a": a, "b": b})
            return {
                "success": True,
                "output": f"🧮 {a} × {b} = {result}",
                "tool_used": "multiply",
                "result": result
            }
        except Exception as e:
            return {"success": False, "output": f"Error calling multiply: {e}"}
    
    async def _handle_magic_number(self) -> Dict[str, Any]:
        """Handle magic number queries."""
        tool = self.tool_map.get("magic_number")
        
        if not tool:
            return {"success": False, "output": "Magic number tool not available"}
        
        try:
            result = await self._invoke_tool(tool, {})
            return {
                "success": True,
                "output": f"✨ The magic number is: {result}",
                "tool_used": "magic_number",
                "result": result
            }
        except Exception as e:
            return {"success": False, "output": f"Error calling magic_number: {e}"}
    
    async def _invoke_tool(self, tool: Any, params: Dict[str, Any]) -> Any:
        """Invoke a tool with various calling conventions."""
        # Try ainvoke first (async)
        if hasattr(tool, "ainvoke"):
            result = await tool.ainvoke(params)
            # Handle different result formats
            return self._extract_result(result)
        
        # Try synchronous invoke
        if hasattr(tool, "invoke"):
            result = tool.invoke(params)
            return self._extract_result(result)
        
        # Try direct call
        if callable(tool):
            result = tool(**params) if params else tool()
            # Check if it's a coroutine and await it
            if asyncio.iscoroutine(result):
                result = await result
            return self._extract_result(result)
        
        raise RuntimeError(f"Don't know how to invoke tool: {tool}")
    
    def _extract_result(self, result: Any) -> Any:
        """Extract the actual value from various result formats."""
        # If it's a dict with output or result keys
        if isinstance(result, dict):
            if "output" in result:
                return self._extract_result(result["output"])
            if "result" in result:
                return self._extract_result(result["result"])
            return result
        
        # If it's a list of content items (LangChain format)
        if isinstance(result, list) and result:
            # Handle LangChain content format: [{'type': 'text', 'text': '...'}]
            if isinstance(result[0], dict) and "text" in result[0]:
                text_value = result[0]["text"]
                # Try to convert to int if it's a number
                try:
                    return int(text_value)
                except (ValueError, TypeError):
                    return text_value
            return result[0]
        
        return result
    
    def _extract_text_from_query(self, query: str, keywords: List[str]) -> Optional[str]:
        """Extract text content after removing keywords."""
        query_lower = query.lower()
        
        # Try to find text in quotes first
        import re
        quoted = re.findall(r"['\"]([^'\"]+)['\"]", query)
        if quoted:
            return quoted[0]
        
        # Otherwise, find text after the keyword
        for keyword in keywords:
            if keyword in query_lower:
                idx = query_lower.find(keyword) + len(keyword)
                text = query[idx:].strip()
                # Remove common words
                for word in ["from", "the", "this", ":", "-"]:
                    text = text.replace(word, "").strip()
                if text:
                    return text
        
        return None
    
    async def _handle_remove_vowels(self, query: str) -> Dict[str, Any]:
        """Handle remove vowels queries."""
        text = self._extract_text_from_query(query, ["remove vowel", "no vowel"])
        
        if not text:
            return {
                "success": False,
                "output": "Please specify text to remove vowels from. Example: 'remove vowels from Hello'"
            }
        
        tool = self.tool_map.get("remove_vowels")
        if not tool:
            return {"success": False, "output": "Remove vowels tool not available"}
        
        try:
            result = await self._invoke_tool(tool, {"text": text})
            return {
                "success": True,
                "output": f"📝 '{text}' → '{result}'",
                "tool_used": "remove_vowels",
                "result": result
            }
        except Exception as e:
            return {"success": False, "output": f"Error calling remove_vowels: {e}"}
    
    async def _handle_uppercase(self, query: str) -> Dict[str, Any]:
        """Handle uppercase queries."""
        text = self._extract_text_from_query(query, ["uppercase", "upper case", "caps"])
        
        if not text:
            return {
                "success": False,
                "output": "Please specify text to uppercase. Example: 'uppercase hello world'"
            }
        
        tool = self.tool_map.get("uppercase")
        if not tool:
            return {"success": False, "output": "Uppercase tool not available"}
        
        try:
            result = await self._invoke_tool(tool, {"text": text})
            return {
                "success": True,
                "output": f"📝 '{text}' → '{result}'",
                "tool_used": "uppercase",
                "result": result
            }
        except Exception as e:
            return {"success": False, "output": f"Error calling uppercase: {e}"}
    
    async def _handle_reverse(self, query: str) -> Dict[str, Any]:
        """Handle reverse queries."""
        text = self._extract_text_from_query(query, ["reverse"])
        
        if not text:
            return {
                "success": False,
                "output": "Please specify text to reverse. Example: 'reverse hello'"
            }
        
        tool = self.tool_map.get("reverse")
        if not tool:
            return {"success": False, "output": "Reverse tool not available"}
        
        try:
            result = await self._invoke_tool(tool, {"text": text})
            return {
                "success": True,
                "output": f"📝 '{text}' → '{result}'",
                "tool_used": "reverse",
                "result": result
            }
        except Exception as e:
            return {"success": False, "output": f"Error calling reverse: {e}"}
