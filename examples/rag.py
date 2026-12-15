"""
RAG example based on the Alibaba Bailian platform API

Reference: https://docs.langchain.com/oss/python/langchain/rag#build-a-rag-agent-with-langchain
"""

import os

import bs4
import requests

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_text_splitters import RecursiveCharacterTextSplitter


# Load model configuration
load_dotenv()


# Load model
llm = ChatOpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    model="qwen3-coder-plus",
    temperature=0.7,
)


# Initialize in-memory vector store (DashScope exposes an OpenAI-compatible Embeddings API)
embeddings = OpenAIEmbeddings(
    model="text-embedding-v4",
    dimensions=1024,
    check_embedding_ctx_length=False,  # Disable local token splitting and send the raw text
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
)
vector_store = InMemoryVectorStore(embedding=embeddings)

bs4_strainer = bs4.SoupStrainer(class_=("post",))


def load_web_page(url: str, strainer: bs4.SoupStrainer | None = None) -> list[Document]:
    """Scrape a web page and extract its text"""
    response = requests.get(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
        },
        timeout=30,
    )
    response.raise_for_status()
    soup = bs4.BeautifulSoup(response.text, "html.parser", parse_only=strainer)
    return [Document(page_content=soup.get_text(), metadata={"source": url})]


docs = load_web_page("https://luochang212.github.io/posts/quick_bi_intro/", bs4_strainer)

assert len(docs) == 1
# print(f"Total characters: {len(docs[0].page_content)}")
# print(docs[0].page_content[:500])

# Text chunking
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,  # chunk size (characters)
    chunk_overlap=200,  # chunk overlap (characters)
    add_start_index=True,  # track index in original document
)
all_splits = text_splitter.split_documents(docs)

# print(f"Split blog post into {len(all_splits)} sub-documents.")

# Add documents to vector store
document_ids = vector_store.add_documents(documents=all_splits)

# print(document_ids[:3])


# Create context retrieval tool
@tool(response_format="content_and_artifact")
def retrieve_context(query: str):
    """Retrieve information to help answer a query."""
    retrieved_docs = vector_store.similarity_search(query, k=2)
    serialized = "\n\n".join(
        (f"Source: {doc.metadata}\nContent: {doc.page_content}") for doc in retrieved_docs
    )
    return serialized, retrieved_docs


# Create ReAct Agent
agent = create_agent(
    llm,
    tools=[retrieve_context],
    system_prompt=(
        # If desired, specify custom instructions
        "You have access to a tool that retrieves context from a blog post. "
        "Use the tool to help answer user queries."
    ),
)

# Test ReAct Agent
query = "What are the limitations of the current Agent capabilities?"

for event in agent.stream(
    {"messages": [{"role": "user", "content": query}]},
    stream_mode="values",
):
    event["messages"][-1].pretty_print()
