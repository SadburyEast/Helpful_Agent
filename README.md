# Research Agent (LangGraph)

A small agentic research assistant built with LangGraph. It plans search
queries, searches the web via Tavily, drafts an answer with a local Qwen
model, and critiques its own draft — looping back to do more
research if the draft falls short.

## Architecture

```
plan_queries --> search --> synthesize --> reflect --> sufficient --> finalize --> END
     ^                                                |
     ----------------------------------- insufficient, iterations < max
```

| Node            | Responsibility                                              |
|-----------------|--------------------------------------------------------------|
| `plan_queries`  | LLM breaks the question into concrete search queries         |
| `search`        | Runs each query through the Tavily API, accumulates results  |
| `synthesize`    | LLM drafts a cited answer from all accumulated sources       |
| `reflect`       | LLM critiques the draft; decides whether to loop or stop     |
| `finalize`      | Appends a source list and returns the final answer           |


### Design choices
- **Typed state** (`state.py`) — every node's inputs/outputs are explicit
- **Config isolated** (`config.py`) — no magic numbers/strings buried in
  node logic; fails fast with a clear error if `TAVILY_API_KEY` is missing.
- **Tool call isolated** (`tools.py`) — Tavily's response shape only needs
  to be understood in one place, and a failed query degrades gracefully
  instead of crashing the whole run.
- **Checkpointer** (`MemorySaver` in `graph.py`) — the graph is compiled
  with persistence support, which is what you'd need to pause/resume or
  add a human-in-the-loop step in a real deployment.

## Setup

1. Install [Ollama](https://ollama.com) and pull the model:
   ```bash
   ollama pull frob/qwen3.5-instruct:9b # this is the model I used for testing
   ```
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set environment variables:
   ```bash
   touch .env 
   # Then add in Tavily API key, Model name and Model's base url,
   # which is usually http://localhost:11434 for ollama
   # Tavily has a free tier for their API
   ```

## Run

```bash
python main.py "What problems lead to the arab spring?"
```
