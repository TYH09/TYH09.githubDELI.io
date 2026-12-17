"""
Teste une sauvegarde en la RESTAURANT dans un dossier temporaire (mesure 14) :
une sauvegarde jamais testée n'est qu'une supposition.

    python manage.py verifier_sauvegarde [CHEMIN]     (défaut : la plus récente)

Contrôles : empreintes SHA-256 du MANIFEST ; base SQLite ouverte, `PRAGMA
integrity_check` et comptage des tables clés ; archive des justificatifs extraite
et relue. Pour MySQL, vérifie l'empreinte et la fin du fichier (« Dump completed »)
et indique la commande de restauration à tester sur une base vide.
N'écrit JAMAIS dans la base ni dans les justificatifs en service.
"""
import json
import sqlite3
import tarfile
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from .sauvegarder import sha256

TABLES_CLES = ("accounts_utilisateur", "conges_soldeconge", "conges_demandeconge", "conges_journalaudit")


class Command(BaseCommand):
    help = "Vérifie une sauvegarde en la restaurant dans un dossier temporaire."

    def add_arguments(self, parser):
        parser.add_argument("chemin", nargs="?", default=None)

    def handle(self, *args, **options):
        dossier = self._choisir(options["chemin"])
        manifeste = json.loads((dossier / "MANIFEST.json").read_text(encoding="utf-8"))
        for nom, infos in manifeste["fichiers"].items():
            fichier = dossier / nom
            if not fichier.is_file():
                raise CommandError(f"Fichier manquant : {nom}")
            if sha256(fichier) != infos["sha256"]:
                raise CommandError(f"Empreinte différente (fichier altéré ou corrompu) : {nom}")
            self.stdout.write(f"  OK empreinte  {nom}")
        with tempfile.TemporaryDirectory(prefix="restauration_") as tmp:
            if "base.sqlite3" in manifeste["fichiers"]:
                self._verifier_sqlite(dossier / "base.sqlite3")
            elif "base.sql" in manifeste["fichiers"]:
                self._verifier_mysql(dossier / "base.sql", dossier.name)
            if "justificatifs.tar.gz" in manifeste["fichiers"]:
                with tarfile.open(dossier / "justificatifs.tar.gz") as tar:
                    tar.extractall(tmp, filter="data")
                nombre = sum(1 for p in Path(tmp).rglob("*") if p.is_file())
                self.stdout.write(f"  OK justificatifs restaurés ({nombre} fichier(s))")
        self.stdout.write(self.style.SUCCESS(f"Sauvegarde {dossier.name} vérifiée : restauration possible."))

    def _choisir(self, chemin):
        if chemin:
            dossier = Path(chemin)
        else:
            candidates = sorted(d for d in Path(settings.SAUVEGARDES_DIR).glob("*") if (d / "MANIFEST.json").exists())
            if not candidates:
                raise CommandError("Aucune sauvegarde trouvée.")
            dossier = candidates[-1]
        if not (dossier / "MANIFEST.json").is_file():
            raise CommandError(f"MANIFEST.json introuvable dans {dossier}")
        return dossier

    def _verifier_sqlite(self, fichier):
        base = sqlite3.connect(f"file:{fichier}?mode=ro", uri=True)
        try:
            resultat = base.execute("PRAGMA integrity_check").fetchone()[0]
            if resultat != "ok":
                raise CommandError(f"Base sauvegardée corrompue : {resultat}")
            self.stdout.write("  OK intégrité de la base (PRAGMA integrity_check)")
            for table in TABLES_CLES:
                n = base.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]  # noqa: S608 - noms constants
                self.stdout.write(f"  OK table {table} : {n} ligne(s)")
        except sqlite3.Error as exc:
            raise CommandError(f"Base sauvegardée illisible : {exc}") from exc
        finally:
            base.close()

    def _verifier_mysql(self, fichier, nom):
        with open(fichier, "rb") as f:
            f.seek(max(fichier.stat().st_size - 200, 0))
            fin = f.read().decode("utf-8", "ignore")
        if "Dump completed" not in fin:
            raise CommandError("Le dump MySQL est incomplet (fin de fichier absente).")
        self.stdout.write("  OK dump MySQL complet")
        self.stdout.write(f"  À tester sur une base vide : mysql NOM_BASE_TEST < {fichier}")
