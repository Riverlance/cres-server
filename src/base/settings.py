from functools import lru_cache
from pathlib import Path
from pydantic import model_validator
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

  # Paths required by logging
  PATH_ROOT : str | None = None
  PATH_SRC  : str | None = None
  PATH_LOG  : str | None = None

  # Logging
  LOG_ROOT_TERMINAL         : bool = True
  LOG_ROOT_INCLUDE_EXTERNAL : bool = False
  LOG_FILEHANDLER           : bool = True
  LOG_DATESUBFOLDERS        : bool = True
  LOG_FILEMAXBYTES          : int = 1_073_741_824



  @model_validator(mode = 'after')
  def _prepare_paths(self):
    self.PATH_ROOT = self.PATH_ROOT or str(Path(__file__).resolve().parents[2])
    self.PATH_SRC  = self.PATH_SRC or str(Path(self.PATH_ROOT) / 'src')
    self.PATH_LOG  = self.PATH_LOG or str(Path(self.PATH_ROOT) / 'log')
    return self



@lru_cache(maxsize = 1)
def get_settings() -> Settings:
  return Settings()
