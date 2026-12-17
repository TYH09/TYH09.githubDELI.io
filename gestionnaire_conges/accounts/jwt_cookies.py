"""
Authentification JWT avec jeton de rafraîchissement en cookie HttpOnly
(mesure de sécurité n° 8).

Pourquoi : un jeton gardé dans localStorage est lisible par n'importe quel script
injecté (faille XSS) et vole la session pour 7 jours. Ici :

  - le jeton d'ACCÈS (15 min) est renvoyé dans le corps JSON et gardé en mémoire
    par l'application ; il n'est jamais écrit sur disque ;
  - le jeton de RAFRAÎCHISSEMENT n'est jamais visible du JavaScript : il voyage
    dans le cookie `gc_refresh` (HttpOnly, Secure en production, SameSite=Strict,
    limité aux routes /api/auth/) ;
  - protection CSRF « double soumission signée » : le serveur pose aussi un cookie
    lisible `gc_csrf` = HMAC(clé secrète, jeton de rafraîchissement). Pour
    rafraîchir ou se déconnecter, l'application renvoie cette valeur dans l'en-tête
    `X-CSRF-Token`. Un site tiers ne peut ni lire ce cookie ni en fabriquer un
    valide, même s'il parvenait à déposer un cookie (la valeur est liée au jeton) ;
  - rotation + liste noire : chaque rafraîchissement émet un nouveau jeton et
    invalide l'ancien ; la déconnexion invalide le jeton côté serveur.
"""
import hashlib
import hmac

from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from conges.models import JournalAudit

COOKIE_REFRESH = "gc_refresh"
COOKIE_CSRF = "gc_csrf"
ENTETE_CSRF = "HTTP_X_CSRF_TOKEN"
CHEMIN_COOKIE_REFRESH = "/api/auth/"


def jeton_csrf(jeton_refresh):
    """Valeur du cookie/en-tête CSRF, liée au jeton de rafraîchissement."""
    return hmac.new(
        settings.SECRET_KEY.encode(), b"gc-csrf:" + jeton_refresh.encode(), hashlib.sha256
    ).hexdigest()


def _duree_cookie():
    return int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds())


def poser_cookies(reponse, jeton_refresh):
    options = {
        "max_age": _duree_cookie(),
        "secure": settings.JWT_COOKIE_SECURE,
        "samesite": settings.JWT_COOKIE_SAMESITE,
    }
    reponse.set_cookie(COOKIE_REFRESH, jeton_refresh, httponly=True, path=CHEMIN_COOKIE_REFRESH, **options)
    reponse.set_cookie(COOKIE_CSRF, jeton_csrf(jeton_refresh), httponly=False, path="/", **options)


def effacer_cookies(reponse):
    for nom, chemin in ((COOKIE_REFRESH, CHEMIN_COOKIE_REFRESH), (COOKIE_CSRF, "/")):
        reponse.delete_cookie(nom, path=chemin, samesite=settings.JWT_COOKIE_SAMESITE)


def _refresh_depuis_cookie(request):
    """Jeton de rafraîchissement du cookie, après contrôle CSRF.
    Retourne (jeton, None) ou (None, Response d'erreur)."""
    jeton = request.COOKIES.get(COOKIE_REFRESH, "")
    if not jeton:
        return None, Response({"detail": "Session absente ou expirée."}, status=status.HTTP_401_UNAUTHORIZED)
    envoye = request.META.get(ENTETE_CSRF, "")
    if not envoye or not hmac.compare_digest(envoye, jeton_csrf(jeton)):
        return None, Response({"detail": "Jeton CSRF invalide."}, status=status.HTTP_403_FORBIDDEN)
    return jeton, None


class ConnexionView(TokenObtainPairView):
    """POST /api/auth/token/ — identifiants -> {access} + cookies de session."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = TokenObtainPairSerializer

    def get_serializer_context(self):
        # django-axes marque la requête Django (pas l'enveloppe DRF) comme verrouillée :
        # on lui transmet donc la vraie HttpRequest, que son middleware relit pour répondre 429.
        contexte = super().get_serializer_context()
        contexte["request"] = self.request._request
        return contexte

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as exc:
            raise InvalidToken(exc.args[0]) from exc
        donnees = serializer.validated_data
        reponse = Response({"access": donnees["access"]}, status=status.HTTP_200_OK)
        poser_cookies(reponse, donnees["refresh"])
        user = serializer.user
        JournalAudit.objects.create(
            auteur=user, action="Connexion réussie", entite_concernee=f"Utilisateur#{user.pk}",
        )
        return reponse


class RafraichissementView(APIView):
    """POST /api/auth/token/refresh/ — cookie + en-tête CSRF -> {access}, cookies renouvelés."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        jeton, erreur = _refresh_depuis_cookie(request)
        if erreur is not None:
            if erreur.status_code == status.HTTP_401_UNAUTHORIZED:
                effacer_cookies(erreur)
            return erreur
        try:
            # Vérifie signature, expiration et liste noire avant toute rotation.
            identifiant = RefreshToken(jeton)["user_id"]
            user = get_user_model().objects.filter(pk=identifiant).first()
            if user is None or not user.is_active:
                raise TokenError("Compte désactivé ou supprimé.")
            serializer = TokenRefreshSerializer(data={"refresh": jeton})
            serializer.is_valid(raise_exception=True)
        except TokenError:
            reponse = Response({"detail": "Session expirée."}, status=status.HTTP_401_UNAUTHORIZED)
            effacer_cookies(reponse)
            return reponse
        donnees = serializer.validated_data
        reponse = Response({"access": donnees["access"]}, status=status.HTTP_200_OK)
        poser_cookies(reponse, donnees.get("refresh", jeton))
        return reponse


class DeconnexionView(APIView):
    """POST /api/auth/logout/ — invalide le jeton côté serveur et efface les cookies."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        jeton = request.COOKIES.get(COOKIE_REFRESH, "")
        if jeton:
            _, erreur = _refresh_depuis_cookie(request)
            if erreur is not None:
                return erreur
            try:
                RefreshToken(jeton).blacklist()
            except TokenError:
                pass  # déjà expiré ou invalidé : le but (plus de session) est atteint
        reponse = Response(status=status.HTTP_204_NO_CONTENT)
        effacer_cookies(reponse)
        return reponse
