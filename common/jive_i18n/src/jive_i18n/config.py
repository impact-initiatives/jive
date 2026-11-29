from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    FALLBACK_LOCALE: str = "en"


settings = Settings()
