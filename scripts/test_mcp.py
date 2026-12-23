
import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server_parameters = StdioServerParameters(
        command="python",
        args=["-m", "ecowatch.mcp_server"],
        env={"PYTHONPATH": "src"},
    )

    async with stdio_client(server_parameters) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            print("\n===== ECOWATCH MCP TEST =====")

            result = await session.list_tools()

            print("\nAvailable MCP tools:")

            for tool in result.tools:
                print(f"- {tool.name}: {tool.description}")

            print("\n===== TEST TOOL CALLS =====")

            for tool_name, arguments in [
                ("total_trees", {}),
                ("health_distribution", {}),
                ("poor_health_trees", {}),
                ("search_tree", {"tree_id": "T001"}),
                ("tallest_trees", {"limit": 5}),
            ]:
                result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                print(f"\n{tool_name}:")
                for item in result.content:
                    if hasattr(item, "text"):
                        print(item.text)


if __name__ == "__main__":
    asyncio.run(main())
