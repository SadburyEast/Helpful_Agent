from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from config import settings
from nodes import finalize, plan_queries, reflect, search, synthesize
from state import ResearchState


def _should_continue(state: ResearchState) -> str:
    """Conditional edge function: loop back for another research pass or finalize."""
    if state["is_sufficient"] or state["iterations"] >= settings.max_iterations:
        return "finalize"
    return "plan_queries"


def build_graph():
    graph = StateGraph(ResearchState)

    graph.add_node("plan_queries", plan_queries)
    graph.add_node("search", search)
    graph.add_node("synthesize", synthesize)
    graph.add_node("reflect", reflect)
    graph.add_node("finalize", finalize)

    graph.set_entry_point("plan_queries")
    graph.add_edge("plan_queries", "search")
    graph.add_edge("search", "synthesize")
    graph.add_edge("synthesize", "reflect")

    graph.add_conditional_edges(
        "reflect",
        _should_continue,
        {"plan_queries": "plan_queries", "finalize": "finalize"},
    )

    graph.add_edge("finalize", END)

    checkpointer = MemorySaver()
    return graph.compile(checkpointer=checkpointer)
