import { Link } from 'react-router-dom'
import LangueSwitch from '../components/LangueSwitch'
import { useI18n } from '../i18n/I18nContext'
import Logo from '../components/Logo'

/** Page 403 : même présentation que la page 404 (logo, langue, retour à l'accueil). */
export default function ForbiddenPage() {
  const { t } = useI18n()
  return (
    <main className="page-connexion" role="main">
      <div className="page-connexion__langue"><LangueSwitch variante="clair" /></div>
      <div className="carte carte--connexion page--erreur">
        <div className="entete__marque entete__marque--centree">
          <Logo />
          <span>{t('Gestionnaire de Congés')}</span>
        </div>
        <p className="page--erreur__code" aria-hidden="true">403</p>
        <h1>{t('403 — Accès refusé')}</h1>
        <p>{t("Votre rôle ne permet pas d'accéder à cette page.")}</p>
        <div className="actions">
          <Link className="bouton bouton--primaire" to="/">{t('Retour au tableau de bord')}</Link>
        </div>
      </div>
    </main>
  )
}
