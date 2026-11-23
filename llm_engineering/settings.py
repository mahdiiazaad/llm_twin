from pydantic_settings import BaseSettings, SettingsConfigDict


# this class represent application settings
class Settings(BaseSettings):
  model_config = SettingsConfigDict(
    env_file=".env",
    env_file_encoding="utf-8"
  )

  DATABASE_HOST:str
  DATABASE_NAME:str = "twin"


settings = Settings()
