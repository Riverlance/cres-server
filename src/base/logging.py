import datetime
import logging
import logging.handlers
import os
import rich.logging

from src.base.settings import get_settings



# Exports
__all__ = [ 'get_logger' ]



_settings = get_settings()

_HANDLER_RAG_FILE   = 'rag_file_handler'
_HANDLER_DEBUG_FILE = 'debug_file_handler'
_HANDLER_QUERY_FILE = 'query_file_handler'
_HANDLER_TERMINAL   = 'rag_terminal_handler'
_MANAGED_HANDLERS   = {
  _HANDLER_RAG_FILE,
  _HANDLER_DEBUG_FILE,
  _HANDLER_QUERY_FILE,
  _HANDLER_TERMINAL,
}



def _ensure_dir(path: str):
  if dir := os.path.dirname(path):
    os.makedirs(dir, exist_ok = True)

def _append_log_extension(path: str) -> str:
  return path if path.endswith('.log') else f"{path}.log"



def _get_base_log_path() -> str:
  if _settings.LOG_DATESUBFOLDERS:
    today = datetime.datetime.now()
    return os.path.join(
      _settings.PATH_LOG,
      f'{today.year:04d}',
      f'{today.month:02d}',
      f'{today.day:02d}',
    )

  return _settings.PATH_LOG



class _ProjectPathFilter(logging.Filter):
  def __init__(self, source_root: str, include_external: bool):
    super().__init__()
    self.source_root      = self._normalize(source_root)
    self.include_external = include_external

  @staticmethod
  def _normalize(path: str) -> str:
    return os.path.realpath(os.path.abspath(path)).replace('\\', '/').rstrip('/').lower()

  @staticmethod
  def _is_within(path: str, root: str) -> bool:
    return path == root or path.startswith(f"{root}/")

  @staticmethod
  def _extract_wsl_linux_path(path: str) -> str | None:
    marker = '/home/'
    idx = path.find(marker)
    if idx < 0:
      return None
    return path[idx:].rstrip('/').lower()

  @staticmethod
  def _is_external_library_path(path: str) -> bool:
    markers = (
      '/site-packages/',
      '/dist-packages/',
      '/.venv/',
      '/venv/',
    )
    return any(marker in path for marker in markers)

  def filter(self, record: logging.LogRecord) -> bool:
    if self.include_external:
      return True

    path = getattr(record, 'pathname', '')
    if not path:
      return False

    current_path = self._normalize(path)
    if self._is_external_library_path(current_path):
      return False

    if self._is_within(current_path, self.source_root):
      return True

    # If running from Windows + WSL path prefixes, also compare by Linux-like suffix
    current_wsl_path = self._extract_wsl_linux_path(current_path)
    if current_wsl_path and self._is_within(current_wsl_path, self.source_root):
      return True

    return False



class _QueryOnlyFilter(logging.Filter):
  def filter(self, record: logging.LogRecord) -> bool:
    return bool(getattr(record, 'is_query', False))



class UnifiedLogger:
  def __init__(self, logger: logging.Logger):
    self._logger = logger

  def __getattr__(self, attr):
    return getattr(self._logger, attr)

  def _query_log(self, level: int, msg, *args, **kwargs):
    extra = kwargs.pop('extra', {}) or {}
    if not isinstance(extra, dict):
      extra = dict(extra)
    extra['is_query'] = True
    kwargs['extra']   = extra
    stacklevel = kwargs.get('stacklevel', 1)
    kwargs['stacklevel'] = stacklevel + 2 if isinstance(stacklevel, int) else 3
    self._logger.log(level, msg, *args, **kwargs)

  def query_debug(self, msg, *args, **kwargs):
    self._query_log(logging.DEBUG, msg, *args, **kwargs)

  def query_info(self, msg, *args, **kwargs):
    self._query_log(logging.INFO, msg, *args, **kwargs)

  def query_warning(self, msg, *args, **kwargs):
    self._query_log(logging.WARNING, msg, *args, **kwargs)

  def query_error(self, msg, *args, **kwargs):
    self._query_log(logging.ERROR, msg, *args, **kwargs)

  def query_critical(self, msg, *args, **kwargs):
    self._query_log(logging.CRITICAL, msg, *args, **kwargs)

  def query_exception(self, msg, *args, **kwargs):
    kwargs.setdefault('exc_info', True)
    self._query_log(logging.ERROR, msg, *args, **kwargs)



def _drop_managed_handlers(logger: logging.Logger):
  for handler in list(logger.handlers):
    if handler.get_name() in _MANAGED_HANDLERS:
      logger.removeHandler(handler)
      handler.close()



def _new_file_handler(path: str, name: str, filters: list[logging.Filter] | None = None) -> logging.Handler:
  path = _append_log_extension(path)
  _ensure_dir(path)

  file_handler = logging.handlers.RotatingFileHandler(
    path,
    maxBytes = _settings.LOG_FILEMAXBYTES,
    encoding = 'utf-8',
    mode     = 'a',
  )

  file_handler.set_name(name)
  file_handler.setFormatter(
    logging.Formatter(
      "%(asctime)s [%(levelname)s] %(filename)s:%(lineno)d - %(message)s",
      datefmt = "%Y-%m-%d %H:%M:%S",
    )
  )

  for _filter in filters or []:
    file_handler.addFilter(_filter)

  return file_handler



def _new_terminal_handler(name: str, filters: list[logging.Filter] | None = None) -> logging.Handler:
  terminal_handler = rich.logging.RichHandler(show_time = False, markup = True)
  terminal_handler.set_name(name)

  for _filter in filters or []:
    terminal_handler.addFilter(_filter)

  return terminal_handler



def _configure_root_logger():
  logger = logging.getLogger()
  logger.setLevel(logging.DEBUG)
  logger.propagate = False
  _drop_managed_handlers(logger)

  base_log_path = _get_base_log_path()
  filter_project = _ProjectPathFilter(
    source_root      = _settings.PATH_SRC or _settings.PATH_ROOT,
    include_external = _settings.LOG_ROOT_INCLUDE_EXTERNAL,
  )

  if _settings.LOG_FILEHANDLER:
    logger.addHandler(
      _new_file_handler(
        path    = os.path.join(base_log_path, _settings.APP_NAME),
        name    = _HANDLER_RAG_FILE,
        filters = [ filter_project ],
      )
    )

    logger.addHandler(
      _new_file_handler(
        path = os.path.join(base_log_path, 'debug'),
        name = _HANDLER_DEBUG_FILE,
      )
    )

    logger.addHandler(
      _new_file_handler(
        path    = os.path.join(base_log_path, 'query'),
        name    = _HANDLER_QUERY_FILE,
        filters = [ _QueryOnlyFilter() ],
      )
    )

  if _settings.LOG_ROOT_TERMINAL:
    logger.addHandler(
      _new_terminal_handler(
        name    = _HANDLER_TERMINAL,
        filters = [ filter_project ],
      )
    )



def get_logger() -> UnifiedLogger:
  '''
  Get the unified singleton logger instance.

  Returns:
    logger (UnifiedLogger): Logger instance with standard methods and query_* helpers.
  '''

  if not hasattr(get_logger, 'logger'):
    _configure_root_logger()
    get_logger.logger = UnifiedLogger(logging.getLogger())

  return get_logger.logger



# Init logger once on import
get_logger()
