from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    openai_api_key: Optional[str] = None
    default_external_model: str = "gpt-4o-mini"
    default_local_model: str = "mistral"      # for Ollama
    ollama_base_url: str = "http://localhost:11434"
    sovereign_cloud_url: Optional[str] = None  # Azure EU, OVH, etc.

    # Classification tuning
    min_confidence_threshold: float = 0.6

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
