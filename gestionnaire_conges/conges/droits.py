"""
Droits aux congés décomptés du solde.

Congé annuel
    Un employé qui a au moins un an d'ancienneté à l'usine (date d'entrée)
    dispose chaque année d'un solde de congé annuel :
      - 18 jours par défaut ;
      - 21 jours pour une femme dont le dernier enfant a 6 ans ou moins
        (le droit supplémentaire n'existe que si la condition d'un an
        d'ancienneté est remplie).
    Un employé sans ce solde (moins d'un an, ou date d'entrée non renseignée)
    ne peut pas prendre de congé annuel : la règle de solde de
    `DemandeConge.verifier_regles_metier` le refuse.
    Le droit est fixé par ces règles : le plafond du type de congé n'intervient pas.
    Seul le type marqué `est_conge_annuel` suit cette règle.

    Report et cumul (congé annuel uniquement) : le reliquat d'une année s'ajoute
    au solde de l'année suivante, cumulable sur 3 ans (année en cours + 2 années
    précédentes). Les jours sont consommés du plus ancien au plus récent. Quand
    s'ouvre la 4e année, ce qui reste du reliquat de la plus ancienne n'est plus
    pris en compte : il est déduit du solde et conservé dans `jours_expires`.
    À la création d'un compte, l'administrateur peut saisir le cumul d'un
    employé éligible depuis au moins 1 an (il s'ajoute au droit de l'année) (`definir_solde_initial`).

Autres types décomptés du solde (créés par la RH)
    Chaque employé actif auquel le type est ouvert (cf. `reserve_a_sexe`) dispose
    chaque année d'un solde égal au **plafond** du type, sans condition
    d'ancienneté. Un type décompté du solde sans plafond ne donne aucun solde.

Congé de maternité
    Chaque employée active dispose, chaque année, d'un solde de 90 jours (sans
    condition d'ancienneté), à prendre en une seule fois (cf. règles de la demande).

Les soldes sont créés à la demande (création/modification d'un compte,
consultation du profil, soumission d'une demande) et peuvent être
régularisés en masse par `manage.py synchroniser_soldes` (ex. chaque nuit,
pour les employés qui franchissent leur premier anniversaire).
"""
from django.utils import timezone

from accounts.models import ROLES_AVEC_CONGES, Sexe, Utilisateur

from .models import DUREE_MATERNITE_JOURS, STATUTS_VIVANTS, DemandeConge, SoldeConge, TypeConge

STATUTS_ACTIFS = STATUTS_VIVANTS

# Le congé annuel se cumule sur 3 ans : l'année en cours et les 2 précédentes.
ANNEES_CUMUL_MAX = 3


def types_conge_annuel():
    """Le « Congé annuel » légal (règle 18/21 jours)."""
    return TypeConge.objects.filter(decompte_solde=True, est_conge_annuel=True, est_maternite=False)


def types_conge_a_plafond():
    """Autres types décomptés du solde : le droit annuel est leur plafond."""
    return TypeConge.objects.filter(
        decompte_solde=True, est_conge_annuel=False, est_maternite=False, plafond_jours__isnull=False,
    )


def types_conge_maternite():
    return TypeConge.objects.filter(est_maternite=True)


def droit_annuel(type_conge, utilisateur):
    """Jours acquis pour l'année par `utilisateur` sur ce type de congé."""
    if type_conge.est_maternite:
        return float(DUREE_MATERNITE_JOURS)
    if type_conge.est_conge_annuel:
        return float(utilisateur.droit_conge_annuel())
    return float(type_conge.plafond_jours or 0)


def _employe_actif(utilisateur):
    return utilisateur.role in ROLES_AVEC_CONGES and utilisateur.actif


def _types_dus(utilisateur):
    """Types de congé pour lesquels l'employé a droit à un solde annuel."""
    if not _employe_actif(utilisateur):
        return []
    dus = []
    if utilisateur.est_eligible_conge_annuel():
        dus.extend(types_conge_annuel())
    dus.extend(t for t in types_conge_a_plafond() if t.est_ouvert_a(utilisateur))
    if utilisateur.sexe == Sexe.FEMININ:
        dus.extend(types_conge_maternite().filter(decompte_solde=True))
    return dus


def _arrondi(valeur):
    return round(max(valeur, 0.0), 2)


def report_depuis(precedent):
    """Reliquat qui passe de l'année `precedent.annee` à la suivante, sous la forme
    (anciens, récents, expirés) :
      - les jours pris de l'année sont prélevés d'abord sur le reliquat le plus
        ancien (N-2), puis sur celui de N-1, enfin sur le droit de l'année ;
      - ce qui reste de N-2 est perdu (`expirés`) ;
      - ce qui reste de N-1 devient le reliquat le plus ancien de l'année suivante ;
      - ce qui reste du droit de l'année devient le reliquat le plus récent."""
    ancien, recent, acquis = (
        precedent.jours_reportes_anciens, precedent.jours_reportes_recents, precedent.jours_acquis,
    )
    a_prelever = precedent.jours_pris
    pris_ancien = min(ancien, a_prelever)
    a_prelever -= pris_ancien
    pris_recent = min(recent, a_prelever)
    a_prelever -= pris_recent
    return (
        _arrondi(recent - pris_recent),
        _arrondi(acquis - a_prelever),
        _arrondi(ancien - pris_ancien),
    )


def _solde_precedent(solde):
    return SoldeConge.objects.filter(
        utilisateur_id=solde.utilisateur_id, type_conge_id=solde.type_conge_id, annee=solde.annee - 1,
    ).first()


def recalculer_solde(solde):
    """Réaligne un solde de congé annuel sur l'année précédente (report, expiration)
    puis recalcule les jours restants. Sans solde précédent (premier solde du
    compte, éventuellement saisi à la main), le reliquat enregistré est conservé."""
    if solde.type_conge.est_conge_annuel:
        precedent = _solde_precedent(solde)
        if precedent is not None:
            (solde.jours_reportes_anciens, solde.jours_reportes_recents,
             solde.jours_expires) = report_depuis(precedent)
    solde.jours_restants = _arrondi(
        solde.jours_reportes_anciens + solde.jours_reportes_recents + solde.jours_acquis - solde.jours_pris
    )
    solde.save(update_fields=[
        "jours_reportes_anciens", "jours_reportes_recents", "jours_expires", "jours_restants",
    ])
    return solde


def propager_report(solde):
    """Après un changement du solde d'une année (jours pris, droit), répercute le
    report sur les années suivantes déjà créées (ex. demande validée en retard)."""
    annee = solde.annee
    suivants = SoldeConge.objects.filter(
        utilisateur_id=solde.utilisateur_id, type_conge_id=solde.type_conge_id, annee__gt=annee,
    ).select_related("type_conge").order_by("annee")
    for suivant in suivants:
        if suivant.annee != annee + 1:
            break
        recalculer_solde(suivant)
        annee = suivant.annee


def _creer_solde(utilisateur, type_conge, annee):
    """Crée le solde d'une année. Pour le congé annuel, le reliquat de l'année
    précédente est reporté ; les années intermédiaires manquantes (aucune
    consultation pendant plusieurs années) sont créées d'abord, pour que le report
    et l'expiration se fassent année après année. Retourne (solde, créé)."""
    droit = droit_annuel(type_conge, utilisateur)
    if type_conge.est_conge_annuel:
        derniere = SoldeConge.objects.filter(
            utilisateur=utilisateur, type_conge=type_conge, annee__lt=annee,
        ).order_by("-annee").first()
        if derniere is not None:
            for a in range(max(derniere.annee + 1, annee - (ANNEES_CUMUL_MAX - 1)), annee):
                _creer_solde(utilisateur, type_conge, a)
    solde, cree = SoldeConge.objects.get_or_create(
        utilisateur=utilisateur, type_conge=type_conge, annee=annee,
        defaults={"jours_acquis": droit, "jours_pris": 0, "jours_restants": droit},
    )
    if cree and type_conge.est_conge_annuel:
        recalculer_solde(solde)
    return solde, cree


def synchroniser_soldes(utilisateur, annee=None):
    """Crée, s'ils n'existent pas, les soldes annuels dus à un employé actif :
    congé annuel (≥ 1 an d'ancienneté, avec report du reliquat de l'année
    précédente) et congé de maternité (employées).
    Ne modifie jamais un solde existant. Retourne la liste des soldes créés."""
    annee = annee or timezone.localdate().year
    crees = []
    for type_conge in _types_dus(utilisateur):
        solde, cree = _creer_solde(utilisateur, type_conge, annee)
        if cree:
            crees.append(solde)
    return crees


def plafond_cumul_initial(utilisateur):
    """Cumul des années précédentes saisissable à la création d'un compte : le droit
    annuel sur 2 ans au plus (3 ans cumulables moins l'année en cours), sans dépasser
    l'ancienneté. Avec 18 jours par an : 36 jours de cumul, soit 54 jours disponibles
    avec les 18 jours de l'année en cours."""
    annees = utilisateur.anciennete_annees() or 0
    return float(utilisateur.droit_conge_annuel() * min(ANNEES_CUMUL_MAX - 1, annees))


def definir_solde_initial(utilisateur, cumul, annee=None):
    """Reprend le cumul de congé annuel d'un employé éligible, saisi à la création de son
    compte. Le cumul s'ajoute au droit de l'année en cours : 18 jours + 36 jours de cumul
    = 54 jours disponibles. Les 18 premiers jours de cumul sont attribués à l'année
    précédente, le reste à l'année d'avant (qui expirera la première).
    Retourne le solde, ou None si l'employé n'y a pas droit."""
    annee = annee or timezone.localdate().year
    type_conge = types_conge_annuel().first()
    if type_conge is None or not utilisateur.est_eligible_conge_annuel():
        return None
    solde, _ = _creer_solde(utilisateur, type_conge, annee)
    droit = droit_annuel(type_conge, utilisateur)
    cumul = float(cumul)
    solde.jours_acquis = droit
    solde.jours_pris = 0
    solde.jours_reportes_recents = _arrondi(min(cumul, droit))
    solde.jours_reportes_anciens = _arrondi(cumul - min(cumul, droit))
    solde.jours_expires = 0
    solde.jours_restants = _arrondi(droit + cumul)
    solde.save(update_fields=[
        "jours_acquis", "jours_pris", "jours_reportes_anciens", "jours_reportes_recents",
        "jours_expires", "jours_restants",
    ])
    return solde


def _solde_intact(solde):
    """Aucun jour pris et aucune demande en cours ou validée sur l'année."""
    if solde.jours_pris:
        return False
    return not DemandeConge.objects.filter(
        utilisateur=solde.utilisateur, type_conge=solde.type_conge,
        date_debut__year=solde.annee, statut__in=STATUTS_ACTIFS,
    ).exists()


def retirer_soldes_non_dus(utilisateur):
    """Après correction d'un compte (date d'entrée, sexe, rôle…) : supprime les
    soldes (année en cours et suivantes) qui ne sont plus dus, tant qu'ils sont
    intacts. Un solde déjà entamé n'est jamais touché."""
    dus = {t.pk for t in _types_dus(utilisateur)}
    supprimes = 0
    for solde in SoldeConge.objects.filter(
        utilisateur=utilisateur, type_conge__decompte_solde=True,
        annee__gte=timezone.localdate().year,
    ):
        if solde.type_conge_id not in dus and _solde_intact(solde):
            solde.delete()
            supprimes += 1
    return supprimes


def ajuster_soldes_intacts(utilisateur):
    """Après correction des informations de l'employé (ex. enfant de 6 ans ou
    moins -> 21 jours) : réaligne le droit des soldes intacts (année en cours et
    suivantes). Un solde entamé n'est jamais modifié."""
    ajustes = 0
    for solde in SoldeConge.objects.filter(
        utilisateur=utilisateur, type_conge__decompte_solde=True,
        annee__gte=timezone.localdate().year,
    ).select_related("type_conge"):
        droit = droit_annuel(solde.type_conge, utilisateur)
        if solde.jours_acquis != droit and _solde_intact(solde):
            solde.jours_acquis = droit
            solde.save(update_fields=["jours_acquis"])
            recalculer_solde(solde)  # conserve le reliquat reporté
            propager_report(solde)
            ajustes += 1
    return ajustes


def mettre_a_jour_droits(utilisateur):
    """Aligne les soldes sur la situation de l'employé : retire ceux qui ne sont
    plus dus, réajuste ceux qui sont intacts, crée ceux qui sont dus."""
    retirer_soldes_non_dus(utilisateur)
    ajuster_soldes_intacts(utilisateur)
    return synchroniser_soldes(utilisateur)


def propager_type_conge(type_conge):
    """Après création ou modification d'un type de congé : le solde affiché doit
    suivre le plafond défini. Crée les soldes manquants des employés actifs et
    réaligne ceux de CE type qui sont intacts. Ne supprime jamais un solde et ne
    touche jamais un solde entamé. Retourne le nombre de soldes réalignés."""
    annee = timezone.localdate().year
    realignes = 0
    for employe in Utilisateur.objects.filter(role__in=ROLES_AVEC_CONGES, actif=True):
        synchroniser_soldes(employe)
        for solde in SoldeConge.objects.filter(utilisateur=employe, type_conge=type_conge, annee__gte=annee):
            droit = droit_annuel(type_conge, employe)
            if solde.jours_acquis != droit and _solde_intact(solde):
                solde.jours_acquis = droit
                solde.save(update_fields=["jours_acquis"])
                recalculer_solde(solde)
                propager_report(solde)
                realignes += 1
    return realignes


def synchroniser_tous():
    """Régularisation en masse (tâche planifiée). Retourne le nombre de soldes créés."""
    total = 0
    for employe in Utilisateur.objects.filter(role__in=ROLES_AVEC_CONGES, actif=True):
        total += len(synchroniser_soldes(employe))
    return total
