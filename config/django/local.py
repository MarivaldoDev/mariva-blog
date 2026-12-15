from decouple import config

from config.logging import LOGGING  # noqa: F401

from .base import *  # noqa: F403

DEBUG = config("DEBUG", cast=bool, default=True)

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

INSTALLED_APPS += [  # noqa: F405
    "debug_toolbar",
]

MIDDLEWARE += [  # noqa: F405
    "debug_toolbar.middleware.DebugToolbarMiddleware",
]

# Email
# https://docs.djangoproject.com/en/6.1/topics/email/#topic-email-configuration

MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}

INTERNAL_IPS = ["127.0.0.1"]
