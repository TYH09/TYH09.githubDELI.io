/**
 * Titre et description de chaque écran (mesure n° 15) : met à jour
 * `document.title` et `<meta name="description">` à chaque changement de route
 * ou de langue. Les textes français servent de clés de traduction (cf. i18n).
 */
import { useEffect } from 'react'
import { matchPath, useLocation } from 'react-router-dom'
import { useI18n } from '../i18n/I18nContext'

const NOM_APPLICATION = 'Gestionnaire de Congés'

const DESCRIPTION_PAR_DEFAUT =
  'Gestion des congés de Delifood Agro-Industry : demandes, validations, soldes et suivi RH.'

// [motif de route, titre, description] — le premier motif qui correspond l'emporte.
const PAGES = [
  ['/connexion', 'Connexion', 'Connectez-vous au gestionnaire de congés de Delifood Agro-Industry.'],
  ['/', 'Tableau de bord', 'Vos soldes de congés, vos dernières demandes et vos tâches à traiter.'],
  ['/notifications', 'Notifications', 'Les notifications sur vos demandes de congé et les décisions de validation.'],
  ['/mon-compte', 'Mon compte', 'Vos informations personnelles, votre ancienneté et le changement de mot de passe.'],
  ['/demandes/:id', 'Détail de la demande', 'Détail d’une demande de congé : période, justificatif et historique des validations.'],
  ['/mes-demandes', 'Mes demandes', 'Déposez une demande de congé et suivez l’état de vos demandes.'],
  ['/validations/manager', 'Validations — chef de département', 'Demandes de congé de votre équipe à valider ou à refuser.'],
  ['/validations/direction', 'Validations — Direction Générale', 'Demandes de congé en attente de la décision finale de la Direction Générale.'],
  ['/validations/rh', 'Validations — Directeurs', 'Demandes de congé des directeurs en attente de la décision du responsable RH.'],
  ['/equipe', 'Mon équipe', 'Les membres de votre département et leurs soldes de congés.'],
  ['/absences', 'Absences de l’équipe', 'Collaborateurs de votre département en congé : coordonnées, départ et retour.'],
  ['/rh/dashboard', 'Tableau de bord RH', 'Effectifs, éligibles au congé annuel et congés pris par département.'],
  ['/rh/demandes-en-attente', 'Demandes en attente', 'Demandes de congé en cours de validation, avec leur niveau.'],
  ['/rh/employes-sans-conge-annuel', 'Employés sans congé annuel', 'Employés qui n’ont pas encore de solde de congé annuel.'],
  ['/rh/alertes-solde', 'Alertes de solde', 'Employés dont le solde de congé annuel est faible.'],
  ['/rh/types-conge', 'Types de congé', 'Définissez les types de congé, leurs plafonds et leurs règles.'],
  ['/rh/jours-feries', 'Jours fériés', 'Calendrier des jours fériés exclus du décompte des congés.'],
  ['/rh/export', 'Export CSV', 'Exportez les demandes de congé validées au format CSV.'],
  ['/admin/utilisateurs', 'Utilisateurs', 'Créez, modifiez et supprimez les comptes utilisateurs.'],
  ['/admin/departements', 'Départements', 'Gérez les départements, leurs chefs et leurs directeurs superviseurs.'],
  ['/admin/parametres', 'Paramètres', 'Valeurs par défaut du délai minimum et du seuil d’alerte.'],
  ['/admin/types-conge', 'Seuils par type de congé', 'Délai minimum de préavis et seuil d’alerte par type de congé.'],
  ['/aide', 'Aide', 'Guides, réponses aux problèmes courants et contacts de l’assistance, selon votre rôle.'],
  ['/aide-connexion', 'Aide à la connexion', 'Que faire si la connexion échoue ou si le compte est bloqué.'],
  ['/confidentialite', 'Politique de confidentialité', 'Données personnelles traitées par le gestionnaire de congés, finalités, durées et droits.'],
  ['/acces-refuse', 'Accès refusé', 'Votre rôle ne permet pas d’accéder à cette page.'],
]

/** Titre et description (français) de la route ; la page 404 a les siens. */
export function metaDeLaRoute(chemin) {
  const page = PAGES.find(([motif]) => matchPath({ path: motif, end: true }, chemin))
  return page
    ? { titre: page[1], description: page[2] }
    : { titre: 'Page introuvable', description: 'Cette page n’existe pas ou a été déplacée.' }
}

function definirMeta(nom, contenu) {
  let balise = document.head.querySelector(`meta[name="${nom}"]`)
  if (!balise) {
    balise = document.createElement('meta')
    balise.setAttribute('name', nom)
    document.head.appendChild(balise)
  }
  balise.setAttribute('content', contenu)
}

export default function useMetaPage() {
  const { pathname } = useLocation()
  const { t, lang } = useI18n()

  useEffect(() => {
    const { titre, description } = metaDeLaRoute(pathname)
    document.title = `${t(titre)} — ${t(NOM_APPLICATION)}`
    definirMeta('description', t(description) || DESCRIPTION_PAR_DEFAUT)
    // L'application est privée : aucune page ne doit être indexée (404 comprise).
    definirMeta('robots', 'noindex, nofollow')
  }, [pathname, t, lang])
}
