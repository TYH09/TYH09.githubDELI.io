"""Aligne `is_active` sur `actif` pour les comptes existants (mesure de sécurité 7).

Un compte n'est conservé actif que s'il l'est dans les deux champs : la migration
ne rend jamais un compte plus permissif qu'avant."""
from django.db import migrations
from django.db.models import Q


def aligner(apps, schema_editor):
    Utilisateur = apps.get_model("accounts", "Utilisateur")
    Utilisateur.objects.filter(Q(actif=False) | Q(is_active=False)).update(actif=False, is_active=False)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0005_telephone_validation")]
    operations = [migrations.RunPython(aligner, migrations.RunPython.noop)]
