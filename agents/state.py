"""Agent state definition for LangGraph."""

from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State passed between nodes in the agent graph."""

    messages: Annotated[list[BaseMessage], add_messages]
    rag_context: str
