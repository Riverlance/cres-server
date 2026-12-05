from src.base.settings import get_settings



# Load settings, caching for faster access (even if not used in this file)
_settings = get_settings()



print(_settings.APP_NAME)
