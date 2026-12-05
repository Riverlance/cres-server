from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict



# Exports
__all__ = [ 'get_settings' ]



class Settings(BaseSettings):
  model_config = SettingsConfigDict(
    env_file          = '.env',
    env_file_encoding = 'utf-8',
    extra             = 'ignore',  # Ignore unknown variables
  )

  # Application
  APP_NAME : str = 'CRES'



@lru_cache(maxsize = 1)
def get_settings() -> Settings:
  return Settings()
