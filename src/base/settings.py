from functools import lru_cache
from pathlib import Path
from urllib.parse import quote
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

  # Database
  DB_HOST           : str = '127.0.0.1'
  DB_PORT           : int = 5432
  DB_NAME           : str = 'cres'
  DB_USER           : str = 'postgres'
  DB_PASSWORD       : str = 'postgres'
  DB_ADMIN_USER     : str = 'postgres'
  DB_ADMIN_PASSWORD : str = 'postgres'
  DB_POOL_MIN_SIZE  : int = 1
  DB_POOL_MAX_SIZE  : int = 5

  def _build_db_url(self, dialect: str, user: str, password: str) -> str:
    user = quote(user, safe='')
    password = quote(password, safe='')
    database = quote(self.DB_NAME, safe='')
    return f'{dialect}://{user}:{password}@{self.DB_HOST}:{self.DB_PORT}/{database}'

  @property
  def DB_URL(self) -> str:
    return self._build_db_url('postgresql', self.DB_USER, self.DB_PASSWORD)  # Using regular user account

  @property
  def DB_ADMIN_MIGRATION_URL(self) -> str:
    return self._build_db_url('postgresql+psycopg', self.DB_ADMIN_USER, self.DB_ADMIN_PASSWORD)  # Using Admin account

  @property
  def DB_ADMIN_URL(self) -> str:
    return self._build_db_url('postgresql', self.DB_ADMIN_USER, self.DB_ADMIN_PASSWORD)  # Using Admin account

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



  @model_validator(mode = 'after')
  def _validate_database_pool(self):
    if self.DB_POOL_MIN_SIZE < 0:
      raise ValueError('DB_POOL_MIN_SIZE must be zero or greater')

    if self.DB_POOL_MAX_SIZE < 1:
      raise ValueError('DB_POOL_MAX_SIZE must be at least 1')

    if self.DB_POOL_MIN_SIZE > self.DB_POOL_MAX_SIZE:
      raise ValueError('DB_POOL_MIN_SIZE must not exceed DB_POOL_MAX_SIZE')

    return self



@lru_cache(maxsize = 1)
def get_settings() -> Settings:
  return Settings()
