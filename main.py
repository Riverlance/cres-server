import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.base.logging import get_logger
from src.base.settings import get_settings
from src.script.ensure_database import ensure_database
from src.script.initialize_database import initialize_database



# Caching for faster access (even if not used in this file)
_settings = get_settings()
_log      = get_logger()



_log.info(_settings.APP_NAME + ' - ' + _settings.APP_NAME_FULL)
_log.debug('Version: ' + _settings.SERVER_VERSION)



@asynccontextmanager
async def lifespan(app: FastAPI):
  await asyncio.to_thread(ensure_database)
  await asyncio.to_thread(initialize_database)
  yield



app = FastAPI(
  title    = _settings.APP_NAME_FULL,
  version  = _settings.SERVER_VERSION,
  lifespan = lifespan,
)
