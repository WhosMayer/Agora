import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"
ENV_EXAMPLE = BASE_DIR / ".env.example"


def cargar_env(ruta):
    """Lee las líneas CLAVE=valor del archivo .env sin reemplazar variables ya definidas."""
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#") and "=" in linea:
            clave, valor = linea.split("=", 1)
            valor = valor.strip().strip('"').strip("'")
            if valor:
                os.environ.setdefault(clave.strip(), valor)


# Los datos sensibles viven en .env, que no se sube a git. La primera vez se crea a partir de .env.example.
if not ENV_FILE.exists() and ENV_EXAMPLE.exists():
    ENV_FILE.write_text(ENV_EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
if ENV_FILE.exists():
    cargar_env(ENV_FILE)

SECRET_KEY = os.environ.get("AGORA_SECRET_KEY", "")
if not SECRET_KEY:
    from django.core.management.utils import get_random_secret_key

    SECRET_KEY = get_random_secret_key()
    os.environ["AGORA_SECRET_KEY"] = SECRET_KEY
    # Se guarda en .env para que las sesiones sigan siendo válidas al reiniciar el servidor.
    texto = ENV_FILE.read_text(encoding="utf-8") if ENV_FILE.exists() else ""
    if "AGORA_SECRET_KEY=" in texto:
        texto = texto.replace("AGORA_SECRET_KEY=", f"AGORA_SECRET_KEY={SECRET_KEY}", 1)
    else:
        texto += f"\nAGORA_SECRET_KEY={SECRET_KEY}\n"
    ENV_FILE.write_text(texto, encoding="utf-8")
DEBUG = os.environ.get("AGORA_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "scheduler",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "agora.urls"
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
                "scheduler.roles.contexto_rol",
            ],
        },
    }
]
WSGI_APPLICATION = "agora.wsgi.application"

# Base de datos: MariaDB 10.11 de XAMPP (puerto 3307). Los valores se leen del archivo .env
# o de variables de entorno; AGORA_DB=sqlite vuelve a usar el archivo db.sqlite3.
if os.environ.get("AGORA_DB", "mysql").lower() == "sqlite":
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}
else:
    if not os.environ.get("AGORA_DB_PASSWORD"):
        raise ImproperlyConfigured(
            "Falta la contraseña de MySQL. Escríbela en el archivo .env, en la línea AGORA_DB_PASSWORD=, "
            "con el mismo valor que usaste al crear el usuario agora."
        )
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": os.environ.get("AGORA_DB_NAME", "agora_db"),
            "USER": os.environ.get("AGORA_DB_USER", "agora"),
            "PASSWORD": os.environ["AGORA_DB_PASSWORD"],
            "HOST": os.environ.get("AGORA_DB_HOST", "127.0.0.1"),
            "PORT": os.environ.get("AGORA_DB_PORT", "3307"),
            "OPTIONS": {
                "charset": "utf8mb4",
                "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
            },
            "TEST": {"CHARSET": "utf8mb4", "COLLATION": "utf8mb4_unicode_ci"},
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
AUTHENTICATION_BACKENDS = ["scheduler.cuentas.UsuarioOCorreoBackend"]
LANGUAGE_CODE = "es-co"
TIME_ZONE = "America/Bogota"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "dashboard"
LOGOUT_REDIRECT_URL = "login"

# Seguridad de la sesión y del navegador
SESSION_COOKIE_AGE = 60 * 60 * 2  # la sesión vence tras 2 horas
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"

# Recuperación de contraseña: el enlace vence en 60 minutos.
# En local, los correos se guardan como archivos en la carpeta "correos" en lugar de enviarse.
PASSWORD_RESET_TIMEOUT = 60 * 60
EMAIL_BACKEND = os.environ.get("AGORA_EMAIL_BACKEND", "django.core.mail.backends.filebased.EmailBackend")
EMAIL_FILE_PATH = BASE_DIR / "correos"
DEFAULT_FROM_EMAIL = "Ágora <no-responder@agora.local>"
