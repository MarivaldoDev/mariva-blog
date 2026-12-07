from decouple import config

from .base import *  # noqa: F403

DEBUG = config("DEBUG", cast=bool, default=False)
ALLOWED_HOSTS = config("ALLOWED_HOSTS", cast=list, default=[])
