import { Link } from 'react-router-dom'
import LangueSwitch from '../components/LangueSwitch'
import { useI18n } from '../i18n/I18nContext'
import Logo from '../components/Logo'

/**
 * Page 404 personnalisée : aux couleurs du logo, bilingue, avec un retour au
 * tableau de bord (ou à la connexion si la session a expiré). Le titre et le
 * `noindex` sont posés par `useMetaPage` (route inconnue).
 */
export default function NotFoundPage() {
  const { t } = useI18n()
  return (
    <main className="page-connexion" role="main">
      <div className="page-connexion__langue"><LangueSwitch variante="clair" /></div>
      <div className="carte carte--connexion page--erreur">
        <div className="entete__marque entete__marque--centree">
          <Logo />
          <span>{t('Gestionnaire de Congés')}</span>
        </div>
        <p className="page--erreur__code" aria-hidden="true">404</p>
        <h1>{t('404 — Page introuvable')}</h1>
        <p>{t('La page que vous cherchez n’existe pas ou a été déplacée. Vérifiez l’adresse ou revenez à l’accueil.')}</p>
        <div className="actions">
          <Link className="bouton bouton--primaire" to="/">{t('Retour au tableau de bord')}</Link>
          <Link className="bouton bouton--discret" to="/connexion">{t('Aller à la connexion')}</Link>
        </div>
      </div>
    </main>
  )
}
