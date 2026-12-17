/*
 * Politique de confidentialité (page publique).
 * Le texte vient de ./confidentialite/contenu.js et doit être validé par le service
 * juridique / RH de Delifood Agro-Industry avant la mise en production.
 */
import { Link } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import Logo from '../components/Logo'
import LangueSwitch from '../components/LangueSwitch'
import { useI18n } from '../i18n/I18nContext'
import ListeContacts from './aide/ListeContacts'
import useContactsAide from './aide/useContactsAide'
import { DATE_MISE_A_JOUR, SECTIONS } from './confidentialite/contenu'

export default function ConfidentialitePage() {
  const { t, lang } = useI18n()
  const { profil } = useAuth()
  const { statut, contacts } = useContactsAide(!!profil)

  return (
    <main className="page-texte page-texte--seule">
      <div className="entete__marque">
        <Logo />
        <LangueSwitch />
      </div>
      <h1>{t('Politique de confidentialité')}</h1>
      <p className="texte-discret">{t('Dernière mise à jour : {date}', { date: DATE_MISE_A_JOUR[lang] })}</p>

      {SECTIONS.map((section) => (
        <section key={section.titre.fr}>
          <h2>{section.titre[lang]}</h2>
          {section.liste && <ul>{section.liste.map((l) => <li key={l.fr}>{l[lang]}</li>)}</ul>}
          {section.paragraphes?.map((p) => <p key={p.fr}>{p[lang]}</p>)}
        </section>
      ))}

      <section>
        <h2>{t('Qui contacter')}</h2>
        {statut === 'ok' ? (
          <ListeContacts personnes={contacts.support_technique} vide={t('Adressez-vous à l’administrateur de l’application.')} />
        ) : (
          <p>{t('Adressez-vous à l’administrateur de l’application. Une fois connecté, ses coordonnées s’affichent ici.')}</p>
        )}
      </section>

      <p><Link to={profil ? '/' : '/connexion'}>{profil ? t('Retour au tableau de bord') : t('Retour à la connexion')}</Link></p>
    </main>
  )
}
