import { Link } from 'react-router-dom'
import { useI18n } from '../i18n/I18nContext'

/** Pied de page : accès à l'aide et à la politique de confidentialité. */
export default function PiedDePage({ avecAide = true }) {
  const { t } = useI18n()
  return (
    <footer className="pied">
      <span>Delifood Agro-Industry</span>
      <nav aria-label={t('Informations légales et aide')}>
        {avecAide && <Link to="/aide">{t('Aide')}</Link>}
        <Link to="/confidentialite">{t('Politique de confidentialité')}</Link>
      </nav>
    </footer>
  )
}
