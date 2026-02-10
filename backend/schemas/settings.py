from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration from environment variables."""
    
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    DATABASE_URL: str
    AIRPORTS_CSV_URL: str
    OPENFLIGHTS_CSV_URL: str
    OPENFLIGHTS_AIRLINES_URL: str
    
    model_config = SettingsConfigDict(
        env_file=('.env', '../.env'),
        env_file_encoding='utf-8',
        extra='ignore'
    )

settings = Settings()