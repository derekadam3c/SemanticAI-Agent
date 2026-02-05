from pydantic import BaseSettings


class Settings(BaseSettings):
    fabric_workspace_id: str = ""
    environment: str = "dev"

    class Config:
        env_file = ".env"


settings = Settings()
