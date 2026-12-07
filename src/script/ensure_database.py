from psycopg import connect, errors, sql

from src.base.settings import get_settings



def ensure_database() -> None:
  settings = get_settings()

  if not settings.DB_NAME:
    raise ValueError('DB_NAME must not be empty')

  maintenance_settings = settings.model_copy(update = { 'DB_NAME': 'postgres' })

  with connect(maintenance_settings.DB_ADMIN_URL, autocommit = True) as connection:
    exists = connection.execute(
      'SELECT 1 FROM pg_database WHERE datname = %s',
      ( settings.DB_NAME, ),
    ).fetchone()

    if exists:
      print(f"Database '{settings.DB_NAME}' already exists; no changes made.")
      return

    try:
      connection.execute(
        sql.SQL('CREATE DATABASE {}').format(sql.Identifier(settings.DB_NAME))
      )
    except errors.DuplicateDatabase:
      print(f"Database '{settings.DB_NAME}' already exists; no changes made.")
      return

  print(f"Database '{settings.DB_NAME}' created.")



if __name__ == '__main__':
  ensure_database()
