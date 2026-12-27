import os
from pathlib import Path
import dj_database_url
from dotenv import load_dotenv

BASE_DIR=Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR/'.env')
DEBUG=os.getenv('DEBUG','False').lower() in {'1','true','yes'}
SECRET_KEY=os.getenv('SECRET_KEY','')
if not DEBUG and (not SECRET_KEY or SECRET_KEY=='change-me-in-production'): raise RuntimeError('SECRET_KEY must be set when DEBUG=False.')
SECRET_KEY=SECRET_KEY or 'local-development-only-change-me'
ALLOWED_HOSTS=[x.strip() for x in os.getenv('ALLOWED_HOSTS','127.0.0.1,localhost').split(',') if x.strip()]
CSRF_TRUSTED_ORIGINS=[x.strip() for x in os.getenv('CSRF_TRUSTED_ORIGINS','').split(',') if x.strip()]
# Vercel provides the active deployment hostname at runtime. Include it automatically
# so preview URLs work without weakening the host check with ALLOWED_HOSTS='*'.
for vercel_name in ('VERCEL_URL','VERCEL_PROJECT_PRODUCTION_URL'):
    vercel_host=os.getenv(vercel_name,'').strip().removeprefix('https://').removeprefix('http://').rstrip('/')
    if vercel_host:
        if vercel_host not in ALLOWED_HOSTS: ALLOWED_HOSTS.append(vercel_host)
        vercel_origin='https://'+vercel_host
        if vercel_origin not in CSRF_TRUSTED_ORIGINS: CSRF_TRUSTED_ORIGINS.append(vercel_origin)
INSTALLED_APPS=['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','store']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='config.urls'; WSGI_APPLICATION='config.wsgi.application'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages','store.context_processors.store_context']}}]
DATABASE_URL=os.getenv('DATABASE_URL','').strip()
if not DATABASE_URL:
    if not DEBUG: raise RuntimeError('DATABASE_URL must be set in production; SQLite fallback is disabled.')
    DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3'}}
else: DATABASES={'default':dj_database_url.parse(DATABASE_URL,conn_max_age=600,ssl_require=True)}
AUTH_PASSWORD_VALIDATORS=[] if DEBUG else [{'NAME':'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},{'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator'},{'NAME':'django.contrib.auth.password_validation.CommonPasswordValidator'}]
LANGUAGE_CODE='ar-iq'; TIME_ZONE='Asia/Baghdad'; USE_I18N=True; USE_TZ=True
STATIC_URL='static/'; STATICFILES_DIRS=[BASE_DIR/'static']; STATIC_ROOT=BASE_DIR/'staticfiles'; MEDIA_URL='media/'; MEDIA_ROOT=BASE_DIR/'media'; DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
LOGIN_URL='login'; LOGIN_REDIRECT_URL='account'; LOGOUT_REDIRECT_URL='home'
SECURE_CONTENT_TYPE_NOSNIFF=True; X_FRAME_OPTIONS='DENY'; SECURE_REFERRER_POLICY='same-origin'; SESSION_COOKIE_HTTPONLY=True; SESSION_COOKIE_SAMESITE='Lax'; CSRF_COOKIE_SAMESITE='Lax'; CSRF_COOKIE_SECURE=not DEBUG; SESSION_COOKIE_SECURE=not DEBUG
SECURE_SSL_REDIRECT=os.getenv('SECURE_SSL_REDIRECT',str(not DEBUG)).lower() in {'1','true','yes'}; SECURE_HSTS_SECONDS=int(os.getenv('SECURE_HSTS_SECONDS','31536000' if not DEBUG else '0')); SECURE_HSTS_INCLUDE_SUBDOMAINS=not DEBUG; SECURE_HSTS_PRELOAD=not DEBUG; SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')
