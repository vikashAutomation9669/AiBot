"""Web search tool using DuckDuckGo (no API key required)."""

from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool

from app.config import Settings
from app.logging import get_logger

logger = get_logger(__name__)


def create_web_search_tool(settings: Settings):
    """Create a web search tool bound to application settings."""

    search = DuckDuckGoSearchRun(max_results=settings.web_search_max_results)

    @tool
    def web_search(query: str) -> str:
        """Search the web for current information on a topic.

        Args:
            query: The search query string.
        """
        try:
            results = search.invoke(query)
            logger.info("web_search_used", query=query, result_length=len(results))
            return results or "No results found."
        except Exception as exc:
            logger.warning("web_search_error", query=query, error=str(exc))
            return f"Web search failed: {exc}"

    return web_search
