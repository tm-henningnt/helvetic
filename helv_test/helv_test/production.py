import os
import re
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from .settings import *

DEBUG = False
UI_HOST = os.environ.get('HELVETIC_UI_HOST', '').lower()
if not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)*', UI_HOST) or UI_HOST in ARIA_HOSTS:
    raise ImproperlyConfigured('Set HELVETIC_UI_HOST to the browser hostname.')
ALLOWED_HOSTS = [UI_HOST, *ARIA_HOSTS]

DATA_DIR = Path(os.environ.get('HELVETIC_DATA_DIR', '/data'))
SECRET_KEY = (DATA_DIR / 'secret.key').read_text(encoding='ascii').strip()
if len(SECRET_KEY) < 50:
    raise ImproperlyConfigured('The persistent secret key is missing or too short.')
DATABASES = {'default': {**DATABASES['default'], 'NAME': DATA_DIR / 'db.sqlite3'}}

MIDDLEWARE = (
    'helv_test.production_middleware.AriaHostMiddleware',
    MIDDLEWARE[0],
    'whitenoise.middleware.WhiteNoiseMiddleware',
    *MIDDLEWARE[1:],
)
WHITENOISE_MIMETYPES = {'.webmanifest': 'application/manifest+json'}

# The backend is published on host loopback. The HTTPS proxy must overwrite this header.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True
SECURE_REDIRECT_EXEMPT = [r'^scale/(?:register|upload|validate)$']
SECURE_HSTS_SECONDS = 3600
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': f'django.contrib.auth.password_validation.{name}'}
    for name in (
        'UserAttributeSimilarityValidator', 'MinimumLengthValidator',
        'CommonPasswordValidator', 'NumericPasswordValidator',
    )
]
