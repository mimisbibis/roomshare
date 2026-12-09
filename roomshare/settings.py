"""
Настройки проекта «Соседи».

Одни и те же настройки работают и у вас на компьютере, и на хостинге.
Всё, что должно отличаться (секретный ключ, режим отладки, адрес сайта),
берётся из «переменных окружения». На хостинге их задают в WSGI-файле (см. DEPLOY.md).
"""

import os
from pathlib import Path

# Папка проекта (там, где лежит manage.py)
BASE_DIR = Path(__file__).resolve().parent.parent


# ===== Настройки, которые отличаются на компьютере и на хостинге =====

# Секретный ключ. На хостинге ОБЯЗАТЕЛЬНО задайте свой (см. DEPLOY.md)!
SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'django-insecure-yh_&bio$!8q1dk_&o11hschpmd%eu1^o)6vrowbiaevz&z6yw+',
)

# Режим отладки: на компьютере включён, на хостинге должен быть выключен
DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'

# Адреса, по которым разрешено открывать сайт (через запятую)
ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')


# ===== Приложения =====

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core',  # наше приложение
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'roomshare.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'roomshare.wsgi.application'


# ===== База данных (SQLite — один файл db.sqlite3) =====

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# ===== Проверка паролей при регистрации =====

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ===== Язык и время =====

LANGUAGE_CODE = 'ru'  # русский язык для админки и сообщений об ошибках
TIME_ZONE = 'Asia/Yekaterinburg'
USE_I18N = True
USE_TZ = True


# ===== Статические файлы (CSS) =====

STATIC_URL = 'static/'
# Сюда команда `collectstatic` собирает все CSS-файлы для хостинга
STATIC_ROOT = BASE_DIR / 'staticfiles'


DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Куда перенаправлять пользователя
LOGIN_URL = 'login'            # если он не вошёл, а страница требует входа
LOGIN_REDIRECT_URL = 'search'  # после входа
LOGOUT_REDIRECT_URL = 'home'   # после выхода
