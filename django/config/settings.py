"""
受注管理システム サンプルの Django 設定。

https://docs.djangoproject.com/en/6.1/ref/settings/
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# サンプル用の値。本番では環境変数などから渡すこと
SECRET_KEY = 'django-insecure-1hou&%=uo(xc*@bd=^*l6s=pyk5ldn4mhs0u_cftg(@ck#q=l3'

DEBUG = True

ALLOWED_HOSTS = []

# ログイン認証や管理サイトは使わないため、必要なアプリだけを有効にしている
INSTALLED_APPS = [
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'sales',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

# URL は /Customers のように末尾スラッシュなしで定義している
APPEND_SLASH = False

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# PostgreSQL（db/setup.ps1 で作成するデータベースとユーザー）
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'order_management'),
        'USER': os.environ.get('DB_USER', 'orderapp'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'orderapp'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# 登録・更新後のメッセージは Cookie で次の画面へ渡す（セッション用テーブルが不要）
MESSAGE_STORAGE = 'django.contrib.messages.storage.cookie.CookieStorage'

LANGUAGE_CODE = 'ja'

TIME_ZONE = 'Asia/Tokyo'

USE_I18N = True

USE_TZ = True

STATIC_URL = 'static/'

STATICFILES_DIRS = [BASE_DIR / 'static']
