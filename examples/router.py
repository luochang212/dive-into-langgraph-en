import os
import re
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langgraph.graph import MessagesState
from langgraph.graph import StateGraph, START, END

load_dotenv()

llm = ChatOpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    model="qwen3-coder-plus",
)


# 1) Define a simple tool
def get_weather(city: str) -> str:
    """Return a simple weather string for the given city."""
    return f"It's always sunny in {city}!"


# 2) Create tool agent node
tool_agent = create_agent(
    model=llm,
    tools=[get_weather],
    system_prompt="You are a helpful assistant",
)


def run_tool_agent(state: MessagesState):
    # Pass messages to the agent and return its message stack
    res = tool_agent.invoke({"messages": state["messages"]})
    return {"messages": res["messages"]}


# 3) Router node: simple rule to decide whether the tool is needed
def route(state: MessagesState):
    text = state["messages"][-1].content.lower()
    if re.search(r"weather|temperature|city", text):
        return "tool"
    return "chat"


graph_builder = StateGraph(MessagesState)


def chatbot(state: MessagesState):
    return {"messages": [llm.invoke(state["messages"])]}


graph_builder.add_node("router", lambda s: s)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("tool_agent", run_tool_agent)

graph_builder.add_conditional_edges(
    "router",
    route,
    {"chat": "chatbot", "tool": "tool_agent"},
)

graph_builder.add_edge(START, "router")
graph_builder.add_edge("chatbot", END)
graph_builder.add_edge("tool_agent", END)
graph = graph_builder.compile()

result = graph.invoke({"messages": [HumanMessage(content="Hello, what's the weather in Beijing?")]})
print(result["messages"][-1].content)
