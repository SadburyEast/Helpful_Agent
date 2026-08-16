# This is just a wrapper for Tavily

from tavily import TavilyClient

from config import settings
from state import SearchResult

_client: TavilyClient | None = None


def _get_client() -> TavilyClient:
    global _client
    if _client is None:
        _client = TavilyClient(api_key=settings.tavily_api_key)
    return _client


def tavily_search(query: str) -> list[SearchResult]:
    """Run one search and normalize the response into SearchResult shape"""
    try:
        response = _get_client().search(
            query=query,
            max_results=settings.max_results_per_query,
            search_depth="basic",
        )
    except Exception as exc:
        print(f"  [tavily_search] query failed ({query!r}): {exc}")
        return []

    results: list[SearchResult] = []
    for item in response.get("results", []):
        results.append(
            SearchResult(
                query=query,
                title=item.get("title", ""),
                url=item.get("url", ""),
                content=item.get("content", ""),
            )
        )
    return results
