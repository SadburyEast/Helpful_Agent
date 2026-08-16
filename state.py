from typing import TypedDict


class SearchResult(TypedDict):
    query: str
    title: str
    url: str
    content: str

class ResearchState(TypedDict):
    question: str
    search_queries: list[str]
    search_results: list[SearchResult]
    draft_answer: str
    is_sufficient: bool
    critique: str
    iterations: int
    final_answer: str
