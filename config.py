import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()  # reads .env in the current directory, remember to make one with your API key


@dataclass(frozen=True)
class Settings:
    # Ollama (Qwen 3.5) 
    ollama_model: str = os.getenv("OLLAMA_MODEL", "frob/qwen3.5-instruct:9b")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    llm_temperature: float = 0.2

    # Tavily
    tavily_api_key: str = os.getenv("TAVILY_API_KEY", "")
    max_results_per_query: int = 4

    # Agent behavior
    queries_per_round: int = 3
    max_iterations: int = 3


settings = Settings()


def validate_settings() -> None:
    """Check if you've actually loaded your API and model."""
    if not settings.tavily_api_key or not settings.ollama_model:
        raise RuntimeError(
            "TAVILY_API_KEY or OLLAMA_MODEL is missing. Export them or put them in a .env file:\n"
            "  export TAVILY_API_KEY=tvly-xxxxxxxx\n"
            "  export OLLAMA_MODEL=frob/qwen3.5-instruct:9b"
        )