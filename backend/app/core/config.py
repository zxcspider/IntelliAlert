from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://intellialert:intellialert123@localhost:5432/intellialert"
    elasticsearch_url: str = "http://localhost:9200"
    raw_alerts_index_prefix: str = "raw_alerts"
    redis_url: str = "redis://localhost:6379/0"
    app_name: str = "IntelliAlert API"
    debug: bool = True
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    deepseek_model: str = "deepseek-chat"
    ai_analysis_enabled: bool = True

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()