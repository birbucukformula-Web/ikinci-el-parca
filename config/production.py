"""Canlı ortam. Yerel varsayılanlara sessizce dönme."""
import os
import re
from django.core.exceptions import ImproperlyConfigured
from django.core.validators import validate_email


def required(key):
    value = os.environ.get(key)
    if not value or not value.strip():
        raise ImproperlyConfigured(f"{key} tanımlanmalı.")
    return value


SECRET_KEY = required("SECRET_KEY")
if len(SECRET_KEY) < 50 or len(set(SECRET_KEY)) < 5 or SECRET_KEY.startswith("django-insecure-"):
    raise ImproperlyConfigured("Güçlü, benzersiz bir SECRET_KEY oluşturun.")
DOMAIN = required("DOMAIN").lower()
if not re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", DOMAIN):
    raise ImproperlyConfigured("DOMAIN yalnızca alan adını içermeli.")
ALLOWED_HOSTS = [DOMAIN]
CSRF_TRUSTED_ORIGINS = [f"https://{DOMAIN}"]
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 3600
SECURE_REFERRER_POLICY = "same-origin"
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
TRUST_NGINX = os.environ.get("TRUST_NGINX") == "1"
if TRUST_NGINX:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
ACCOUNT_DEFAULT_HTTP_PROTOCOL = "https"
DATABASES = {"default": {
    "ENGINE":"django.db.backends.postgresql", "NAME":required("PGDATABASE"),
    "USER":required("PGUSER"), "HOST":required("PGHOST"),
    "PORT":os.environ.get("PGPORT","5432"), "CONN_MAX_AGE":60, "CONN_HEALTH_CHECKS":True,
}}
CACHES = {"default": {"BACKEND":"django.core.cache.backends.db.DatabaseCache",
                      "LOCATION":"formuladan_cache","OPTIONS":{"MAX_ENTRIES":20000}}}
SITE_OPERATOR = required("SITE_OPERATOR")
POLICY_VERSION = required("POLICY_VERSION")
POLICY_DIR = required("POLICY_DIR")
CONTACT_EMAIL = required("CONTACT_EMAIL")
validate_email(CONTACT_EMAIL)
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = required("SMTP_HOST")
EMAIL_HOST_USER = required("SMTP_USER")
EMAIL_HOST_PASSWORD = required("SMTP_PASSWORD")
SMTP_SECURITY = required("SMTP_SECURITY").lower()
if SMTP_SECURITY not in {"starttls","ssl"}:
    raise ImproperlyConfigured("SMTP_SECURITY starttls veya ssl olmalı.")
EMAIL_USE_TLS = SMTP_SECURITY == "starttls"
EMAIL_USE_SSL = SMTP_SECURITY == "ssl"
EMAIL_PORT = int(os.getenv("SMTP_PORT","587" if EMAIL_USE_TLS else "465"))
EMAIL_TIMEOUT = 12
SENDER = os.getenv("SMTP_FROM", CONTACT_EMAIL)
validate_email(SENDER)
DEFAULT_FROM_EMAIL = f"Formuladan <{SENDER}>"
SERVER_EMAIL = SENDER
FILE_UPLOAD_PERMISSIONS = 0o644
