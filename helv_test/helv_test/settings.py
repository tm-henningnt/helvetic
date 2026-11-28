import os
from secrets import token_urlsafe
from django.conf.global_settings import PASSWORD_HASHERS as DEFAULT_PASSWORD_HASHERS

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

SECRET_KEY = os.environ.get('HELVETIC_SECRET_KEY') or token_urlsafe(48)

DEBUG = os.environ.get('HELVETIC_DEBUG') == '1'

ARIA_HOSTS = ('aria.fitbit.com', 'www.fitbit.com')
ALLOWED_HOSTS = ['localhost', '127.0.0.1', '[::1]', *ARIA_HOSTS]

INSTALLED_APPS = (
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.humanize',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'helvetic',
)

MIDDLEWARE = (
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
)

ROOT_URLCONF = 'helv_test.urls'

WSGI_APPLICATION = 'helv_test.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
        'OPTIONS': {'transaction_mode': 'IMMEDIATE'},
    }
}

LANGUAGE_CODE = 'en-us'

# Times in the web UI use this zone. Set it to the household's IANA zone.
TIME_ZONE = os.environ.get('HELVETIC_TIME_ZONE', 'UTC')

USE_I18N = True

USE_TZ = True

DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'

# Django upgrades existing MD5 hashes after a successful login.
PASSWORD_HASHERS = [*DEFAULT_PASSWORD_HASHERS, 'django.contrib.auth.hashers.MD5PasswordHasher']
LOGIN_REDIRECT_URL = 'index'
LOGOUT_REDIRECT_URL = 'login'

STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]
