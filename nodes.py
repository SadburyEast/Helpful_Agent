import json

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

from config import settings
from state import ResearchState
from tools import tavily_search

llm = ChatOllama(
    model=settings.ollama_model,
    base_url=settings.ollama_base_url,
    temperature=settings.llm_temperature,
)


def _extract_json(text: str) -> dict:
    """Because for some reason local models don't reliably respect 'JSON only' instructions"""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"No JSON object found: {text!r}")
    return json.loads(text[start : end + 1])


def plan_queries(state: ResearchState) -> dict:
    """Turn user's question into concrete search queries"""
    print(f"\n[plan_queries] iteration {state.get('iterations', 0) + 1}")

    prior_context = ""
    if state.get("critique"):
        prior_context = (
            f"\nA previous draft was judged insufficient for this reason: "
            f"{state['critique']}\nGenerate queries that address that gap."
        )

    prompt = (
        f"You are a research assistant. Break the following question into "
        f"{settings.queries_per_round} focused, specific web search queries.\n\n"
        f'Question: "{state["question"]}"{prior_context}\n\n'
        'Respond with ONLY a JSON object: {"queries": ["...", "...", "..."]}'
    )

    response = llm.invoke([SystemMessage(content=prompt)])
    try:
        queries = _extract_json(response.content)["queries"]
    except (ValueError, KeyError, json.JSONDecodeError):
        # Degrade gracefully instead of crashing
        queries = [state["question"]]

    print(f"  queries: {queries}")
    return {"search_queries": queries}


def search(state: ResearchState) -> dict:
    """Run every query through Tavily and accumulate results"""
    print("[search] querying Tavily...")
    new_results = []
    for query in state["search_queries"]:
        results = tavily_search(query)
        print(f"  {query!r} -> {len(results)} results")
        new_results.extend(results)

    return {"search_results": state.get("search_results", []) + new_results}


def synthesize(state: ResearchState) -> dict:
    """Draft an answer grounded in everything gathered so far"""
    print("[synthesize] drafting answer...")

    sources_block = "\n\n".join(
        f"[{i+1}] {r['title']} ({r['url']})\n{r['content']}"
        for i, r in enumerate(state["search_results"])
    ) or "No search results available."

    prompt = (
        f"Question: {state['question']}\n\n"
        f"Sources:\n{sources_block}\n\n"
        "Write a clear, well-organized answer to the question using only "
        "the sources above. Cite sources inline as [1], [2], etc. "
        "If the sources don't fully answer the question, say so explicitly."
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    return {"draft_answer": response.content}


def reflect(state: ResearchState) -> dict:
    """Self-critique the draft and decide whether to loop back for another research pass"""
    print("[reflect] evaluating draft...")

    prompt = (
        f"Question: {state['question']}\n\n"
        f"Draft answer:\n{state['draft_answer']}\n\n"
        "Judge whether this draft fully and accurately answers the "
        "question. Respond with ONLY a JSON object:\n"
        '{"is_sufficient": true|false, "critique": "one sentence on what, '
        'if anything, is missing"}'
    )

    response = llm.invoke([SystemMessage(content=prompt)])
    try:
        verdict = _extract_json(response.content)
        is_sufficient = bool(verdict["is_sufficient"])
        critique = verdict.get("critique", "")
    except (ValueError, KeyError, json.JSONDecodeError):
        is_sufficient, critique = True, ""

    iterations = state.get("iterations", 0) + 1
    print(f"  sufficient={is_sufficient} critique={critique!r}")
    return {"is_sufficient": is_sufficient, "critique": critique, "iterations": iterations}


def finalize(state: ResearchState) -> dict:
    """Package the final answer, including a source list, for return."""
    print("[finalize] wrapping up")

    seen_urls = set()
    sources = []
    for r in state["search_results"]:
        if r["url"] and r["url"] not in seen_urls:
            seen_urls.add(r["url"])
            sources.append(f"- {r['title']}: {r['url']}")

    footer = "\n\nSources:\n" + "\n".join(sources) if sources else ""
    return {"final_answer": state["draft_answer"] + footer}
