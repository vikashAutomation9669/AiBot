"""LangGraph ReAct agent with calculator and web search tools."""

import re
from typing import Literal

from langchain_core.messages import AIMessage, BaseMessage, SystemMessage
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode

from agents.state import AgentState
from app.config import Settings
from app.logging import get_logger
from prompts.system_prompts import CHAT_SYSTEM_PROMPT, RAG_CONTEXT_TEMPLATE
from services.llm.base import LLMProvider
from tools.calculator import calculator
from tools.web_search import create_web_search_tool

logger = get_logger(__name__)

_TOOL_KEYWORDS = (
    "weather", "search", "look up", "lookup", "current", "today", "news",
    "calculate", "compute", "temperature", "forecast",
)
_MATH_PATTERN = re.compile(r"\d+\s*[\+\-\*\/\^]\s*\d+|\(\s*\d+")


def _needs_tools(text: str) -> bool:
    """Heuristic: only run the slow tool loop when the message likely needs it."""
    lowered = text.lower()
    if any(keyword in lowered for keyword in _TOOL_KEYWORDS):
        return True
    return bool(_MATH_PATTERN.search(text))


class ChatAgent:
    """Builds and runs a LangGraph agent with tool calling."""

    def __init__(self, llm_provider: LLMProvider, settings: Settings) -> None:
        self._provider = llm_provider
        self._settings = settings
        self._tools = [calculator, create_web_search_tool(settings)]
        self._graph = self._build_graph()

    def _build_system_messages(self, messages: list, rag_context: str) -> list[BaseMessage]:
        system_parts = [CHAT_SYSTEM_PROMPT]
        if rag_context:
            system_parts.append(RAG_CONTEXT_TEMPLATE.format(context=rag_context))
        return [SystemMessage(content="\n\n".join(system_parts)), *messages]

    def _build_graph(self):
        llm = self._provider.get_chat_model(streaming=False).bind_tools(self._tools)
        tool_node = ToolNode(self._tools)

        async def call_model(state: AgentState) -> dict:
            messages = list(state["messages"])
            rag_context = state.get("rag_context", "")
            full_messages = self._build_system_messages(messages, rag_context)
            response = await llm.ainvoke(full_messages)
            return {"messages": [response]}

        def should_continue(state: AgentState) -> Literal["tools", "__end__"]:
            last = state["messages"][-1]
            if isinstance(last, AIMessage) and last.tool_calls:
                return "tools"
            return END

        graph = StateGraph(AgentState)
        graph.add_node("agent", call_model)
        graph.add_node("tools", tool_node)
        graph.set_entry_point("agent")
        graph.add_conditional_edges("agent", should_continue)
        graph.add_edge("tools", "agent")

        return graph.compile()

    async def invoke(self, messages: list, rag_context: str = "") -> str:
        """Run the agent and return the final assistant text."""
        user_text = messages[-1].content if messages else ""
        if isinstance(user_text, str) and not _needs_tools(user_text):
            llm = self._provider.get_chat_model(streaming=False)
            full_messages = self._build_system_messages(messages, rag_context)
            response = await llm.ainvoke(full_messages)
            content = response.content
            return content if isinstance(content, str) else str(content)

        result = await self._graph.ainvoke(
            {"messages": messages, "rag_context": rag_context},
        )
        final_messages = result["messages"]

        for msg in reversed(final_messages):
            if isinstance(msg, AIMessage) and msg.content and not msg.tool_calls:
                content = msg.content
                return content if isinstance(content, str) else str(content)

        logger.warning("agent_no_final_response")
        return "I was unable to generate a response. Please try again."

    async def stream_tokens(
        self,
        messages: list,
        rag_context: str = "",
    ):
        """Stream tokens immediately; use tool loop only when heuristics match."""
        full_messages = self._build_system_messages(messages, rag_context)
        user_text = messages[-1].content if messages else ""
        user_text = user_text if isinstance(user_text, str) else str(user_text)

        if _needs_tools(user_text):
            logger.info("stream_using_tool_graph", reason="heuristic_match")
            result = await self._graph.ainvoke(
                {"messages": messages, "rag_context": rag_context},
            )
            for msg in reversed(result["messages"]):
                if isinstance(msg, AIMessage) and msg.content and not msg.tool_calls:
                    content = msg.content if isinstance(msg.content, str) else str(msg.content)
                    yield content
                    return
            return

        # Fast path: stream directly without tool binding or pre-flight LLM call
        llm = self._provider.get_chat_model(streaming=True)
        async for chunk in llm.astream(full_messages):
            if chunk.content:
                text = chunk.content if isinstance(chunk.content, str) else str(chunk.content)
                yield text
