from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from psycopg import connect

from src.base.logging import get_logger
from src.base.settings import get_settings



_MIGRATION_LOCK_ID = 0x435245534D494752  # 'CRESMIGR'
_log = get_logger()



def _get_alembic_config() -> Config:
  project_root = Path(__file__).resolve().parents[2]
  return Config(str(project_root / 'alembic.ini'))



def apply_migrations() -> None:
  config = _get_alembic_config()
  revisions = ScriptDirectory.from_config(config).get_heads()
  settings = get_settings()

  with connect(settings.DB_ADMIN_URL, autocommit = True) as lock_connection:
    if not revisions:
      _log.info('No Alembic revisions found; database migrations skipped.')
      return

    lock_connection.execute('SELECT pg_advisory_lock(%s)', (_MIGRATION_LOCK_ID,))

    try:
      command.upgrade(config, 'head')
    finally:
      lock_connection.execute('SELECT pg_advisory_unlock(%s)', (_MIGRATION_LOCK_ID,))

  _log.info('Database migrations are up to date.')



def initialize_database() -> None:
  apply_migrations()



if __name__ == '__main__':
  initialize_database()
