import os

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

current_directory = os.path.dirname(os.path.abspath(__file__))
env_file_path = os.path.join(current_directory, "..", ".env")

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=env_file_path)

    db_host: str
    db_port: int
    db_user: str
    db_pass: SecretStr
    db_name: str


    api_key: str
    database_ssl_verify: bool

    db_echo: bool = False

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.db_user}:{self.db_pass.get_secret_value()}@{self.db_host}:{self.db_port}/{self.db_name}"
    
settings = Settings()