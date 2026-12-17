import { Link } from 'react-router-dom'
import Logo from '../components/Logo'
import LangueSwitch from '../components/LangueSwitch'
import PiedDePage from '../components/PiedDePage'
import { useI18n } from '../i18n/I18nContext'

/** Aide publique : problèmes de connexion (aucun appel à l'API, l'utilisateur n'est pas identifié). */
export default function AideConnexionPage() {
  const { t } = useI18n()
  return (
    <main className="page-texte page-texte--seule">
      <div className="entete__marque">
        <Logo />
        <LangueSwitch />
      </div>
      <h1>{t('Aide à la connexion')}</h1>
      <h2>{t('Identifiant ou mot de passe refusé')}</h2>
      <ul>
        <li>{t('Vérifiez les majuscules et l’absence d’espace en début ou fin de saisie.')}</li>
        <li>{t('Utilisez le nom d’utilisateur que l’administrateur vous a donné, pas votre adresse e-mail.')}</li>
      </ul>
      <h2>{t('Compte bloqué')}</h2>
      <p>{t('Après 5 tentatives échouées, la connexion est bloquée 15 minutes. Le blocage se lève tout seul : attendez, puis réessayez.')}</p>
      <h2>{t('Mot de passe oublié')}</h2>
      <p>{t('Demandez à l’administrateur de l’application de définir un nouveau mot de passe, puis changez-le dans « Mon compte ».')}</p>
      <h2>{t('Pas de compte ?')}</h2>
      <p>{t('Les comptes sont créés par l’administrateur. Adressez-vous à lui ou au service RH.')}</p>
      <p><Link to="/connexion">{t('Retour à la connexion')}</Link></p>
      <PiedDePage avecAide={false} />
    </main>
  )
}
