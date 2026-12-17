import { useI18n } from '../i18n/I18nContext'

/** Logo de l'entreprise, avec son texte alternatif traduit (mesure d'accessibilité). */
export default function Logo() {
  const { t } = useI18n()
  return (
    <span className="entete__logo">
      <img src="/logo-belles-tomates.png" alt={t('Logo Belles Tomates — Delifood Agro-Industry')} />
    </span>
  )
}
