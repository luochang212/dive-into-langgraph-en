"""
langmem memory example
"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langgraph.store.memory import InMemoryStore
from langmem import create_manage_memory_tool, create_search_memory_tool
from langchain.messages import HumanMessage


def main():
    load_dotenv()

    llm = ChatOpenAI(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url=os.getenv("DASHSCOPE_BASE_URL"),
        model="qwen3-coder-plus",
    )

    # Create an agent with memory
    memory_store = InMemoryStore()

    agent = create_agent(
        model=llm,
        tools=[
            # Tool to create, update, and delete memories
            create_manage_memory_tool(store=memory_store, namespace=("memories",)),
            # Tool to search existing memories
            create_search_memory_tool(store=memory_store, namespace=("memories",)),
        ],
    )

    # Run the example: have a simple conversation with the agent
    response = agent.invoke(
        {"messages": [HumanMessage(content="Please remember that I like programming.")]}
    )
    print("Agent response:", response["messages"][-1].content)

    # Search memories to verify that they were stored
    search_result = agent.invoke(
        {"messages": [HumanMessage(content="Do you remember what I like?")]}
    )
    print("Memory search result:", search_result["messages"][-1].content)


if __name__ == "__main__":
    main()
