/**
 * Texte de la politique de confidentialité, en français et en anglais.
 * À FAIRE VALIDER par le service juridique / RH de Delifood Agro-Industry avant mise en production :
 * il décrit ce que fait l'application, pas des engagements juridiques propres à l'entreprise.
 * Ne pas y inscrire d'adresse, de nom de DPO ni de durée légale tant qu'ils ne sont pas fournis par Delifood.
 */
export const DATE_MISE_A_JOUR = { fr: '16 décembre 2026', en: '16 December 2026' }

export const SECTIONS = [
  {
    titre: { fr: 'Qui est responsable de vos données', en: 'Who is responsible for your data' },
    paragraphes: [
      {
        fr: 'Delifood Agro-Industry, votre employeur, est responsable du traitement des données du Gestionnaire de congés.',
        en: 'Delifood Agro-Industry, your employer, is the controller of the data processed in the Leave Manager.',
      },
    ],
  },
  {
    titre: { fr: 'Données enregistrées', en: 'Data we record' },
    liste: [
      { fr: 'Identité et compte : nom, prénom, nom d’utilisateur, e-mail, téléphone, matricule, rôle, département, date d’entrée à l’usine, statut actif.', en: 'Identity and account: name, username, email, phone, staff number, role, department, hire date, active status.' },
      { fr: 'Informations qui fixent vos droits : sexe et, pour les femmes, la situation du dernier enfant (le droit annuel passe de 18 à 21 jours si l’enfant a 6 ans ou moins).', en: 'Information that sets your entitlement: sex and, for women, the situation of the last child (annual entitlement goes from 18 to 21 days if the child is 6 or younger).' },
      { fr: 'Vos congés : demandes, dates, motifs, justificatifs déposés, décisions de validation et commentaires, soldes et cumuls.', en: 'Your leave: requests, dates, reasons, uploaded supporting documents, approval decisions and comments, balances and carry-overs.' },
      { fr: 'Notifications envoyées dans l’application.', en: 'Notifications sent inside the application.' },
      { fr: 'Journal d’audit : actions importantes (connexions, créations, annulations, changements de paramètres ou de mot de passe) et, pour les connexions échouées, l’adresse IP.', en: 'Audit log: important actions (sign-ins, creations, cancellations, changes of settings or password) and, for failed sign-ins, the IP address.' },
    ],
  },
  {
    titre: { fr: 'Pourquoi ces données', en: 'Why we use them' },
    liste: [
      { fr: 'Gérer les demandes de congé et calculer les soldes.', en: 'Manage leave requests and compute balances.' },
      { fr: 'Faire circuler chaque demande jusqu’à la décision.', en: 'Route each request through to a decision.' },
      { fr: 'Garder une trace des actions et protéger l’application contre les abus.', en: 'Keep a record of actions and protect the application against abuse.' },
    ],
    paragraphes: [
      {
        fr: 'Base juridique : la relation de travail et l’intérêt légitime de l’entreprise à organiser les absences. Les données ne servent ni à la publicité, ni au profilage, ni à la revente. L’application n’utilise aucun outil de mesure d’audience tiers.',
        en: 'Legal basis: the employment relationship and the company’s legitimate interest in organising absences. The data is not used for advertising, profiling or resale. The application uses no third-party analytics.',
      },
    ],
  },
  {
    titre: { fr: 'Qui voit quoi', en: 'Who sees what' },
    liste: [
      { fr: 'Vous voyez vos propres données.', en: 'You see your own data.' },
      { fr: 'Votre chef de département voit les demandes de son équipe ; la Direction Générale et la RH voient les demandes qu’elles doivent valider.', en: 'Your department head sees the requests of their team; the General Management and HR see the requests they must approve.' },
      { fr: 'Les justificatifs ne sont ouverts qu’aux deux niveaux de validation concernés par la demande.', en: 'Supporting documents are only opened by the two approval levels involved in the request.' },
      { fr: 'L’administrateur gère les comptes. Le serveur applique ces droits à chaque requête.', en: 'The administrator manages accounts. The server applies these rights on every request.' },
    ],
  },
  {
    titre: { fr: 'Cookies et stockage dans le navigateur', en: 'Cookies and browser storage' },
    liste: [
      { fr: 'gc_refresh : maintient votre session. Inaccessible aux scripts (HttpOnly), valable 7 jours au plus.', en: 'gc_refresh: keeps your session. Not readable by scripts (HttpOnly), valid for 7 days at most.' },
      { fr: 'gc_csrf : protège vos actions contre les requêtes envoyées à votre insu.', en: 'gc_csrf: protects your actions against requests sent without your knowledge.' },
      { fr: 'gc_langue (stockage local) : mémorise le choix français ou anglais. Ce n’est pas une donnée personnelle.', en: 'gc_langue (local storage): remembers French or English. It is not personal data.' },
    ],
    paragraphes: [
      {
        fr: 'Ces éléments sont nécessaires au fonctionnement. Il n’y a aucun cookie publicitaire ni de suivi, donc pas de bandeau de consentement.',
        en: 'These items are needed for the service to work. There are no advertising or tracking cookies, so no consent banner.',
      },
    ],
  },
  {
    titre: { fr: 'Comment elles sont protégées', en: 'How it is protected' },
    liste: [
      { fr: 'Connexion chiffrée (HTTPS).', en: 'Encrypted connection (HTTPS).' },
      { fr: 'Mots de passe stockés sous forme chiffrée, jamais en clair.', en: 'Passwords stored hashed, never in clear text.' },
      { fr: 'Après 5 connexions échouées, blocage de 15 minutes.', en: 'After 5 failed sign-ins, a 15-minute lock.' },
      { fr: 'Droits contrôlés côté serveur selon le rôle.', en: 'Rights enforced on the server according to role.' },
      { fr: 'Journal d’audit et sauvegardes régulières.', en: 'Audit log and regular backups.' },
    ],
  },
  {
    titre: { fr: 'Combien de temps', en: 'How long we keep it' },
    paragraphes: [
      {
        fr: 'Une session dure 7 jours au plus. Les données du compte et des congés sont conservées tant que le compte existe, et effacées quand l’administrateur supprime le compte. Les durées de conservation légales applicables aux dossiers du personnel sont fixées par Delifood Agro-Industry.',
        en: 'A session lasts 7 days at most. Account and leave data are kept while the account exists, and erased when the administrator deletes the account. The legal retention periods that apply to personnel records are set by Delifood Agro-Industry.',
      },
    ],
  },
  {
    titre: { fr: 'Vos droits', en: 'Your rights' },
    paragraphes: [
      {
        fr: 'Vous pouvez demander à accéder à vos données, à les faire corriger ou supprimer, à vous opposer à leur traitement ou à le faire limiter. Adressez-vous à l’administrateur de l’application ou à la RH. Ces droits s’appuient sur la loi camerounaise n° 2024/017 du 23 décembre 2024 relative à la protection des données à caractère personnel, en vigueur depuis le 23 juin 2026. Si la réponse ne vous satisfait pas, vous pouvez saisir l’autorité de protection des données compétente.',
        en: 'You may ask to access your data, have it corrected or erased, object to its processing or have it restricted. Contact the application administrator or HR. These rights rest on Cameroonian Law No. 2024/017 of 23 December 2024 on personal data protection, in force since 23 June 2026. If the answer does not satisfy you, you may refer the matter to the competent data protection authority.',
      },
    ],
  },
]
