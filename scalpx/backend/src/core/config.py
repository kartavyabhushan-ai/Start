from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "postgresql://scalpx:scalpx_password@db/scalpx_db"
    redis_url: str = "redis://redis:6379/0"
    upstox_api_key: str = ""
    upstox_api_secret: str = ""
    upstox_redirect_uri: str = "http://localhost:3000/auth/callback"
    secret_key: str = "secret"
    universe_mode: str = "DYNAMIC_TOP100"

    class Config:
        env_file = ".env"

settings = Settings()
