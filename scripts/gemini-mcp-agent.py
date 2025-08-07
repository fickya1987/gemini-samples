import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
import os

# Get the Gemini API key from the environment variable
api_key = os.environ.get("GEMINI_API_KEY")

# Create Gemini instance LLM class
model = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",  # or "gemini-2.0-flash"
    temperature=0.7,
    max_retries=2,
    google_api_key=api_key,
)


async def main():
    client = MultiServerMCPClient(
        {
            "airbnb": {
                "command": "npx",
                "args": ["-y", "@openbnb/mcp-server-airbnb", "--ignore-robots-txt"],
                "transport": "stdio",
            },
            # Add more or your own servers here, works with remote servers too via sse
            # "weather": {
            #     "url": "http://localhost:8000/sse",  # Ensure the weather server is running
            #     "transport": "sse",
            # },
        }
    )
    # Create ReAct Agent with MCP servers
    tools = await client.get_tools()
    graph = create_react_agent(model, tools)

    # Initialize conversation history using simple tuples
    inputs = {"messages": []}

    print("Agent is ready. Type 'exit' to quit.")
    while True:
        user_input = input("You: ")
        if user_input.lower() == "exit":
            print("Exiting chat.")
            break

        # Append user message to history
        inputs["messages"].append(("user", user_input))

        # call our graph with streaming to see the steps
        async for state in graph.astream(inputs, stream_mode="values"):
            last_message = state["messages"][-1]
            last_message.pretty_print()

        # update the inputs with the agent's response
        inputs["messages"] == state["messages"]


if __name__ == "__main__":
    asyncio.run(main())
