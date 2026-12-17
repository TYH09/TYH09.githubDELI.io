"""
Configuration Django — Gestionnaire de Congés (Delifood Agro-Industry)
Stack visée (cahier des charges v1.1) : React.js / Django / MySQL.
En développement, la base par défaut est SQLite pour un démarrage immédiat
sans serveur MySQL ; bascule vers MySQL pilotée par variables d'environnement
(voir README.md).
"""
import os
import sys
from datetime import timedelta
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


def _charger_env(chemin):
    """Charge un fichier .env minimal (CLE=valeur, # commentaires) dans
    os.environ, sans dépendance externe. Une variable déjà définie dans
    l'environnement réel garde la priorité sur le fichier (setdefault)."""
    if not chemin.is_file():
        return
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#") or "=" not in ligne:
            continue
        cle, _, valeur = ligne.partition("=")
        os.environ.setdefault(cle.strip(), valeur.strip().strip('"').strip("'"))


_charger_env(BASE_DIR / ".env")



def _booleen(nom, defaut):
    """Variable d'environnement booléenne : « 1 » = vrai, toute autre valeur = faux."""
    return os.environ.get(nom, "1" if defaut else "0") == "1"


def _liste(nom, defaut=""):
    return [v.strip() for v in os.environ.get(nom, defaut).split(",") if v.strip()]


# `manage.py test` : seul cas où la configuration n'exige pas de variables d'environnement.
TESTING = "test" in sys.argv[1:2]

# ---------------------------------------------------------------------------
# Mesure 1 — paramètres sensibles : UNIQUEMENT depuis l'environnement (ou .env).
# Rien de secret dans le code ni sur GitHub ; par défaut le site est en mode
# production (DEBUG désactivé, hôtes limités).
# ---------------------------------------------------------------------------
DEBUG = _booleen("DJANGO_DEBUG", False)

try:
    SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
except KeyError:
    if not TESTING:
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY n'est pas défini. Générez une clé avec : "
            "python -c \"import secrets; print(secrets.token_urlsafe(64))\" "
            "puis placez-la dans le fichier .env ou dans l'environnement du serveur."
        ) from None
    SECRET_KEY = "cle-reservee-aux-tests-automatiques-jamais-utilisee-en-service-0123456789"

if not DEBUG and not TESTING and (len(SECRET_KEY) < 50 or SECRET_KEY.startswith(("change-moi", "dev-secret"))):
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY est trop courte ou reprend une valeur d'exemple : générez-en une nouvelle "
        "(python -c \"import secrets; print(secrets.token_urlsafe(64))\")."
    )

ALLOWED_HOSTS = _liste("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
if not DEBUG and "*" in ALLOWED_HOSTS:
    raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS ne doit pas contenir « * » en production.")

# ---------------------------------------------------------------------------
# Mesure 5 — HTTPS. Actif dès que DEBUG est désactivé (DJANGO_FORCE_HTTPS=0 pour
# le désactiver, par exemple pour un essai local en HTTP sans DEBUG).
# Derrière un proxy (PythonAnywhere), X-Forwarded-Proto indique le protocole d'origine.
# ---------------------------------------------------------------------------
FORCER_HTTPS = _booleen("DJANGO_FORCE_HTTPS", not DEBUG) and not TESTING
if FORCER_HTTPS:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31_536_000  # 1 an : le navigateur refuse ensuite tout accès en HTTP
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Strict"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
CSRF_TRUSTED_ORIGINS = _liste("CSRF_TRUSTED_ORIGINS", os.environ.get("CORS_ALLOWED_ORIGINS", ""))

# Nombre de proxys de confiance devant l'application (1 sur PythonAnywhere) : sert à
# lire la vraie adresse IP du client (verrouillage des connexions, accès à /admin/).
TRUSTED_PROXY_COUNT = int(os.environ.get("DJANGO_TRUSTED_PROXY_COUNT", "0" if DEBUG else "1"))

# ---------------------------------------------------------------------------
# Mesure 10 — /admin/ : fermé en production sauf adresses IP autorisées.
# ---------------------------------------------------------------------------
ADMIN_URL = os.environ.get("DJANGO_ADMIN_URL", "admin/").strip("/") + "/"
ADMIN_ACTIVE = _booleen("DJANGO_ADMIN_ENABLED", DEBUG)
ADMIN_ALLOWED_IPS = _liste("DJANGO_ADMIN_ALLOWED_IPS")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Tiers
    "rest_framework",
    "rest_framework_simplejwt",
    "django_filters",
    "corsheaders",
    "rest_framework_simplejwt.token_blacklist",  # déconnexion : invalidation des jetons de rafraîchissement
    "axes",  # limitation des tentatives de connexion
    # Applications métier
    "accounts",
    "conges",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "config.securite.RestreindreAdminMiddleware",
    "config.securite.EnTetesSecuriteMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "axes.middleware.AxesMiddleware",  # doit rester le dernier
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],  # pages d'erreur personnalisées (404, 500…)
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# ---------------------------------------------------------------------------
# Base de données
# Par défaut : SQLite (démarrage immédiat). Pour MySQL (cible de production
# du cahier des charges), définir la variable d'environnement DB_ENGINE=mysql
# ainsi que DB_NAME / DB_USER / DB_PASSWORD / DB_HOST / DB_PORT.
# ---------------------------------------------------------------------------
if os.environ.get("DB_ENGINE") == "mysql":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": os.environ.get("DB_NAME", "gestionnaire_conges"),
            "USER": os.environ.get("DB_USER", "root"),
            "PASSWORD": os.environ.get("DB_PASSWORD", ""),
            "HOST": os.environ.get("DB_HOST", "localhost"),
            "PORT": os.environ.get("DB_PORT", "3306"),
            "OPTIONS": {"charset": "utf8mb4"},
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

AUTH_USER_MODEL = "accounts.Utilisateur"

# Interface en français, fuseau Afrique/Douala (cahier des charges §6.6)
LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Africa/Douala"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"  # justificatifs uploadés (certificats, etc.)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# Django REST Framework + JWT
# Authentification JWT simple retenue pour la v1 (cf. §15 Risques du CDC :
# "JWT simple pour la version 1, évolution SSO envisageable ultérieurement").
# ---------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ) + (("rest_framework.authentication.SessionAuthentication",) if DEBUG else ()),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_FILTER_BACKENDS": ("django_filters.rest_framework.DjangoFilterBackend",),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    # Mesure 10 : l'interface web navigable de DRF (formulaires, liens) n'existe qu'en développement.
    "DEFAULT_RENDERER_CLASSES": ("rest_framework.renderers.JSONRenderer",)
    + (("rest_framework.renderers.BrowsableAPIRenderer",) if DEBUG else ()),
}

# Mesure 8 — jeton d'accès court (gardé en mémoire par l'application) ; le jeton de
# rafraîchissement vit dans un cookie HttpOnly (cf. accounts/jwt_cookies.py).
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,
}
JWT_COOKIE_SECURE = FORCER_HTTPS
JWT_COOKIE_SAMESITE = os.environ.get("JWT_COOKIE_SAMESITE", "Strict")

# ---------------------------------------------------------------------------
# Mesure 4 — limitation des tentatives de connexion (django-axes), sauf /admin/.
# 5 échecs pour un même compte depuis une même adresse IP -> blocage 15 minutes
# (réponse 429). Un succès remet le compteur à zéro.
# ---------------------------------------------------------------------------
AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
]
AXES_ENABLED = not TESTING  # les tests qui vérifient le verrouillage l'activent explicitement
AXES_FAILURE_LIMIT = int(os.environ.get("AXES_FAILURE_LIMIT", "5"))
AXES_COOLOFF_TIME = timedelta(minutes=int(os.environ.get("AXES_COOLOFF_MINUTES", "15")))
AXES_LOCKOUT_PARAMETERS = [["username", "ip_address"]]
AXES_RESET_ON_SUCCESS = True
AXES_CLIENT_IP_CALLABLE = "config.securite.ip_client"
AXES_LOCKOUT_CALLABLE = "config.securite.reponse_verrouillage"
AXES_WHITELIST_CALLABLE = "config.securite.hors_admin"
AXES_VERBOSE = False

CORS_ALLOW_ALL_ORIGINS = DEBUG
CORS_ALLOWED_ORIGINS = _liste("CORS_ALLOWED_ORIGINS") if not DEBUG else []
CORS_ALLOW_CREDENTIALS = not DEBUG  # cookie de session : uniquement vers des origines listées
CORS_ALLOW_HEADERS = (*__import__("corsheaders.defaults", fromlist=["default_headers"]).default_headers, "x-csrf-token")

# ---------------------------------------------------------------------------
# E-mail (notifications — cf. §6.6 "notifications automatiques par e-mail")
# Backend console par défaut : les e-mails s'affichent dans les logs du
# serveur de développement. Configurer EMAIL_* en production (SMTP réel).
# ---------------------------------------------------------------------------
EMAIL_BACKEND = os.environ.get(
    "EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
)
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "1") == "1"
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "conges@delifood-agro.local")

# ---------------------------------------------------------------------------
# Paramètres métier par défaut (ajustables en base via le modèle
# ParametresSysteme — écran "Administrateur" du CDC §6.5).
# ---------------------------------------------------------------------------
CONGES_DELAI_MINIMUM_JOURS_DEFAUT = 3
CONGES_SEUIL_ALERTE_SOLDE_DEFAUT = 3

# ---------------------------------------------------------------------------
# Tests : hachage de mot de passe rapide (uniquement avec `manage.py test`).
# Les hacheurs de production (PBKDF2) sont volontairement lents ; sans cette
# réduction, la suite de tests passe l'essentiel de son temps à hacher les
# mots de passe des comptes de test. Aucun effet hors `manage.py test`.
# ---------------------------------------------------------------------------


if "test" in sys.argv[1:2]:
    PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# Sauvegardes (mesure 14) : dossier hors dépôt, jamais servi par le site.
SAUVEGARDES_DIR = Path(os.environ.get("DJANGO_BACKUP_DIR", BASE_DIR / "sauvegardes"))
