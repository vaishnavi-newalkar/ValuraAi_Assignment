from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "ValuraAI"
    env: str = "development"
    debug: bool = False
    valura_openai_api_key: str = ""
    groq_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    max_tokens: int = 60
    temperature: float = 0.1
    classifier_timeout_s: float = 2.0
    sse_retry_ms: int = 1000

    model_config = {"env_file": ".env"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
