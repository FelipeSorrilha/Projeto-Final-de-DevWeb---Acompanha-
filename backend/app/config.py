from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    cors_origins: str = "http://localhost:3000"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"
    jwt_secret: str
    jwt_expira_minutos: int = 120
    database_url: str = "sqlite:///./local.db"


settings = Settings()