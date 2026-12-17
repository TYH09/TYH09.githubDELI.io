"""
Briques de sécurité transverses (mesures 4, 9 et 10 du document « Mesures de
sécurité ») : adresse IP du client derrière un proxy, verrouillage des
connexions (django-axes), accès restreint à /admin/ et en-têtes de réponse.
"""
from django.conf import settings
from django.http import Http404, JsonResponse


def ip_client(request):
    """Adresse IP réelle du client.

    Derrière un proxy (PythonAnywhere, Netlify…), REMOTE_ADDR est celle du proxy et
    X-Forwarded-For est une liste « client, proxy1, proxy2 » où chaque proxy de
    confiance ajoute l'adresse qui l'a contacté. Seule l'entrée ajoutée par NOTRE
    proxy est fiable (la dernière, quand un seul proxy est de confiance) : les
    entrées de gauche peuvent être forgées par le client. Avec
    DJANGO_TRUSTED_PROXY_COUNT=0 (développement local), on ignore l'en-tête."""
    nombre = settings.TRUSTED_PROXY_COUNT
    if nombre > 0:
        adresses = [a.strip() for a in request.META.get("HTTP_X_FORWARDED_FOR", "").split(",") if a.strip()]
        if len(adresses) >= nombre:
            return adresses[-nombre]
    return request.META.get("REMOTE_ADDR", "")


def est_chemin_admin(chemin):
    return chemin.startswith("/" + settings.ADMIN_URL)


def hors_admin(request, credentials=None):
    """Liste blanche d'axes : /admin/ n'est PAS soumis au verrouillage (cf. mesure 4,
    « sauf sur /admin/ »). Son accès est limité autrement, par la mesure 10 (fermé en
    production tant qu'aucune adresse IP n'est autorisée)."""
    return est_chemin_admin(getattr(request, "path", "") or "")


def reponse_verrouillage(request, response=None, credentials=None):
    """Réponse d'axes quand le compte est verrouillé : JSON 429, avec Retry-After."""
    reponse = JsonResponse(
        {"detail": "Trop de tentatives de connexion échouées. Réessayez dans quelques minutes."},
        status=429,
    )
    delai = settings.AXES_COOLOFF_TIME
    secondes = int(delai.total_seconds()) if hasattr(delai, "total_seconds") else int(float(delai) * 3600)
    reponse["Retry-After"] = str(secondes)
    return reponse


class RestreindreAdminMiddleware:
    """/admin/ n'existe (404, sans indice) que pour les adresses IP autorisées.

    - Développement (DEBUG) : ouvert à tous, pour le confort.
    - Production : ouvert seulement si DJANGO_ADMIN_ENABLED=1 ET si l'adresse du
      client figure dans DJANGO_ADMIN_ALLOWED_IPS. Sans liste, l'admin Django est
      fermé : l'application a son propre écran d'administration (rôle
      Administrateur), l'admin Django n'est qu'un outil de dépannage."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if est_chemin_admin(request.path) and not self._autorise(request):
            raise Http404("Page introuvable.")
        return self.get_response(request)

    @staticmethod
    def _autorise(request):
        if settings.DEBUG:
            return True
        if not settings.ADMIN_ACTIVE or not settings.ADMIN_ALLOWED_IPS:
            return False
        return ip_client(request) in settings.ADMIN_ALLOWED_IPS


class EnTetesSecuriteMiddleware:
    """En-têtes de réponse du backend.

    - API : `Content-Security-Policy: default-src 'none'` (elle ne sert que du JSON,
      des CSV et des fichiers : aucune ressource à charger), `Cache-Control: no-store`
      (données personnelles : jamais mises en cache par le navigateur ou un proxy).
    - /admin/ : CSP restreinte aux ressources du site lui-même.
    - Pages d'erreur HTML : styles en ligne uniquement.
    Le navigateur de l'API de développement (DEBUG) est laissé sans CSP."""

    CSP_API = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
    CSP_ADMIN = (
        "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
        "frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    )
    CSP_PAGE = "default-src 'none'; style-src 'unsafe-inline'; img-src data:; frame-ancestors 'none'; base-uri 'none'"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        reponse = self.get_response(request)
        if settings.DEBUG:
            return reponse
        chemin = request.path
        if est_chemin_admin(chemin):
            reponse.setdefault("Content-Security-Policy", self.CSP_ADMIN)
        elif chemin.startswith("/api/"):
            reponse.setdefault("Content-Security-Policy", self.CSP_API)
            reponse.setdefault("Cache-Control", "no-store")
            reponse.setdefault("Pragma", "no-cache")
        else:
            reponse.setdefault("Content-Security-Policy", self.CSP_PAGE)
        reponse.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        return reponse
