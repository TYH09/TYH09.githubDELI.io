"""
Routes racine. Toute l'API vit sous /api/ ; /admin/ donne un accès
immédiat (hors frontend React, à construire séparément) aux écrans RH /
Administrateur via l'admin Django, en attendant les interfaces dédiées.
"""
from django.conf import settings
from django.contrib import admin
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import include, path

from accounts.jwt_cookies import ConnexionView, DeconnexionView, RafraichissementView
from accounts.views import ContactsAideView, ChangerMonMotDePasseView, MeView
from conges.views import (
    AbsencesEquipeView, AlertesSoldeRHView, DashboardRHView, DemandesEnAttenteRHView,
    EmployesSansCongeAnnuelView, ExportDemandesCSVView, ParametresSystemeView,
)

urlpatterns = [
    # Chemin configurable (DJANGO_ADMIN_URL) et fermé aux adresses non autorisées (mesure 10).
    path(settings.ADMIN_URL, admin.site.urls),
    path("api/auth/token/", ConnexionView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", RafraichissementView.as_view(), name="token_refresh"),
    path("api/auth/logout/", DeconnexionView.as_view(), name="logout"),
    path("api/aide/contacts/", ContactsAideView.as_view(), name="aide-contacts"),
    path("api/me/", MeView.as_view(), name="me"),
    path("api/me/mot-de-passe/", ChangerMonMotDePasseView.as_view(), name="me-mot-de-passe"),
    path("api/equipe/absences/", AbsencesEquipeView.as_view(), name="equipe-absences"),
    path("api/dashboard/rh/", DashboardRHView.as_view(), name="dashboard-rh"),
    path("api/dashboard/rh/demandes-en-attente/", DemandesEnAttenteRHView.as_view(), name="rh-demandes-en-attente"),
    path("api/dashboard/rh/employes-sans-conge-annuel/", EmployesSansCongeAnnuelView.as_view(),
         name="rh-employes-sans-conge-annuel"),
    path("api/dashboard/rh/alertes-solde/", AlertesSoldeRHView.as_view(), name="rh-alertes-solde"),
    path("api/parametres-systeme/", ParametresSystemeView.as_view(), name="parametres-systeme"),
    path("api/export/demandes.csv", ExportDemandesCSVView.as_view(), name="export-demandes-csv"),
    path("api/", include("conges.urls")),
    path("api/", include("accounts.urls")),
]
# Aucune route /media/ publique : les justificatifs (certificats médicaux, etc.)
# ne sortent que par /api/demandes/{id}/justificatif/, derrière authentification
# et contrôle de périmètre.


# Mesure 11 — pages d'erreur personnalisées : JSON pour l'API, page de marque ailleurs
# (aucune trace technique, aucun nom de composant).
def page_introuvable(request, exception=None):
    if request.path.startswith("/api/"):
        return JsonResponse({"detail": "Ressource introuvable."}, status=404)
    return render(request, "404.html", status=404)


def erreur_serveur(request):
    if request.path.startswith("/api/"):
        return JsonResponse({"detail": "Erreur interne du serveur."}, status=500)
    return render(request, "500.html", status=500)


handler404 = "config.urls.page_introuvable"
handler500 = "config.urls.erreur_serveur"
