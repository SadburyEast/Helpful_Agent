import sys
import uuid

from config import validate_settings
from graph import build_graph


def run(question: str) -> str:
    validate_settings()
    app = build_graph()

    initial_state = {
        "question": question,
        "search_queries": [],
        "search_results": [],
        "draft_answer": "",
        "is_sufficient": False,
        "critique": "",
        "iterations": 0,
        "final_answer": "",
    }

    # thread_id lets the MemorySaver checkpointer track this run distinctly from any other 
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}

    result = app.invoke(initial_state, config=config)
    return result["final_answer"]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python main.py "your research question"')
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    print(f"Researching: {question}\n{'=' * 60}")

    answer = run(question)

    print(f"\n{'=' * 60}\nFINAL ANSWER\n{'=' * 60}\n{answer}")
