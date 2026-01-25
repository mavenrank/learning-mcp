from mcp.server.fastmcp import FastMCP

text_mcp = FastMCP("Text")


@text_mcp.tool()
def remove_vowels(text: str) -> str:
    """Remove vowels from the given text"""
    vowels = "aeiouAEIOU"
    return ''.join(char for char in text if char not in vowels)


@text_mcp.tool()
def uppercase(text: str) -> str:
    """Convert text to uppercase"""
    return text.upper()


@text_mcp.tool()
def reverse(text: str) -> str:
    """Reverse the given text"""
    return text[::-1]


if __name__ == "__main__":
    text_mcp.run(transport="stdio")
