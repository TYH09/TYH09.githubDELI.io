"""
Sauvegarde complète (mesure 14) : base de données + justificatifs, avec empreintes.

    python manage.py sauvegarder [--dossier CHEMIN] [--garder N]

Crée <dossier>/AAAAMMJJ-HHMMSS/ contenant :
  - base.sqlite3 (copie cohérente à chaud, API de sauvegarde SQLite)
    ou base.sql (mysqldump --single-transaction) selon le moteur ;
  - justificatifs.tar.gz (dossier MEDIA_ROOT, s'il existe) ;
  - MANIFEST.json (taille et SHA-256 de chaque fichier, pour détecter toute altération).
Conserve les N sauvegardes les plus récentes (30 par défaut) et supprime les plus anciennes.
Le dossier de sauvegarde doit rester HORS du site web et idéalement être copié ailleurs
(autre machine / stockage distant) : une sauvegarde sur le même disque ne protège pas d'une panne du disque.
"""
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import tarfile
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection


def sha256(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloc)
    return h.hexdigest()


class Command(BaseCommand):
    help = "Sauvegarde la base de données et les justificatifs, avec empreintes de contrôle."

    def add_arguments(self, parser):
        parser.add_argument("--dossier", default=None, help="Dossier de destination (défaut : DJANGO_BACKUP_DIR).")
        parser.add_argument("--garder", type=int, default=30, help="Nombre de sauvegardes à conserver (défaut : 30).")

    def handle(self, *args, **options):
        racine = Path(options["dossier"] or settings.SAUVEGARDES_DIR)
        cible = racine / datetime.now().strftime("%Y%m%d-%H%M%S")
        cible.mkdir(parents=True, exist_ok=False)
        os.chmod(cible, 0o700)  # sauvegarde lisible par le seul compte du serveur
        fichiers = [self._sauver_base(cible)]
        archive = self._sauver_justificatifs(cible)
        if archive:
            fichiers.append(archive)
        manifeste = {
            "date": datetime.now().isoformat(timespec="seconds"),
            "moteur": connection.vendor,
            "fichiers": {f.name: {"octets": f.stat().st_size, "sha256": sha256(f)} for f in fichiers},
        }
        (cible / "MANIFEST.json").write_text(json.dumps(manifeste, indent=2), encoding="utf-8")
        self._purger(racine, options["garder"])
        self.stdout.write(self.style.SUCCESS(f"Sauvegarde créée : {cible}"))
        return str(cible)

    def _sauver_base(self, cible):
        if connection.vendor == "sqlite":
            destination = cible / "base.sqlite3"
            copie = sqlite3.connect(destination)
            try:
                connection.ensure_connection()
                connection.connection.backup(copie)  # cohérent même si l'application écrit pendant ce temps
            finally:
                copie.close()
            return destination
        if connection.vendor == "mysql":
            destination = cible / "base.sql"
            reglages = connection.settings_dict
            commande = [
                "mysqldump", "--single-transaction", "--routines", "--no-tablespaces",
                f"--host={reglages['HOST'] or 'localhost'}", f"--port={reglages['PORT'] or 3306}",
                f"--user={reglages['USER']}", reglages["NAME"],
            ]
            env = {**os.environ, "MYSQL_PWD": reglages["PASSWORD"] or ""}  # jamais dans la ligne de commande
            try:
                with open(destination, "wb") as sortie:
                    subprocess.run(commande, stdout=sortie, env=env, check=True)
            except (OSError, subprocess.CalledProcessError) as exc:
                shutil.rmtree(cible, ignore_errors=True)
                raise CommandError(f"mysqldump a échoué : {exc}") from exc
            return destination
        raise CommandError(f"Moteur de base non pris en charge : {connection.vendor}")

    def _sauver_justificatifs(self, cible):
        media = Path(settings.MEDIA_ROOT)
        if not media.is_dir() or not any(media.iterdir()):
            return None
        destination = cible / "justificatifs.tar.gz"
        with tarfile.open(destination, "w:gz") as tar:
            tar.add(media, arcname="justificatifs")
        return destination

    def _purger(self, racine, garder):
        sauvegardes = sorted(d for d in racine.iterdir() if d.is_dir() and (d / "MANIFEST.json").exists())
        for ancienne in sauvegardes[: max(len(sauvegardes) - garder, 0)]:
            shutil.rmtree(ancienne)
