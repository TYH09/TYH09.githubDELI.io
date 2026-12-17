import re

from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from .models import ANCIENNETE_MIN_ANNEES, ROLES_AVEC_CONGES, Departement, RoleUtilisateur, Sexe, Utilisateur

MATRICULE_MIN, MATRICULE_MAX = 8, 16


class MatriculeField(serializers.CharField):
    """Matricule : lettres MAJUSCULES et chiffres uniquement, au moins un
    chiffre, de 8 à 16 caractères. La saisie est mise en majuscules
    automatiquement. Un matricule antérieur à cette règle reste accepté tant
    qu'il n'est pas modifié (les anciens comptes ne sont pas bloqués)."""

    def __init__(self, **kwargs):
        kwargs.setdefault("max_length", None)
        super().__init__(**kwargs)

    def to_internal_value(self, data):
        valeur = super().to_internal_value(data).strip().upper()
        instance = getattr(self.parent, "instance", None)
        if instance is not None and valeur == (instance.matricule or "").upper():
            return instance.matricule  # inchangé : on conserve la valeur existante
        if not (MATRICULE_MIN <= len(valeur) <= MATRICULE_MAX):
            raise serializers.ValidationError(
                f"Le matricule doit contenir entre {MATRICULE_MIN} et {MATRICULE_MAX} caractères."
            )
        if not re.fullmatch(r"[A-Z0-9]+", valeur):
            raise serializers.ValidationError(
                "Le matricule ne peut contenir que des lettres (A-Z) et des chiffres, sans espace ni symbole."
            )
        if not re.search(r"\d", valeur):
            raise serializers.ValidationError("Le matricule doit contenir au moins un chiffre.")
        return valeur


class DepartementSerializer(serializers.ModelSerializer):
    responsable_nom = serializers.CharField(source="responsable.get_full_name", read_only=True, default="")
    directeur_nom = serializers.CharField(source="directeur.get_full_name", read_only=True, default="")

    class Meta:
        model = Departement
        fields = ["id", "nom", "responsable", "responsable_nom", "directeur", "directeur_nom"]

    def validate_responsable(self, value):
        if value is not None and value.role != RoleUtilisateur.MANAGER:
            raise serializers.ValidationError("Le responsable d'un département doit avoir le rôle Manager.")
        return value

    def validate_directeur(self, value):
        if value is not None and value.role != RoleUtilisateur.DIRECTEUR:
            raise serializers.ValidationError(
                "Le directeur superviseur doit avoir le rôle Direction Générale."
            )
        return value


class UtilisateurSerializer(serializers.ModelSerializer):
    """Lecture d'un compte (annuaire, profil, détail de demande)."""

    departement_nom = serializers.CharField(source="departement.nom", read_only=True, default="")
    role_affiche = serializers.CharField(source="get_role_display", read_only=True)
    sexe_affiche = serializers.CharField(source="get_sexe_display", read_only=True, default="")
    departements_supervises = serializers.SerializerMethodField()
    anciennete_annees = serializers.SerializerMethodField()
    eligible_conge_annuel = serializers.SerializerMethodField()
    droit_conge_annuel = serializers.SerializerMethodField()

    class Meta:
        model = Utilisateur
        fields = [
            "id", "username", "first_name", "last_name", "email", "telephone", "matricule",
            "sexe", "sexe_affiche", "role", "role_affiche", "fonction_direction",
            "departement", "departement_nom", "departements_supervises",
            "date_embauche", "anciennete_annees", "eligible_conge_annuel", "droit_conge_annuel",
            "a_enfant", "age_dernier_enfant", "actif", "is_active",
        ]
        read_only_fields = fields

    def get_anciennete_annees(self, obj):
        return obj.anciennete_annees()

    def get_eligible_conge_annuel(self, obj):
        return obj.est_eligible_conge_annuel()

    def get_droit_conge_annuel(self, obj):
        """Jours de congé annuel par an (18 ou 21), seulement pour un employé éligible."""
        if obj.role not in ROLES_AVEC_CONGES or not obj.est_eligible_conge_annuel():
            return None
        return obj.droit_conge_annuel()

    def get_departements_supervises(self, obj):
        if obj.role != RoleUtilisateur.DIRECTEUR:
            return []
        return [{"id": d.id, "nom": d.nom} for d in obj.departements_supervises.all()]


class _UtilisateurEcritureBase(serializers.ModelSerializer):
    """Règles communes à la création et à la modification d'un compte."""

    departements_supervises = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Departement.objects.all(), required=False,
        help_text="Départements supervisés (uniquement pour le rôle Direction Générale).",
    )
    matricule = MatriculeField(
        validators=[UniqueValidator(
            queryset=Utilisateur.objects.all(), lookup="iexact",
            message="Un utilisateur avec ce matricule existe déjà.",
        )],
    )

    def validate_telephone(self, value):
        """Chiffres uniquement (espaces admis comme séparateurs, « + » initial
        facultatif) ; entre 9 et 13 caractères significatifs, le « + » comptant
        pour un : « +237 674 847 765 » = 13. Un ancien numéro non modifié reste accepté."""
        valeur = re.sub(r"\s+", " ", (value or "").strip())
        if self.instance is not None and valeur == (self.instance.telephone or "").strip():
            return valeur
        if not valeur:
            return ""
        if not re.fullmatch(r"\+?[0-9]+(?: [0-9]+)*", valeur):
            raise serializers.ValidationError(
                "Le numéro de téléphone ne peut contenir que des chiffres (espaces autorisés, « + » initial facultatif)."
            )
        taille = len(valeur.replace(" ", ""))  # le « + » compte pour un
        if not 9 <= taille <= 13:
            raise serializers.ValidationError(
                "Le numéro de téléphone doit comporter entre 9 et 13 chiffres (le « + » compte pour un)."
            )
        return valeur

    def validate_date_embauche(self, value):
        if value and value > timezone.localdate():
            raise serializers.ValidationError("La date d'entrée à l'usine ne peut pas être dans le futur.")
        return value

    def validate(self, attrs):
        role = attrs.get("role", getattr(self.instance, "role", RoleUtilisateur.EMPLOYE))
        # Un employé (comme un chef de département, un RH ou un directeur, qui posent
        # eux aussi des congés) doit avoir une date d'entrée à l'usine : elle fixe son
        # ancienneté, donc son droit au congé annuel. Exigée à la création et dès
        # qu'on touche au rôle ou à la date (les comptes anciens sans date ne
        # bloquent pas les modifications sans rapport).
        if role in ROLES_AVEC_CONGES:
            date = attrs["date_embauche"] if "date_embauche" in attrs else getattr(self.instance, "date_embauche", None)
            if not date and (self.instance is None or "role" in attrs or "date_embauche" in attrs):
                raise serializers.ValidationError(
                    {"date_embauche": "La date d'entrée à l'usine est obligatoire pour ce rôle."}
                )
        self._valider_enfant(attrs, role)
        fonction = attrs.get("fonction_direction", getattr(self.instance, "fonction_direction", None))
        if role == RoleUtilisateur.DIRECTEUR:
            if not fonction:
                raise serializers.ValidationError(
                    {"fonction_direction": "La fonction de direction est obligatoire pour ce rôle."}
                )
        else:
            attrs["fonction_direction"] = None
            if attrs.get("departements_supervises"):
                raise serializers.ValidationError(
                    {"departements_supervises": "Seul un membre de la Direction Générale supervise des départements."}
                )
        return attrs

    def _valider_enfant(self, attrs, role):
        """Employée : indiquer si elle a un enfant et, si oui, l'âge du dernier
        (années). Ces informations fixent son droit (18 ou 21 jours de congé
        annuel). Exigées à la création et dès qu'on touche au rôle, au sexe ou à
        ces champs ; sans objet pour les autres comptes (valeurs effacées)."""
        sexe = attrs.get("sexe", getattr(self.instance, "sexe", None))
        if role not in ROLES_AVEC_CONGES or sexe != Sexe.FEMININ:
            attrs["a_enfant"] = None
            attrs["age_dernier_enfant"] = None
            return
        touche = any(c in attrs for c in ("a_enfant", "age_dernier_enfant", "role", "sexe"))
        a_enfant = attrs["a_enfant"] if "a_enfant" in attrs else getattr(self.instance, "a_enfant", None)
        if a_enfant is None:
            if self.instance is None or touche:
                raise serializers.ValidationError(
                    {"a_enfant": "Précisez si l'employée a un enfant (oui ou non)."}
                )
            return  # ancien compte non renseigné : une modification sans rapport reste possible
        if not a_enfant:
            attrs["a_enfant"] = False
            attrs["age_dernier_enfant"] = None
            return
        age = attrs["age_dernier_enfant"] if "age_dernier_enfant" in attrs else getattr(self.instance, "age_dernier_enfant", None)
        if age is None:
            raise serializers.ValidationError(
                {"age_dernier_enfant": "Indiquez l'âge du dernier enfant (en années, 0 s'il a moins d'un an)."}
            )
        attrs["a_enfant"] = True

    @staticmethod
    def _affecter_departements(utilisateur, departements):
        """Remplace l'ensemble des départements supervisés par `departements`
        (un département n'a qu'un directeur : il est réaffecté si besoin)."""
        ids = [d.id for d in departements]
        utilisateur.departements_supervises.exclude(id__in=ids).update(directeur=None)
        Departement.objects.filter(id__in=ids).update(directeur=utilisateur)


class UtilisateurCreateSerializer(_UtilisateurEcritureBase):
    """Réservé à l'Administrateur — CDC §6.5 "créer, modifier et désactiver
    des comptes utilisateurs"."""

    password = serializers.CharField(write_only=True, validators=[validate_password])
    sexe = serializers.ChoiceField(choices=Sexe.choices)  # obligatoire à la création
    cumul_conge_annuel = serializers.FloatField(
        write_only=True, required=False, allow_null=True, min_value=0,
        help_text=(
            "Facultatif : jours de congé annuel cumulés des années précédentes, qui s'ajoutent au droit de "
            "l'année en cours (ex. 18 + 36 = 54). Employé éligible depuis au moins 1 an. "
            "Plafond : droit annuel × 2 ans au plus."
        ),
    )

    class Meta:
        model = Utilisateur
        fields = [
            "id", "username", "password", "first_name", "last_name", "email", "telephone", "matricule",
            "sexe", "role", "fonction_direction", "departement", "departements_supervises",
            "date_embauche", "a_enfant", "age_dernier_enfant", "cumul_conge_annuel",
        ]

    def validate(self, attrs):
        attrs = super().validate(attrs)
        solde = attrs.get("cumul_conge_annuel")
        if solde is None:
            attrs.pop("cumul_conge_annuel", None)
            return attrs
        # Un compte provisoire (non enregistré) sert à appliquer les mêmes règles
        # d'ancienneté et de droit (18 / 21 jours) que pour le compte définitif.
        candidat = Utilisateur(
            role=attrs.get("role", RoleUtilisateur.EMPLOYE), sexe=attrs.get("sexe"),
            date_embauche=attrs.get("date_embauche"), a_enfant=attrs.get("a_enfant"),
            age_dernier_enfant=attrs.get("age_dernier_enfant"),
        )
        if candidat.role not in ROLES_AVEC_CONGES or not candidat.est_eligible_conge_annuel():
            raise serializers.ValidationError({
                "cumul_conge_annuel": (
                    "Le cumul de congé annuel ne peut être saisi que pour un employé ayant au moins "
                    f"{ANCIENNETE_MIN_ANNEES} an d'ancienneté à l'usine."
                )
            })
        from conges.droits import ANNEES_CUMUL_MAX, plafond_cumul_initial

        plafond = plafond_cumul_initial(candidat)
        if solde > plafond:
            raise serializers.ValidationError({
                "cumul_conge_annuel": (
                    f"Le cumul ne peut pas dépasser {plafond:g} jours ({candidat.droit_conge_annuel()} jours par an sur "
                    f"{ANNEES_CUMUL_MAX - 1} ans au plus, dans la limite de l'ancienneté). Avec les "
                    f"{candidat.droit_conge_annuel()} jours de l'année en cours, le total est limité à "
                    f"{candidat.droit_conge_annuel() * ANNEES_CUMUL_MAX} jours."
                )
            })
        return attrs

    def create(self, validated_data):
        validated_data.pop("cumul_conge_annuel", None)  # appliqué par la vue, une fois le compte créé
        password = validated_data.pop("password")
        departements = validated_data.pop("departements_supervises", [])
        user = Utilisateur(**validated_data)
        user.set_password(password)
        user.save()
        self._affecter_departements(user, departements)
        return user


class UtilisateurUpdateSerializer(_UtilisateurEcritureBase):
    """Modification d'un compte par l'Administrateur : nom, prénom,
    identifiant, e-mail, matricule, sexe, rôle, département, statut et —
    optionnellement — nouveau mot de passe."""

    password = serializers.CharField(write_only=True, required=False, validators=[])

    class Meta:
        model = Utilisateur
        fields = [
            "id", "username", "password", "first_name", "last_name", "email", "telephone", "matricule",
            "sexe", "role", "fonction_direction", "departement", "departements_supervises",
            "date_embauche", "a_enfant", "age_dernier_enfant", "actif",
        ]
        extra_kwargs = {"sexe": {"allow_null": False, "required": False}}

    def validate_password(self, value):
        validate_password(value, self.instance)
        return value

    def validate(self, attrs):
        attrs = super().validate(attrs)
        instance = self.instance
        if instance.role == RoleUtilisateur.ADMINISTRATEUR and instance.actif:
            perd_le_role = attrs.get("role", instance.role) != RoleUtilisateur.ADMINISTRATEUR
            desactive = attrs.get("actif", instance.actif) is False
            if (perd_le_role or desactive) and not Utilisateur.objects.filter(
                role=RoleUtilisateur.ADMINISTRATEUR, actif=True
            ).exclude(pk=instance.pk).exists():
                raise serializers.ValidationError(
                    "Impossible : il doit toujours rester au moins un administrateur actif."
                )
        return attrs

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        departements = validated_data.pop("departements_supervises", None)
        ancien_role = instance.role

        for champ, valeur in validated_data.items():
            setattr(instance, champ, valeur)
        if "actif" in validated_data:
            instance.is_active = validated_data["actif"]
        if password:
            instance.set_password(password)
        instance.save()

        # Cohérence des rattachements quand le rôle change
        if ancien_role != instance.role:
            if ancien_role == RoleUtilisateur.MANAGER:
                Departement.objects.filter(responsable=instance).update(responsable=None)
            if ancien_role == RoleUtilisateur.DIRECTEUR:
                instance.departements_supervises.update(directeur=None)
        if departements is not None and instance.role == RoleUtilisateur.DIRECTEUR:
            self._affecter_departements(instance, departements)
        return instance


class ChangerMonMotDePasseSerializer(serializers.Serializer):
    """Changement de mot de passe par l'utilisateur lui-même."""

    ancien_mot_de_passe = serializers.CharField(write_only=True)
    nouveau_mot_de_passe = serializers.CharField(write_only=True, validators=[validate_password])

    def validate_ancien_mot_de_passe(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Ancien mot de passe incorrect.")
        return value


class DefinirMotDePasseSerializer(serializers.Serializer):
    """Réinitialisation du mot de passe d'un utilisateur par l'Administrateur."""

    nouveau_mot_de_passe = serializers.CharField(write_only=True, validators=[validate_password])
