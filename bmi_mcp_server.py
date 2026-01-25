from mcp.server.fastmcp import FastMCP

mcp = FastMCP("BMI")

# Tools
@mcp.tool()
def calculate_bmi(weight: float, height: float) -> str:
    """Calculate BMI (weight in kg, height in meters)"""
    try:
        bmi = weight / (height * height)
        return f"BMI: {bmi:.2f}"
    except Exception:
        return "Invalid input for BMI calculation"

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
