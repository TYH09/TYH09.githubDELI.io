import { useI18n } from '../i18n/I18nContext'

/**
 * Détail du report du congé annuel sous un solde : jours reportés des années
 * précédentes, avertissement avant l'expiration (31 décembre) et jours perdus
 * à l'ouverture de l'année. Sans objet pour les autres types de congé.
 */
export default function DetailSolde({ solde }) {
  const { t } = useI18n()
  const reportes = solde.jours_reportes || 0
  const aExpirer = solde.jours_a_expirer || 0
  const expires = solde.jours_expires || 0
  if (!reportes && !aExpirer && !expires) return null
  return (
    <>
      {reportes > 0 && (
        <p className="texte-discret">
          {solde.jours_pris > 0
            ? t('Cette année : {acquis} j + cumul des années précédentes : {n} j = {total} j au total', { acquis: solde.jours_acquis, n: reportes, total: solde.jours_acquis + reportes })
            : t('Cette année : {acquis} j + cumul des années précédentes : {n} j = {total} j disponibles', { acquis: solde.jours_acquis, n: reportes, total: solde.jours_acquis + reportes })}
        </p>
      )}
      {aExpirer > 0 && (
        <p className="alerte alerte--erreur" role="status">
          {t('{n} jour(s) expirent le 31/12/{annee}', { n: aExpirer, annee: solde.annee })}
        </p>
      )}
      {expires > 0 && (
        <p className="texte-discret">{t('{n} jour(s) ont expiré au début de l’année (cumul limité à 3 ans)', { n: expires })}</p>
      )}
    </>
  )
}
