from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    navidrome_server_url: str
    navidrome_user: str
    navidrome_password: str

    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_db_host: str
    postgres_db_port: int
