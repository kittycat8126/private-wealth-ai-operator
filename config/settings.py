"""Settings. Reads the .env file at the repo root with a tiny loader (no extra dependency).

DB_MODE=owner -> connect as the schema owner (migrations only; RLS does NOT bind a superuser owner).
DB_MODE=app   -> connect as the non-owner application role (default; row-level security applies).
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env(path):
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env(BASE_DIR / ".env")

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]  # no default on purpose: fail loudly if missing
DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "apps.tenancy",
    "apps.audit",
    "apps.documents",
    "apps.extraction",
    "apps.web",
]
# Django admin is deliberately not installed (ADR-010: framework admin disabled).

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.web.middleware.RequestContextMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    }
]

DB_MODE = os.environ.get("DB_MODE", "app")
if DB_MODE not in ("owner", "app"):
    raise RuntimeError("DB_MODE must be 'owner' or 'app'")
DB_APP_USER = os.environ.get("DB_APP_USER", "wealthops_app")
_user, _pw = (
    (os.environ["DB_OWNER_USER"], os.environ["DB_OWNER_PASSWORD"])
    if DB_MODE == "owner"
    else (DB_APP_USER, os.environ["DB_APP_PASSWORD"])
)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME", "wealthops"),
        "USER": _user,
        "PASSWORD": _pw,
        "HOST": os.environ.get("DB_HOST", "127.0.0.1"),
        "PORT": os.environ.get("DB_PORT", "5433"),
        # Every request is one transaction: the per-request tenant setting is transaction-local
        # (SET LOCAL semantics) and the audit row commits or rolls back with the action.
        "ATOMIC_REQUESTS": True,
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ponytail: Django's default User model (M1 simplification, D-018 needs one identity per person).
# Revisit before MFA/passkeys (ADR-005): a custom user model is painful to introduce later.
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/login/"

LANGUAGE_CODE = "en-in"
TIME_ZONE = "Asia/Kolkata"
USE_TZ = True
STATIC_URL = "static/"

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 8 * 3600
SECURE_CONTENT_TYPE_NOSNIFF = True

# --- Documents (A08 placeholders; calibrate before any pilot) ---
DOCUMENT_STORE = Path(os.environ.get("DOCUMENT_STORE", "./data/documents"))
if not DOCUMENT_STORE.is_absolute():
    DOCUMENT_STORE = BASE_DIR / DOCUMENT_STORE
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
MAX_PDF_PAGES = 50
TEXT_WORKER_TIMEOUT_SECONDS = 30
TEXT_WORKER_MEMORY_BYTES = 512 * 1024 * 1024
# Keep Django's own request-size guard below the file limit for non-file fields.
DATA_UPLOAD_MAX_MEMORY_SIZE = 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 2 * 1024 * 1024

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"wealthops": {"handlers": ["console"], "level": "INFO"}},
}

# --- LLM provider (D-024). "fake" is the default; the key is read from the environment only, never stored. ---
EXTRACTION_PROVIDER = os.environ.get("EXTRACTION_PROVIDER", "fake")
if EXTRACTION_PROVIDER not in ("fake", "anthropic"):
    raise RuntimeError("EXTRACTION_PROVIDER must be 'fake' or 'anthropic'")
LLM_MAX_CALLS_PER_DAY = int(os.environ.get("LLM_MAX_CALLS_PER_DAY", "50"))
CONSENT_REGISTER = BASE_DIR / "data" / "consent_register.txt"

# --- Production profile (F6). Off for local development; set DJANGO_PRODUCTION=1 on a hosted deployment. ---
if os.environ.get("DJANGO_PRODUCTION", "0") == "1":
    DEBUG = False  # ignores DJANGO_DEBUG on purpose
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = False
    # ponytail: set SECURE_PROXY_SSL_HEADER only when behind a proxy that strips the header from clients.
    ALLOWED_HOSTS = [h for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",") if h.strip()]
    if not ALLOWED_HOSTS or {"localhost", "127.0.0.1", "*"} & set(ALLOWED_HOSTS):
        raise RuntimeError("DJANGO_ALLOWED_HOSTS must list the real host names (no localhost or *) in production")
    CSRF_TRUSTED_ORIGINS = [o for o in os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()]
