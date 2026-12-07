from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    APP_NAME: str = "Expense Tracker AI Service"
    APP_ENV: str = "development"
    AI_SERVICE_PORT: int = 8000
    NODE_API_URL: str = "http://localhost:5000"
    NODE_INTERNAL_TOKEN: str
    GEMINI_API_KEY: str
    GEMINI_MODEL: str 

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

settings = Settings()