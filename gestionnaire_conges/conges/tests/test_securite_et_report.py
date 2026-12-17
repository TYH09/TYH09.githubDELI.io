"""
Tests : report/cumul du congé annuel sur 3 ans, saisie du solde initial, et
mesures de sécurité (cookies JWT, verrouillage, /admin/, CSV, audit, sauvegarde).
Les dates sont calculées à partir de l'année courante : les tests ne dépendent pas du jour d'exécution.
"""
import json
import shutil
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.test import RequestFactory, TestCase, TransactionTestCase, override_settings
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from accounts.models import RoleUtilisateur, Utilisateur
from conges.droits import (
    ANNEES_CUMUL_MAX, definir_solde_initial, mettre_a_jour_droits, plafond_cumul_initial,
    report_depuis, synchroniser_soldes,
)
from conges.models import JournalAudit, SoldeConge, TypeConge
from conges.services import WorkflowError, valider_niveau
from conges.views import neutraliser_formule_csv
from config import securite

from .test_evolutions_v4 import BaseV2, creer, il_y_a_annees, payload

MDP = "Pass#1234"
AN = timezone.localdate().year


def annuel():
    return TypeConge.objects.get_or_create(
        libelle="Congé annuel", defaults={"plafond_jours": None, "decompte_solde": True, "est_conge_annuel": True},
    )[0]


def employe(nom="emp", annees=5, **kw):
    return creer(nom, RoleUtilisateur.EMPLOYE, sexe=kw.pop("sexe", "M"), date_embauche=il_y_a_annees(annees), **kw)


class ReportCongeAnnuelTests(TestCase):
    def setUp(self):
        self.type = annuel()
        self.emp = employe()

    def solde(self, annee, **kw):
        return SoldeConge.objects.create(
            utilisateur=self.emp, type_conge=self.type, annee=annee, jours_acquis=18, jours_restants=18, **kw)

    def test_le_reliquat_s_ajoute_a_l_annee_suivante(self):
        s = self.solde(AN - 1)
        s.mettre_a_jour(-5)  # 5 jours pris, 13 restants
        suivant = synchroniser_soldes(self.emp, AN)[0]
        self.assertEqual(suivant.jours_acquis, 18)
        self.assertEqual(suivant.jours_reportes, 13)
        self.assertEqual(suivant.jours_restants, 31)

    def test_cumul_sur_trois_ans_puis_expiration_de_la_premiere_annee(self):
        self.solde(AN - 2)  # rien de pris pendant 3 ans
        synchroniser_soldes(self.emp, AN)  # crée AN-1 et AN
        courant = SoldeConge.objects.get(utilisateur=self.emp, annee=AN)
        self.assertEqual(courant.jours_restants, 54)  # 3 × 18 : le maximum cumulable
        self.assertEqual(courant.jours_a_expirer, 18)  # la 1re année expirera le 31/12
        suivant = synchroniser_soldes(self.emp, AN + 1)[0]
        self.assertEqual(suivant.jours_expires, 18)  # perdus, déduits du solde
        self.assertEqual(suivant.jours_restants, 54)  # 18 + 18 + 18 (et non 72)
        self.assertEqual(ANNEES_CUMUL_MAX, 3)

    def test_les_jours_les_plus_anciens_sont_consommes_en_premier(self):
        anciens = self.solde(AN - 2)
        synchroniser_soldes(self.emp, AN)
        courant = SoldeConge.objects.get(utilisateur=self.emp, annee=AN)
        courant.mettre_a_jour(-20)  # 18 de N-2 puis 2 de N-1
        courant.refresh_from_db()
        self.assertEqual(courant.jours_a_expirer, 0)
        suivant = synchroniser_soldes(self.emp, AN + 1)[0]
        self.assertEqual(suivant.jours_expires, 0)
        self.assertEqual(suivant.jours_restants, 16 + 18 + 18)
        self.assertEqual(anciens.annee, AN - 2)

    def test_une_demande_validee_en_retard_corrige_l_annee_suivante(self):
        precedent = self.solde(AN - 1)
        suivant = synchroniser_soldes(self.emp, AN)[0]
        self.assertEqual(suivant.jours_restants, 36)
        precedent.mettre_a_jour(-10)
        suivant.refresh_from_db()
        self.assertEqual(suivant.jours_reportes, 8)
        self.assertEqual(suivant.jours_restants, 26)

    def test_annees_sans_consultation_sont_rattrapees(self):
        self.solde(AN - 3)
        synchroniser_soldes(self.emp, AN)
        self.assertEqual(
            list(SoldeConge.objects.filter(utilisateur=self.emp).order_by("annee").values_list("annee", flat=True)),
            [AN - 3, AN - 2, AN - 1, AN],
        )
        # le reliquat de AN-3 a expiré à l'ouverture de AN
        self.assertEqual(SoldeConge.objects.get(utilisateur=self.emp, annee=AN).jours_restants, 54)

    def test_changement_de_droit_conserve_le_reliquat(self):
        self.solde(AN - 1)
        synchroniser_soldes(self.emp, AN)
        self.emp.sexe, self.emp.a_enfant, self.emp.age_dernier_enfant = "F", True, 3
        self.emp.save()
        mettre_a_jour_droits(self.emp)  # 21 jours/an pour une mère d'enfant ≤ 6 ans
        courant = SoldeConge.objects.get(utilisateur=self.emp, type_conge=self.type, annee=AN)
        self.assertEqual((courant.jours_acquis, courant.jours_reportes, courant.jours_restants), (21, 18, 39))

    def test_report_depuis_est_pur(self):
        s = SoldeConge(jours_reportes_anciens=4, jours_reportes_recents=6, jours_acquis=18, jours_pris=7)
        self.assertEqual(report_depuis(s), (3, 18, 0))


class SoldeInitialTests(BaseV2):
    def setUp(self):
        super().setUp()
        annuel()
        self.admin = creer("adm", RoleUtilisateur.ADMINISTRATEUR)
        self.client.force_authenticate(user=self.admin)

    def creer(self, **kw):
        return self.client.post("/api/utilisateurs/", payload(**kw), format="json")

    def test_le_cumul_s_ajoute_au_droit_de_l_annee(self):
        r = self.creer(cumul_conge_annuel=36, sexe="M")
        self.assertEqual(r.status_code, 201, r.data)
        s = SoldeConge.objects.get(utilisateur__username="nouveau", annee=AN)
        self.assertEqual((s.jours_acquis, s.jours_reportes, s.jours_restants), (18, 36, 54))  # 18 + 36 = 54
        self.assertEqual(s.jours_a_expirer, 18)  # la plus ancienne année expirera le 31/12
        self.assertTrue(JournalAudit.objects.filter(action="Création utilisateur").exists())

    def test_cumul_partiel(self):
        self.assertEqual(self.creer(cumul_conge_annuel=7.5, sexe="M").status_code, 201)
        s = SoldeConge.objects.get(utilisateur__username="nouveau", annee=AN)
        self.assertEqual((s.jours_acquis, s.jours_reportes, s.jours_restants, s.jours_pris), (18, 7.5, 25.5, 0))

    def test_plafond_du_cumul_selon_droit_et_anciennete(self):
        self.assertEqual(self.creer(cumul_conge_annuel=37, sexe="M").status_code, 400)  # > 2 × 18
        r = self.creer(cumul_conge_annuel=36, sexe="M")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(
            self.creer(username="b", matricule="BBBBBBBB1", cumul_conge_annuel=19,
                       date_embauche=str(il_y_a_annees(1)), sexe="M").status_code, 400)  # 1 an -> 18 max

    def test_refuse_sans_un_an_d_anciennete(self):
        r = self.creer(cumul_conge_annuel=5, date_embauche=str(il_y_a_annees(0)))
        self.assertEqual(r.status_code, 400)
        self.assertIn("cumul_conge_annuel", r.data)

    def test_sans_saisie_le_comportement_est_inchange(self):
        self.assertEqual(self.creer(sexe="M").status_code, 201)
        self.assertEqual(SoldeConge.objects.get(utilisateur__username="nouveau", annee=AN).jours_restants, 18)

    def test_le_cumul_saisi_expire_comme_un_cumul_calcule(self):
        self.assertEqual(self.creer(cumul_conge_annuel=36, sexe="M").status_code, 201)
        nouveau = Utilisateur.objects.get(username="nouveau")
        suivant = synchroniser_soldes(nouveau, AN + 1)[0]
        self.assertEqual((suivant.jours_expires, suivant.jours_reportes, suivant.jours_restants), (18, 36, 54))

    def test_plafond_avec_droit_de_21_jours(self):
        femme = Utilisateur(role="EMPLOYE", sexe="F", a_enfant=True, age_dernier_enfant=2,
                            date_embauche=il_y_a_annees(4))
        self.assertEqual(plafond_cumul_initial(femme), 42)  # 2 × 21 ; total max 63

    def test_definir_solde_initial_ignore_un_non_eligible(self):
        nouveau = creer("jeune", RoleUtilisateur.EMPLOYE, sexe="M", date_embauche=il_y_a_annees(0))
        self.assertIsNone(definir_solde_initial(nouveau, 5))


class DoubleValidationTests(BaseV2):
    def test_une_demande_deja_traitee_ne_peut_pas_etre_validee_de_nouveau(self):
        from conges.models import DecisionValidation, DemandeConge, NiveauValidation
        from conges.tests.test_evolutions_v4 import ouvre
        from datetime import timedelta

        type_ = annuel()
        emp = employe("e1", sexe="M", departement=self.prod)
        synchroniser_soldes(emp, AN)
        debut = timezone.localdate() + timedelta(days=ouvre(10))
        d = DemandeConge.objects.create(utilisateur=emp, type_conge=type_, date_debut=debut, date_fin=debut)
        from conges.services import soumettre_demande
        soumettre_demande(d)
        copie_perimee = DemandeConge.objects.get(pk=d.pk)  # lue avant la première validation
        valider_niveau(d, NiveauValidation.MANAGER, DecisionValidation.APPROUVE, self.m_prod)
        with self.assertRaises(WorkflowError):
            valider_niveau(copie_perimee, NiveauValidation.MANAGER, DecisionValidation.APPROUVE, self.m_prod)
        self.assertEqual(copie_perimee.validations.count(), 1)


class CookiesJwtTests(APITestCase):
    def setUp(self):
        self.user = creer("kam", RoleUtilisateur.EMPLOYE, sexe="M")

    def connecter(self):
        return self.client.post("/api/auth/token/", {"username": "kam", "password": MDP}, format="json")

    def test_connexion_pose_un_cookie_httponly_et_ne_renvoie_pas_le_refresh(self):
        r = self.connecter()
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.data)
        self.assertNotIn("refresh", r.data)
        refresh = r.cookies["gc_refresh"]
        self.assertTrue(refresh["httponly"])
        self.assertEqual(refresh["path"], "/api/auth/")
        self.assertEqual(refresh["samesite"], "Strict")
        self.assertFalse(r.cookies["gc_csrf"]["httponly"])
        self.assertTrue(JournalAudit.objects.filter(action="Connexion réussie").exists())

    def test_rafraichissement_exige_cookie_et_entete_csrf(self):
        r = self.connecter()
        csrf = r.cookies["gc_csrf"].value
        self.assertEqual(self.client.post("/api/auth/token/refresh/").status_code, 403)  # sans en-tête
        self.assertEqual(
            self.client.post("/api/auth/token/refresh/", HTTP_X_CSRF_TOKEN="faux").status_code, 403)
        ok = self.client.post("/api/auth/token/refresh/", HTTP_X_CSRF_TOKEN=csrf)
        self.assertEqual(ok.status_code, 200)
        self.assertIn("access", ok.data)
        self.assertNotEqual(ok.cookies["gc_refresh"].value, r.cookies["gc_refresh"].value)  # rotation

    def test_sans_cookie_401(self):
        self.assertEqual(APIClient().post("/api/auth/token/refresh/", HTTP_X_CSRF_TOKEN="x").status_code, 401)

    def test_un_jeton_deja_tourne_est_refuse(self):
        r = self.connecter()
        ancien, csrf = r.cookies["gc_refresh"].value, r.cookies["gc_csrf"].value
        self.client.post("/api/auth/token/refresh/", HTTP_X_CSRF_TOKEN=csrf)  # tourne
        rejoue = APIClient()
        rejoue.cookies["gc_refresh"] = ancien
        from accounts.jwt_cookies import jeton_csrf
        self.assertEqual(
            rejoue.post("/api/auth/token/refresh/", HTTP_X_CSRF_TOKEN=jeton_csrf(ancien)).status_code, 401)

    def test_deconnexion_invalide_le_jeton(self):
        r = self.connecter()
        refresh, csrf = r.cookies["gc_refresh"].value, r.cookies["gc_csrf"].value
        self.assertEqual(self.client.post("/api/auth/logout/", HTTP_X_CSRF_TOKEN=csrf).status_code, 204)
        autre = APIClient()
        autre.cookies["gc_refresh"] = refresh
        self.assertEqual(autre.post("/api/auth/token/refresh/", HTTP_X_CSRF_TOKEN=csrf).status_code, 401)

    def test_compte_desactive_ne_peut_plus_rafraichir(self):
        csrf = self.connecter().cookies["gc_csrf"].value
        self.user.actif = False
        self.user.save()
        self.assertEqual(self.client.post("/api/auth/token/refresh/", HTTP_X_CSRF_TOKEN=csrf).status_code, 401)

    def test_changement_de_mot_de_passe_coupe_les_autres_sessions(self):
        ancien = self.connecter().cookies["gc_refresh"].value
        acces = self.client.post("/api/auth/token/", {"username": "kam", "password": MDP}, format="json").data["access"]
        c = APIClient()
        c.credentials(HTTP_AUTHORIZATION=f"Bearer {acces}")
        r = c.post("/api/me/mot-de-passe/", {
            "ancien_mot_de_passe": MDP, "nouveau_mot_de_passe": "Nouveau#Mdp2026x",
            "confirmation": "Nouveau#Mdp2026x"}, format="json")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertTrue(JournalAudit.objects.filter(action="Mot de passe modifié").exists())
        autre = APIClient()
        autre.cookies["gc_refresh"] = ancien
        from accounts.jwt_cookies import jeton_csrf
        self.assertEqual(autre.post("/api/auth/token/refresh/", HTTP_X_CSRF_TOKEN=jeton_csrf(ancien)).status_code, 401)


class CompteActifTests(APITestCase):
    def test_decocher_actif_bloque_la_connexion(self):
        u = creer("zed", RoleUtilisateur.EMPLOYE, sexe="M")
        self.assertTrue(u.is_active)
        u.actif = False
        u.save()
        u.refresh_from_db()
        self.assertFalse(u.is_active)
        r = self.client.post("/api/auth/token/", {"username": "zed", "password": MDP}, format="json")
        self.assertEqual(r.status_code, 401)
        u.actif = True
        u.save(update_fields=["actif"])
        u.refresh_from_db()
        self.assertTrue(u.is_active)


@override_settings(AXES_ENABLED=True, AXES_FAILURE_LIMIT=3)
class VerrouillageTests(APITestCase):
    def setUp(self):
        creer("lock", RoleUtilisateur.EMPLOYE, sexe="M")

    def test_blocage_apres_les_echecs_puis_reponse_429(self):
        for _ in range(3):
            r = self.client.post("/api/auth/token/", {"username": "lock", "password": "mauvais"}, format="json")
            self.assertIn(r.status_code, (401, 429))
        r = self.client.post("/api/auth/token/", {"username": "lock", "password": MDP}, format="json")
        self.assertEqual(r.status_code, 429)  # même le bon mot de passe est refusé
        self.assertIn("detail", r.json())
        self.assertIn("Retry-After", r)
        self.assertTrue(JournalAudit.objects.filter(action="Connexion échouée").exists())
        self.assertTrue(JournalAudit.objects.filter(action__startswith="Compte verrouillé").exists())

    def test_un_autre_compte_n_est_pas_touche(self):
        creer("autre", RoleUtilisateur.EMPLOYE, sexe="M")
        for _ in range(4):
            self.client.post("/api/auth/token/", {"username": "lock", "password": "x"}, format="json")
        r = self.client.post("/api/auth/token/", {"username": "autre", "password": MDP}, format="json")
        self.assertEqual(r.status_code, 200)

    def test_admin_hors_verrouillage(self):
        rf = RequestFactory()
        self.assertTrue(securite.hors_admin(rf.post("/admin/login/")))
        self.assertFalse(securite.hors_admin(rf.post("/api/auth/token/")))


class AdminRestreintTests(TestCase):
    @override_settings(DEBUG=False, ADMIN_ACTIVE=False, ADMIN_ALLOWED_IPS=[])
    def test_ferme_par_defaut_en_production(self):
        self.assertEqual(self.client.get("/admin/login/").status_code, 404)

    @override_settings(DEBUG=False, ADMIN_ACTIVE=True, ADMIN_ALLOWED_IPS=["10.0.0.5"], TRUSTED_PROXY_COUNT=1)
    def test_ouvert_seulement_a_l_ip_autorisee(self):
        self.assertEqual(self.client.get("/admin/login/", HTTP_X_FORWARDED_FOR="8.8.8.8").status_code, 404)
        self.assertEqual(self.client.get("/admin/login/", HTTP_X_FORWARDED_FOR="10.0.0.5").status_code, 200)
        # une adresse forgée à gauche de l'en-tête ne contourne pas la liste blanche
        self.assertEqual(
            self.client.get("/admin/login/", HTTP_X_FORWARDED_FOR="10.0.0.5, 8.8.8.8").status_code, 404)

    @override_settings(TRUSTED_PROXY_COUNT=0)
    def test_ip_client_ignore_x_forwarded_for_sans_proxy(self):
        rf = RequestFactory().get("/", HTTP_X_FORWARDED_FOR="1.2.3.4", REMOTE_ADDR="9.9.9.9")
        self.assertEqual(securite.ip_client(rf), "9.9.9.9")


class EnTetesEtErreursTests(TestCase):
    @override_settings(DEBUG=False)
    def test_api_sans_cache_et_csp_stricte(self):
        r = self.client.get("/api/me/")
        self.assertEqual(r["Cache-Control"], "no-store")
        self.assertIn("default-src 'none'", r["Content-Security-Policy"])
        self.assertEqual(r["X-Content-Type-Options"], "nosniff")
        self.assertEqual(r["X-Frame-Options"], "DENY")

    def test_404_json_pour_l_api_et_page_de_marque_ailleurs(self):
        api = self.client.get("/api/inexistant/")
        self.assertEqual(api.status_code, 404)
        self.assertEqual(api.json(), {"detail": "Ressource introuvable."})
        page = self.client.get("/page-qui-n-existe-pas/")
        self.assertEqual(page.status_code, 404)
        self.assertContains(page, "Gestionnaire de Congés", status_code=404)
        self.assertNotContains(page, "Traceback", status_code=404)

    @override_settings(DEBUG=False)
    def test_pas_d_interface_navigable_en_production(self):
        from rest_framework.settings import api_settings
        self.assertNotIn("BrowsableAPIRenderer", str(api_settings.DEFAULT_RENDERER_CLASSES))


class ExportCsvTests(TestCase):
    def test_neutralisation_des_formules(self):
        for dangereux in ("=1+1", "+237600000000", "-2+3", "@SUM(A1)", "\tx", "=cmd|' /C calc'!A0"):
            self.assertEqual(neutraliser_formule_csv(dangereux), "'" + dangereux)
        for sur in ("Dupont", "", "Production", 12, 2.5, None):
            self.assertEqual(neutraliser_formule_csv(sur), sur)


class AuditEtAnnulationTests(BaseV2):
    def test_annulation_est_journalisee(self):
        from conges.models import DemandeConge
        from conges.tests.test_evolutions_v4 import ouvre
        from datetime import timedelta

        type_ = annuel()
        emp = employe("e2", sexe="M", departement=self.prod)
        synchroniser_soldes(emp, AN)
        debut = timezone.localdate() + timedelta(days=ouvre(10))
        d = DemandeConge.objects.create(utilisateur=emp, type_conge=type_, date_debut=debut, date_fin=debut)
        self.client.force_authenticate(user=emp)
        self.assertEqual(self.client.post(f"/api/demandes/{d.pk}/annuler/").status_code, 200)
        self.assertTrue(JournalAudit.objects.filter(
            action="Annulation demande de congé", entite_concernee=f"DemandeConge#{d.pk}").exists())

    def test_changement_de_parametres_est_journalise(self):
        admin = creer("adm2", RoleUtilisateur.ADMINISTRATEUR)
        self.client.force_authenticate(user=admin)
        actuel = self.client.get("/api/parametres-systeme/").data
        r = self.client.put("/api/parametres-systeme/", {"delai_minimum_jours": actuel["delai_minimum_jours"] + 1}, format="json")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertTrue(JournalAudit.objects.filter(action="Paramètres système modifiés").exists())


class SauvegardeTests(TransactionTestCase):
    def test_sauvegarde_puis_restauration_verifiee(self):
        racine = tempfile.mkdtemp(prefix="sauv_")
        media = tempfile.mkdtemp(prefix="media_")
        self.addCleanup(shutil.rmtree, racine, True)
        self.addCleanup(shutil.rmtree, media, True)
        (Path(media) / "justificatif.pdf").write_bytes(b"%PDF-1.4 test")
        creer("sauve", RoleUtilisateur.EMPLOYE, sexe="M")
        with override_settings(MEDIA_ROOT=media):
            sortie = StringIO()
            call_command("sauvegarder", dossier=racine, stdout=sortie)
        dossier = next(Path(racine).iterdir())
        manifeste = json.loads((dossier / "MANIFEST.json").read_text())
        self.assertEqual(set(manifeste["fichiers"]), {"base.sqlite3", "justificatifs.tar.gz"})
        verif = StringIO()
        call_command("verifier_sauvegarde", str(dossier), stdout=verif)
        self.assertIn("restauration possible", verif.getvalue())
        self.assertIn("accounts_utilisateur : 1 ligne", verif.getvalue())

    def test_une_sauvegarde_alteree_est_detectee(self):
        racine = tempfile.mkdtemp(prefix="sauv_")
        self.addCleanup(shutil.rmtree, racine, True)
        with override_settings(MEDIA_ROOT=tempfile.mkdtemp()):
            call_command("sauvegarder", dossier=racine, stdout=StringIO())
        dossier = next(Path(racine).iterdir())
        with open(dossier / "base.sqlite3", "ab") as f:
            f.write(b"alteration")
        from django.core.management.base import CommandError
        with self.assertRaises(CommandError):
            call_command("verifier_sauvegarde", str(dossier), stdout=StringIO())

    def test_rotation_des_sauvegardes(self):
        racine = tempfile.mkdtemp(prefix="sauv_")
        self.addCleanup(shutil.rmtree, racine, True)
        import time
        with override_settings(MEDIA_ROOT=tempfile.mkdtemp()):
            for _ in range(3):
                call_command("sauvegarder", dossier=racine, garder=2, stdout=StringIO())
                time.sleep(1.1)
        self.assertEqual(len(list(Path(racine).iterdir())), 2)


class ContactsAideTests(APITestCase):
    def test_reserve_aux_connectes(self):
        self.assertEqual(self.client.get("/api/aide/contacts/").status_code, 401)

    def test_renvoie_administrateurs_et_rh_actifs_seulement(self):
        admin = creer("adm", RoleUtilisateur.ADMINISTRATEUR, email="adm@delifood.test")
        creer("rh1", RoleUtilisateur.RH)
        inactif = creer("rh2", RoleUtilisateur.RH)
        inactif.actif = False
        inactif.save()
        emp = creer("emp", RoleUtilisateur.EMPLOYE, sexe="M")
        self.client.force_authenticate(user=emp)
        donnees = self.client.get("/api/aide/contacts/").json()
        self.assertEqual([c["email"] for c in donnees["support_technique"]], [admin.email])
        self.assertEqual(len(donnees["rh"]), 1)
        self.assertEqual(set(donnees["rh"][0]), {"nom", "email", "telephone"})
