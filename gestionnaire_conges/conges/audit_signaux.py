"""
Journal d'audit des événements de connexion (mesure 12) : échecs de connexion
et verrouillages, enregistrés avec l'adresse IP (jamais le mot de passe).
Les réussites, annulations, changements de mot de passe et de paramètres sont
journalisés là où ils se produisent (vues).
"""
from axes.signals import user_locked_out
from django.contrib.auth.signals import user_login_failed
from django.dispatch import receiver

from config.securite import ip_client

from .models import JournalAudit


def _nettoyer(valeur, taille=60):
    """Nom saisi par un tiers : tronqué et sans caractère de contrôle (anti-pollution du journal)."""
    return "".join(c for c in str(valeur or "") if c.isprintable())[:taille] or "(vide)"


@receiver(user_login_failed)
def journaliser_echec_connexion(sender, credentials=None, request=None, **kwargs):
    if request is not None and getattr(request, "axes_locked_out", False):
        return  # déjà tracé par le verrouillage : évite d'inonder le journal pendant une attaque
    JournalAudit.objects.create(
        auteur=None, action="Connexion échouée",
        entite_concernee=f"Compte : {_nettoyer((credentials or {}).get('username'))}",
        valeur_apres=f"ip={ip_client(request) if request is not None else '?'}",
    )


@receiver(user_locked_out)
def journaliser_verrouillage(sender, request=None, username=None, ip_address=None, **kwargs):
    JournalAudit.objects.create(
        auteur=None, action="Compte verrouillé (trop d'échecs de connexion)",
        entite_concernee=f"Compte : {_nettoyer(username)}", valeur_apres=f"ip={ip_address or '?'}",
    )
