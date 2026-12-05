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
  APP_NAME             : str = 'CRES'
  APP_NAME_FULL        : str = 'Catálogo de Recursos Educacionais sobre Sustentabilidade'
  SERVER_VERSION       : str = '0.0.1'
  TIME_ZONE            : str = 'America/Sao_Paulo'
  BACKEND_CORS_ORIGINS : str = 'http://localhost:3000'

  # HTTP
  HTTP_TIMEOUT_SECONDS     : int = 60
  HTTP_RETRY_ATTEMPTS      : int = 3
  HTTP_RETRY_DELAY_SECONDS : float = .5



@lru_cache(maxsize = 1)
def get_settings() -> Settings:
  return Settings()
