import { useI18n } from '../../i18n/I18nContext'

/** Affiche une liste de personnes à contacter (nom, e-mail, téléphone). */
export default function ListeContacts({ personnes, vide }) {
  const { t } = useI18n()
  if (!personnes?.length) return <p className="texte-discret">{vide}</p>
  return (
    <ul className="contact-liste">
      {personnes.map((p, i) => (
        <li key={`${p.email || p.nom}-${i}`}>
          <strong>{p.nom}</strong>
          {p.email && (
            <div>
              {t('E-mail :')} <a href={`mailto:${p.email}`}>{p.email}</a>
            </div>
          )}
          {p.telephone && (
            <div>
              {t('Téléphone :')} <a href={`tel:${p.telephone.replace(/\s/g, '')}`}>{p.telephone}</a>
            </div>
          )}
        </li>
      ))}
    </ul>
  )
}
