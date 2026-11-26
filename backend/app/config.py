from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "StudyHelp AI"
    environment: str = "development"
    secret_key: str = "studyhelp-dev-secret-change-in-production-7b9e3d"
    frontend_url: str = "http://localhost:5173"
    database_url: str = "sqlite:///./studyhelp.db"

    # Server-side AI / LLM Configuration
    llm_provider: str = "auto"  # "auto" | "gemini" | "openai" | "demo"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # YouTube Data API v3
    youtube_api_key: str = ""

    # Local OCR
    tesseract_cmd: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def has_openai(self) -> bool:
        return bool(self.openai_api_key and self.openai_api_key.strip())

    @property
    def has_gemini(self) -> bool:
        return bool(self.gemini_api_key and self.gemini_api_key.strip())

    @property
    def has_youtube(self) -> bool:
        return bool(self.youtube_api_key and self.youtube_api_key.strip())

    @property
    def active_llm_mode(self) -> str:
        provider = (self.llm_provider or "").lower().strip()
        if provider == "demo":
            return "demo"
        if provider == "gemini" and self.has_gemini:
            return "gemini"
        if provider == "openai" and self.has_openai:
            return "openai"
        if provider in ("", "auto"):
            if self.has_gemini:
                return "gemini"
            if self.has_openai:
                return "openai"
        return "demo"


@lru_cache
def get_settings() -> Settings:
    return Settings()
