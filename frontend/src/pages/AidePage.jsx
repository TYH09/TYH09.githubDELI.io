import { useState } from 'react'
import { useLocation } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import RoleBadge from '../components/RoleBadge'
import { useI18n } from '../i18n/I18nContext'
import ListeContacts from './aide/ListeContacts'
import useContactsAide from './aide/useContactsAide'
import { DEMARRAGE, echelleContact, faqPourRole, guidesPourRole } from './aide/contenuAide'

function Faq({ questions, lang }) {
  return questions.map((item) => (
    <details key={item.q.fr}>
      <summary>{item.q[lang]}</summary>
      <p>{item.r[lang]}</p>
    </details>
  ))
}

/** Informations utiles à l'assistance : jamais de jeton, jamais de mot de passe. */
function informationsAssistance({ profil, pathname, langue }) {
  return [
    `Utilisateur : ${profil.username}`,
    `Rôle : ${profil.role}`,
    `Page : ${pathname}`,
    `Langue : ${langue}`,
    `Navigateur : ${navigator.userAgent}`,
    `Date et heure : ${new Date().toLocaleString('fr-FR')}`,
  ].join('\n')
}

async function copier(texte) {
  try {
    await navigator.clipboard.writeText(texte)
    return true
  } catch {
    return false
  }
}

export default function AidePage() {
  const { t, lang } = useI18n()
  const { profil } = useAuth()
  const { pathname } = useLocation()
  const { statut, contacts } = useContactsAide(true)
  const [copie, setCopie] = useState('')

  const infos = informationsAssistance({ profil, pathname, langue: lang })
  const administrateurs = contacts?.support_technique ?? []
  const rh = contacts?.rh ?? []
  const emailAdmin = administrateurs.find((a) => a.email)?.email
  const sujet = encodeURIComponent(t('Assistance — Gestionnaire de congés'))
  const corps = encodeURIComponent(`${t('Décrivez votre problème ici :')}\n\n\n---\n${infos}`)

  async function handleCopier() {
    setCopie((await copier(infos)) ? 'ok' : 'echec')
  }

  return (
    <div className="page-texte">
      <h1>{t('Aide')}</h1>
      <p>
        <RoleBadge role={profil.role} /> {DEMARRAGE[profil.role]?.[lang]}
      </p>

      <h2>{t('Guides pas à pas')}</h2>
      {guidesPourRole(profil.role).map((guide) => (
        <section key={guide.titre.fr}>
          <h3>{guide.titre[lang]}</h3>
          <ol>
            {guide.etapes.map((etape) => <li key={etape.fr}>{etape[lang]}</li>)}
          </ol>
        </section>
      ))}

      <h2>{t('Résoudre un problème')}</h2>
      <Faq questions={faqPourRole(profil.role)} lang={lang} />

      <h2>{t('Besoin d’aide ?')}</h2>
      {echelleContact(profil.role).length > 0 && (
        <>
          <h3>{t('Une question sur vos congés ou sur les règles')}</h3>
          <ul>
            {echelleContact(profil.role).map((ligne) => <li key={ligne.fr}>{ligne[lang]}</li>)}
          </ul>
          {profil.role !== 'ADMINISTRATEUR' && statut === 'ok' && (
            <ListeContacts personnes={rh} vide={t('Aucun contact RH n’est renseigné pour le moment.')} />
          )}
        </>
      )}

      <h3>{t('Un problème technique')}</h3>
      <p>
        {profil.role === 'ADMINISTRATEUR'
          ? t('Vous êtes le premier contact technique. Si vous ne pouvez pas résoudre le problème, suivez la dernière question de la liste ci-dessus.')
          : t('Les problèmes techniques (connexion, affichage, erreur, compte, mot de passe) se règlent avec l’administrateur de l’application.')}
      </p>
      {profil.role !== 'ADMINISTRATEUR' && (
        <>
          {statut === 'chargement' && <p className="texte-discret" role="status">{t('Chargement des contacts…')}</p>}
          {statut === 'erreur' && (
            <p role="alert">{t('Les contacts n’ont pas pu être chargés. Adressez-vous à l’administrateur de l’application.')}</p>
          )}
          {statut === 'ok' && (
            <ListeContacts personnes={administrateurs} vide={t('Aucun administrateur n’a de contact renseigné. Adressez-vous à votre responsable.')} />
          )}
        </>
      )}

      <div className="actions-aide">
        <button type="button" className="bouton" onClick={handleCopier}>
          {t('Copier les informations pour l’assistance')}
        </button>
        {emailAdmin && profil.role !== 'ADMINISTRATEUR' && (
          <a className="bouton bouton--primaire" href={`mailto:${emailAdmin}?subject=${sujet}&body=${corps}`}>
            {t('Écrire à l’administrateur')}
          </a>
        )}
      </div>
      <p className="texte-discret" role="status">
        {copie === 'ok' && t('Informations copiées. Collez-les dans votre message : elles ne contiennent ni mot de passe ni jeton.')}
        {copie === 'echec' && t('La copie a échoué. Sélectionnez et copiez ce texte à la main :')}
      </p>
      {copie === 'echec' && <pre>{infos}</pre>}
    </div>
  )
}
