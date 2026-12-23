
import asyncio
import re
import json

from ollama import chat
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


MODEL = "llama3.2:1b"


def normalise_schema(schema):
    """Convert MCP schema types into standard JSON Schema types."""
    if isinstance(schema, dict):
        schema = dict(schema)

        if schema.get("type") == "dict":
            schema["type"] = "object"

        if schema.get("type") == "list":
            schema["type"] = "array"

        for key, value in schema.items():
            schema[key] = normalise_schema(value)

    elif isinstance(schema, list):
        schema = [normalise_schema(item) for item in schema]

    return schema


def get_tool_output(result):
    """Extract actual MCP result text."""
    if result.isError:
        return "MCP tool returned an error."

    output = []

    for item in result.content:
        if hasattr(item, "text"):
            output.append(item.text)

    if output:
        return "\n".join(output)

    if getattr(result, "structuredContent", None):
        return json.dumps(result.structuredContent, indent=2)

    return "No matching records were returned."

def route_question(question):
    """Route common ecological questions without relying on the LLM."""

    q = question.lower()

    if "poor health" in q or "unhealthy" in q:
        return "poor_health_trees", {}

    if any(word in q for word in ["tallest", "highest", "largest tree"]):
        return "tallest_trees", {"limit": 5}
    
    if any(word in q for word in [
       "risk summary",
       "risk assessment",
       "ecological risk",
       "monitoring summary",
    ]):
        return "ecological_risk_summary", {}

    if "species" in q and (
       "health" in q or "distribution" in q
    ):
        return "species_health_distribution", {}

    if "distribution" in q or "breakdown" in q:
        if "health" in q:
            return "health_distribution", {}

    match = re.search(r"\bT\d+\b", question, re.IGNORECASE)
    if match:
        return "search_tree", {"tree_id": match.group(0).upper()}

    if any(phrase in q for phrase in [
        "how many trees",
        "total trees",
        "number of trees",
        "tree count",
    ]):
        return "total_trees", {}

    return None


async def main():
    server_parameters = StdioServerParameters(
        command="python",
        args=["-m", "ecowatch.mcp_server"],
        env={"PYTHONPATH": "src"},
    )

    async with stdio_client(server_parameters) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            mcp_tools = await session.list_tools()

            ollama_tools = []

            for tool in mcp_tools.tools:
                ollama_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": normalise_schema(tool.inputSchema),
                    },
                })

            print("\nEcoWatch MCP Agent is ready.")
            print("Available tools:", [t.name for t in mcp_tools.tools])

            while True:
                question = input("\nYou: ").strip()

                if question.lower() in {"exit", "quit"}:
                    print("EcoWatch stopped.")
                    break

                if not question:
                    continue

                messages = [
                    {
                        "role": "system",
                        "content": (
                            "You are an ecological database assistant. "
                            "Select the single most relevant database tool. "
                            "For search_tree, always extract the tree ID "
                            "from the user's question and provide tree_id. "
                            "Do not answer factual database questions from memory."
                        ),
                    },
                    {"role": "user", "content": question},
                ]

                try:
                    # First try deterministic routing for common questions.
                    routed = route_question(question)

                    if routed:
                        name, arguments = routed
                        print(f"\n[Python router selected: {name}]")
                    else:
                        # Use Ollama for questions the router does not recognise.
                        response = await asyncio.to_thread(
                            chat,
                            model=MODEL,
                            messages=messages,
                            tools=ollama_tools,
                        )

                        tool_calls = response.message.tool_calls or []

                        if not tool_calls:
                            print(
                                "\nEcoWatch: I could not identify a suitable "
                                "database tool for that question."
                            )
                            continue

                        tool_call = tool_calls[0]
                        name = tool_call.function.name
                        arguments = tool_call.function.arguments

                        if not isinstance(arguments, dict):
                            arguments = {}

                        print(f"\n[Ollama selected: {name}]")

                    if name == "search_tree" and not arguments.get("tree_id"):
                        print("\nEcoWatch: Please provide a valid tree ID.")
                        continue

                    print(f"[Calling MCP tool: {name}]")

                    result = await session.call_tool(
                        name,
                        arguments=arguments,
                    )

                    print("\nEcoWatch — verified database result:")
                    print(get_tool_output(result))
                except Exception as error:
                    print("\nEcoWatch error:", str(error))

if __name__ == "__main__":
    asyncio.run(main())
