from src.base.logging import get_logger
from src.base.settings import get_settings



# Caching for faster access (even if not used in this file)
_settings = get_settings()
_log      = get_logger()



_log.info(_settings.APP_NAME + ' - ' + _settings.APP_NAME_FULL)
_log.debug('Version: ' + _settings.SERVER_VERSION)
