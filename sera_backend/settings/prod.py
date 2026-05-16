from .base import *
import dj_database_url

DEBUG = False
ALLOWED_HOSTS = config('ALLOWED_HOSTS', cast=Csv())

# PostgreSQL - production only
DATABASES = {
    'default': dj_database_url.config(
        default=config('DATABASE_URL')
    )
}

