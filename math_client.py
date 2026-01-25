import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Math Server Parameters (uses the local math_mcp_server.py)
server_params = StdioServerParameters(
    command="python",
    args=["math_mcp_server.py"],
    env=None,
)

async def main():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            response = await session.list_prompts()
            print("\n/////////////////prompts//////////////////")
            for prompt in response.prompts:
                print(prompt)

            response = await session.list_resources()
            print("\n/////////////////resources//////////////////")
            for resource in response.resources:
                print(resource)

            response = await session.list_resource_templates()
            print("\n/////////////////resource_templates//////////////////")
            for resource_template in response.resourceTemplates:
                print(resource_template)

            response = await session.list_tools()
            print("\n/////////////////tools//////////////////")
            for tool in response.tools:
                print(tool)

            prompt = await session.get_prompt("example_prompt", arguments={"question": "what is 2+2"})
            print("\n/////////////////prompt//////////////////")
            print(prompt.messages[0].content.text)

            content, mime_type = await session.read_resource("greeting://Alice")
            print("\n/////////////////content//////////////////")
            try:
                print(mime_type[1][0].text)
            except Exception:
                print(content)

            result = await session.call_tool("add", arguments={"a": 2, "b": 2})
            print("\n/////////////////result//////////////////")
            print(result.content[0].text)

if __name__ == "__main__":
    asyncio.run(main())
