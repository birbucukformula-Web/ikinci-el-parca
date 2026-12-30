from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.getenv("DEBUG", "1") == "1"
SECRET_KEY = "local-preview-only"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
INSTALLED_APPS = [
    "django.contrib." + app for app in
    ("admin", "auth", "contenttypes", "sessions", "messages", "staticfiles", "humanize", "sitemaps")
] + ["allauth", "allauth.account", "hesaplar", "ilanlar", "forum", "moderasyon", "kayitlar"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "kayitlar.middleware.ClientAddress",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"], "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
        "config.public.site",
    ]},
}]
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql", "NAME": os.environ["PGDATABASE"]
} if os.getenv("PGDATABASE") else {
    "ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"
}}
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation." + name}
    for name in ("UserAttributeSimilarityValidator", "MinimumLengthValidator",
                 "CommonPasswordValidator", "NumericPasswordValidator")
]
AUTHENTICATION_BACKENDS = ["django.contrib.auth.backends.ModelBackend",
                            "allauth.account.auth_backends.AuthenticationBackend"]
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*"]
ACCOUNT_FORMS = {"signup": "hesaplar.forms.Kayit"}
# Local SQLite only. The marker is ignored by Git and never marks addresses verified.
_local_test = BASE_DIR / ".env.local-test"
LOCAL_TEST_LOGIN = (
    DEBUG
    and DATABASES["default"]["ENGINE"] == "django.db.backends.sqlite3"
    and _local_test.is_file()
    and _local_test.read_text(encoding="utf-8-sig").strip() == "skip-email-verification"
)
ACCOUNT_EMAIL_VERIFICATION = "none" if LOCAL_TEST_LOGIN else "mandatory"
LOGIN_URL = "account_login"
LOGIN_REDIRECT_URL = "/"
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = "Formuladan <info@example.invalid>"
ACCOUNT_EMAIL_SUBJECT_PREFIX = "[Formuladan] "
ACCOUNT_EMAIL_CONFIRMATION_EXPIRE_DAYS = 2
ACCOUNT_SIGNUP_FORM_HONEYPOT_FIELD = "website_url"
ACCOUNT_RATE_LIMITS = {
    "login": "20/m/ip", "login_failed": "5/5m/key,20/5m/ip",
    "signup": "10/h/ip", "reset_password": "5/h/ip,3/h/key",
    "confirm_email": "3/10m/key",
}
SITE_OPERATOR = "Formuladan proje ekibi (taslak)"
CONTACT_EMAIL = ""
POLICY_VERSION = "taslak-1"
TRUST_NGINX = False
LANGUAGE_CODE = "tr"
TIME_ZONE = "Europe/Istanbul"
USE_TZ = True
USE_THOUSAND_SEPARATOR = True
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

if not DEBUG:
    from .production import *
