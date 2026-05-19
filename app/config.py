from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Required
    openai_api_key: str
    pinecone_api_key: str
    index_name: str

    # Optional with defaults
    openai_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    tenant_data_dir: str = "../api/data/tenants"
    chunk_size: int = 1200
    chunk_overlap: int = 200
    cors_origins: str = "*"
    port: int = 8000
    log_level: str = "info"

    def get_cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]


settings = Settings()
