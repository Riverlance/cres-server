import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from psycopg_pool import AsyncConnectionPool

from src.base.logging import get_logger
from src.base.settings import get_settings
from src.script.ensure_database import ensure_database
from src.script.initialize_database import initialize_database
from src.system.api._router import api_router



# Caching for faster access (even if not used in this file)
_settings = get_settings()
_log      = get_logger()



_log.info(_settings.APP_NAME + ' - ' + _settings.APP_NAME_FULL)
_log.debug('Version: ' + _settings.SERVER_VERSION)



def _resolve_cors_origins(raw_origins: str) -> list[str]:
  origins = [ origin.strip().rstrip('/') for origin in raw_origins.split(',') if origin.strip() ]
  return origins or [ 'http://localhost:3000' ]



@asynccontextmanager
async def lifespan(app: FastAPI):
  await asyncio.to_thread(ensure_database)
  await asyncio.to_thread(initialize_database)

  pool = AsyncConnectionPool(
    conninfo = _settings.DB_URL,
    min_size = _settings.DB_POOL_MIN_SIZE,
    max_size = _settings.DB_POOL_MAX_SIZE,
    open     = False,
  )

  try:
    await pool.open(wait = True)

    async with pool.connection() as connection:
      result = await connection.execute('SELECT 1')
      await result.fetchone()

    app.state.db_pool = pool
    _log.info('Database connection pool opened and checked.')
    yield
  finally:
    await pool.close()
    _log.info('Database connection pool closed.')



app = FastAPI(
  title    = _settings.APP_NAME_FULL,
  version  = _settings.SERVER_VERSION,
  lifespan = lifespan,
)

app.add_middleware(
  CORSMiddleware,
  allow_origins     = _resolve_cors_origins(_settings.BACKEND_CORS_ORIGINS),
  allow_credentials = False,
  allow_methods     = [ 'GET' ],
  allow_headers     = [ 'Accept', 'Content-Type' ],
)

app.include_router(api_router)
