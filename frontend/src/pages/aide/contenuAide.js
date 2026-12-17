/**
 * Contenu de la page d'aide, par rôle. Chaque texte existe en français et en anglais.
 * Les noms de menus reprennent ceux de la barre de navigation (Layout.jsx).
 */

// Questions que tout le monde peut se poser, quel que soit le rôle.
export const FAQ_COMMUNE = [
  {
    q: { fr: 'La connexion est refusée', en: 'Sign-in is refused' },
    r: {
      fr: 'Vérifiez le nom d’utilisateur et le mot de passe (majuscules comprises). Après 5 échecs de suite, le compte est bloqué 15 minutes : attendez, puis réessayez sans relancer la page en boucle. Si cela échoue encore, écrivez à l’administrateur.',
      en: 'Check the username and the password (case matters). After 5 failed attempts in a row the account is locked for 15 minutes: wait, then try again. If it still fails, write to the administrator.',
    },
  },
  {
    q: { fr: 'J’ai oublié mon mot de passe', en: 'I forgot my password' },
    r: {
      fr: 'Il n’y a pas de lien de réinitialisation automatique. Demandez à l’administrateur de définir un nouveau mot de passe, puis changez-le vous-même dans « Mon compte » dès votre première connexion.',
      en: 'There is no automatic reset link. Ask the administrator to set a new password, then change it yourself in “Mon compte” (My account) at your next sign-in.',
    },
  },
  {
    q: { fr: 'On me redemande de me connecter', en: 'I am asked to sign in again' },
    r: {
      fr: 'La session dure 7 jours au plus et prend fin quand vous vous déconnectez ou changez votre mot de passe. Reconnectez-vous : vos données ne sont pas perdues. Un formulaire en cours de saisie, lui, devra être refait.',
      en: 'A session lasts 7 days at most and ends when you sign out or change your password. Sign in again: your data is safe. A form you were filling in will have to be redone.',
    },
  },
  {
    q: { fr: 'Une page affiche « Accès refusé »', en: 'A page says “Access denied”' },
    r: {
      fr: 'Votre rôle ne donne pas accès à cet écran. Utilisez le menu : il ne propose que les pages qui vous concernent. Si vous pensez que votre rôle est faux, signalez-le à l’administrateur.',
      en: 'Your role does not give access to this screen. Use the menu: it only lists the pages that concern you. If you think your role is wrong, tell the administrator.',
    },
  },
  {
    q: { fr: 'Une notification ne m’emmène pas où je veux', en: 'A notification does not take me where I expect' },
    r: {
      fr: 'La demande concernée a peut-être été annulée ou supprimée. Ouvrez le menu Notifications, marquez-la comme lue, puis cherchez la demande dans « Mes demandes » ou « Demandes à valider ».',
      en: 'The request may have been cancelled or deleted. Open Notifications, mark it as read, then look for the request in “Mes demandes” or “Demandes à valider”.',
    },
  },
  {
    q: { fr: 'Le site s’affiche mal ou reste vide', en: 'The site looks broken or stays blank' },
    r: {
      fr: 'Actualisez la page (Ctrl+F5). Essayez un autre navigateur à jour. Si le problème reste, utilisez « Copier les informations pour l’assistance » ci-dessous et envoyez-les à l’administrateur.',
      en: 'Refresh the page (Ctrl+F5). Try another up-to-date browser. If the problem remains, use “Copy support information” below and send it to the administrator.',
    },
  },
]

// Questions liées aux congés (tous les rôles sauf l'administrateur).
export const FAQ_CONGES = [
  {
    q: { fr: 'Je n’ai pas de solde de congé annuel', en: 'I have no annual leave balance' },
    r: {
      fr: 'Le congé annuel s’ouvre après un an d’ancienneté, calculé depuis votre date d’entrée à l’usine. Si cette date n’est pas renseignée, ou si vous avez moins d’un an, le solde reste à zéro. Dans le premier cas, demandez à l’administrateur de la compléter.',
      en: 'Annual leave opens after one year of service, counted from your hire date. If that date is missing, or you have less than a year, the balance stays at zero. In the first case, ask the administrator to fill it in.',
    },
  },
  {
    q: { fr: 'Comment fonctionne le cumul des congés annuels ?', en: 'How does annual leave carry-over work?' },
    r: {
      fr: 'Les jours non pris se reportent d’une année sur l’autre et s’ajoutent au droit de l’année en cours. Exemple : 18 jours cette année et 36 jours de cumul donnent 54 jours, le maximum possible. Le cumul porte sur 3 ans : à la fin de la troisième année, le reliquat de la première est perdu. Les jours les plus anciens sont consommés en premier.',
      en: 'Unused days roll over and are added to the current year’s entitlement. Example: 18 days this year plus 36 days carried over make 54 days, the maximum. Carry-over covers 3 years: at the end of the third year, what is left of the first one is lost. The oldest days are used first.',
    },
  },
  {
    q: { fr: 'Ma demande est refusée : délai minimum', en: 'My request is refused: minimum notice' },
    r: {
      fr: 'Chaque type de congé impose un nombre de jours d’avance entre la demande et le premier jour d’absence. Le délai exact est affiché au moment de choisir le type. Déposez la demande plus tôt, ou parlez-en à votre responsable pour un cas urgent.',
      en: 'Each leave type requires a number of days between the request and the first day of absence. The exact notice is shown when you pick the type. Submit earlier, or talk to your manager if it is urgent.',
    },
  },
  {
    q: { fr: 'Ma demande est refusée : chevauchement ou solde insuffisant', en: 'My request is refused: overlap or insufficient balance' },
    r: {
      fr: 'Soit une autre demande en cours ou validée couvre déjà une de ces dates, soit le nombre de jours ouvrés demandé dépasse votre solde. Les week-ends et jours fériés ne sont pas décomptés. Consultez « Mes demandes » pour voir ce qui est déjà posé.',
      en: 'Either another pending or approved request already covers one of these dates, or the number of working days exceeds your balance. Weekends and public holidays are not counted. Check “Mes demandes” to see what is already booked.',
    },
  },
  {
    q: { fr: 'Je ne vois pas certains types de congé', en: 'Some leave types are missing' },
    r: {
      fr: 'Certains types dépendent de la situation : la maternité n’est proposée qu’aux femmes, la paternité qu’aux hommes. Les autres types sont définis par la RH.',
      en: 'Some types depend on your situation: maternity leave is only offered to women, paternity leave to men. The other types are set by HR.',
    },
  },
  {
    q: { fr: 'Règles du congé de maternité', en: 'Maternity leave rules' },
    r: {
      fr: 'Vous choisissez 1, 2 ou 3 mois, au total 3 mois par an. Indiquez la date de départ : la date de fin et celle de reprise se calculent seules. Une fois les 3 mois pris ou demandés, le congé n’est plus disponible pour l’année.',
      en: 'You choose 1, 2 or 3 months, 3 months in total per year. Enter the start date: the end date and return date are computed for you. Once the 3 months are taken or requested, the leave is no longer available for that year.',
    },
  },
  {
    q: { fr: 'Mon justificatif est refusé', en: 'My supporting document is rejected' },
    r: {
      fr: 'Formats acceptés : PDF, PNG ou JPEG, 5 Mo au maximum. Si le fichier est plus lourd, réduisez-le (scan en basse résolution, export PDF allégé). Seuls les deux niveaux de validation concernés peuvent l’ouvrir.',
      en: 'Accepted formats: PDF, PNG or JPEG, 5 MB maximum. If the file is larger, shrink it (lower scan resolution, lighter PDF export). Only the two approval levels involved can open it.',
    },
  },
  {
    q: { fr: 'Puis-je annuler une demande ?', en: 'Can I cancel a request?' },
    r: {
      fr: 'Oui, depuis « Mes demandes », avec le bouton Annuler, tant que la demande n’est pas terminée. Les jours reviennent sur votre solde.',
      en: 'Yes, from “Mes demandes”, with the Cancel button, as long as the request is not closed. The days go back to your balance.',
    },
  },
]

const CONTACT_ECHELLE = {
  EMPLOYE: [
    { fr: 'Question sur vos congés, un refus, une date : votre chef de département.', en: 'Question about your leave, a refusal, a date: your department head.' },
    { fr: 'Solde ou droits qui paraissent faux : le service RH.', en: 'Balance or entitlement that looks wrong: the HR team.' },
  ],
  MANAGER: [
    { fr: 'Question sur une demande de votre équipe : la Direction Générale pour la décision, la RH pour les règles.', en: 'Question about a team request: the General Management for the decision, HR for the rules.' },
    { fr: 'Solde ou droits d’un collaborateur qui paraissent faux : le service RH.', en: 'A team member’s balance or entitlement looks wrong: the HR team.' },
  ],
  DIRECTEUR: [
    { fr: 'Question sur vos propres congés ou sur une règle : le service RH.', en: 'Question about your own leave or a rule: the HR team.' },
  ],
  RH: [
    { fr: 'Question de règle ou de gestion : la Direction Générale.', en: 'Question about a rule or about management: the General Management.' },
    { fr: 'Création de compte, solde de départ, date d’entrée : l’administrateur.', en: 'Account creation, opening balance, hire date: the administrator.' },
  ],
  ADMINISTRATEUR: [],
}
export const echelleContact = (role) => CONTACT_ECHELLE[role] || []

const GUIDES_EMPLOYE = [
  {
    titre: { fr: 'Poser un congé', en: 'Request leave' },
    etapes: [
      { fr: 'Ouvrez « Mes demandes ».', en: 'Open “Mes demandes”.' },
      { fr: 'Choisissez le type de congé, puis les dates de début et de fin.', en: 'Pick the leave type, then the start and end dates.' },
      { fr: 'Ajoutez un motif et, si le type l’exige, un justificatif (PDF, PNG ou JPEG, 5 Mo max).', en: 'Add a reason and, if the type requires it, a supporting document (PDF, PNG or JPEG, 5 MB max).' },
      { fr: 'Cliquez sur « Soumettre la demande ». Elle part vers votre chef de département, puis vers la Direction.', en: 'Click “Soumettre la demande”. It goes to your department head, then to the Management.' },
    ],
  },
  {
    titre: { fr: 'Suivre une demande', en: 'Follow a request' },
    etapes: [
      { fr: 'Dans « Mes demandes », cliquez sur Détails pour voir chaque validation.', en: 'In “Mes demandes”, click Détails to see each approval.' },
      { fr: 'Chaque décision vous arrive aussi dans « Notifications ».', en: 'Each decision also reaches you in “Notifications”.' },
    ],
  },
  {
    titre: { fr: 'Lire mon solde', en: 'Read my balance' },
    etapes: [
      { fr: 'Le tableau de bord et « Mon compte » affichent le solde du congé annuel.', en: 'The dashboard and “Mon compte” show your annual leave balance.' },
      { fr: 'Si des jours viennent d’années précédentes, le détail indique l’année en cours, le cumul et ce qui expire.', en: 'If days come from earlier years, the breakdown shows the current year, the carry-over and what expires.' },
    ],
  },
]

const GUIDES_VALIDEUR = (circuit) => [
  {
    titre: { fr: 'Traiter une demande', en: 'Process a request' },
    etapes: [
      { fr: 'Ouvrez « Demandes à valider ». Les nouvelles demandes y apparaissent et vous recevez une notification.', en: 'Open “Demandes à valider”. New requests appear there and you get a notification.' },
      { fr: 'Ouvrez la demande : dates, solde, motif et justificatif éventuel.', en: 'Open the request: dates, balance, reason and any supporting document.' },
      { fr: 'Approuvez ou refusez, avec un commentaire pour un refus.', en: 'Approve or reject, with a comment for a rejection.' },
      { fr: circuit.fr, en: circuit.en },
    ],
  },
]

const GUIDES = {
  EMPLOYE: GUIDES_EMPLOYE,
  MANAGER: [
    ...GUIDES_VALIDEUR({
      fr: 'Votre approbation envoie la demande à la Direction Générale, qui prend la décision finale.',
      en: 'Your approval sends the request to the General Management, which takes the final decision.',
    }),
    {
      titre: { fr: 'Consulter l’équipe et les absences', en: 'Check the team and absences' },
      etapes: [
        { fr: '« Mon équipe » liste vos collaborateurs et leurs soldes.', en: '“Mon équipe” lists your team members and their balances.' },
        { fr: '« Absences » montre qui est absent, pour planifier le travail.', en: '“Absences” shows who is away, to plan the work.' },
      ],
    },
    ...GUIDES_EMPLOYE.slice(0, 1),
  ],
  DIRECTEUR: [
    ...GUIDES_VALIDEUR({
      fr: 'Votre décision est finale pour les employés et les chefs de département.',
      en: 'Your decision is final for employees and department heads.',
    }),
    ...GUIDES_EMPLOYE.slice(0, 1),
  ],
  RH: [
    ...GUIDES_VALIDEUR({
      fr: 'Vous prenez la décision finale pour les demandes des directeurs.',
      en: 'You take the final decision on directors’ requests.',
    }),
    {
      titre: { fr: 'Suivre l’activité', en: 'Monitor activity' },
      etapes: [
        { fr: '« Indicateurs RH » donne les demandes en attente, les employés sans congé annuel et les alertes de solde faible.', en: '“Indicateurs RH” shows pending requests, employees without annual leave and low-balance alerts.' },
        { fr: '« Types de congés » et « Jours fériés » définissent les règles de décompte.', en: '“Types de congés” and “Jours fériés” define the counting rules.' },
      ],
    },
    {
      titre: { fr: 'Exporter en CSV', en: 'Export to CSV' },
      etapes: [
        { fr: 'Ouvrez « Export » et choisissez la période.', en: 'Open “Export” and choose the period.' },
        { fr: 'Le fichier ne contient que les demandes validées.', en: 'The file only contains approved requests.' },
      ],
    },
  ],
  ADMINISTRATEUR: [
    {
      titre: { fr: 'Créer un utilisateur', en: 'Create a user' },
      etapes: [
        { fr: 'Ouvrez « Utilisateurs », puis le bouton de création.', en: 'Open “Utilisateurs”, then the create button.' },
        { fr: 'Renseignez identité, rôle, département et date d’entrée à l’usine : sans elle, aucun congé annuel n’est ouvert.', en: 'Fill in identity, role, department and factory hire date: without it, no annual leave is opened.' },
        { fr: 'Pour une personne avec un an d’ancienneté ou plus, le champ « Cumul des années précédentes » permet de saisir ses jours cumulés. Ils s’ajoutent au droit de l’année (18 ou 21 jours) : 18 + 36 = 54, le maximum.', en: 'For someone with one year of service or more, the “Cumul des années précédentes” field takes the days carried over. They are added to the year’s entitlement (18 or 21 days): 18 + 36 = 54, the maximum.' },
        { fr: 'Communiquez le mot de passe initial à la personne par un canal sûr, en main propre de préférence.', en: 'Give the initial password to the person through a safe channel, in person if possible.' },
      ],
    },
    {
      titre: { fr: 'Modifier, désactiver ou supprimer un compte', en: 'Edit, deactivate or delete an account' },
      etapes: [
        { fr: 'Modifiez les champs voulus puis enregistrez. Décocher « actif » bloque la connexion sans effacer l’historique.', en: 'Edit the fields then save. Unticking “actif” blocks sign-in without erasing the history.' },
        { fr: 'La suppression efface le compte et ses données : à réserver aux demandes de suppression et aux erreurs de saisie.', en: 'Deletion erases the account and its data: keep it for deletion requests and data-entry errors.' },
      ],
    },
    {
      titre: { fr: 'Réinitialiser un mot de passe', en: 'Reset a password' },
      etapes: [
        { fr: 'Dans « Utilisateurs », modifiez le compte et saisissez un nouveau mot de passe.', en: 'In “Utilisateurs”, edit the account and enter a new password.' },
        { fr: 'Demandez à la personne de le changer dans « Mon compte » dès sa connexion.', en: 'Ask the person to change it in “Mon compte” at sign-in.' },
      ],
    },
    {
      titre: { fr: 'Compte bloqué après 5 échecs', en: 'Account locked after 5 failures' },
      etapes: [
        { fr: 'Le blocage dure 15 minutes et se lève tout seul. Conseillez d’attendre et de ne pas multiplier les essais.', en: 'The lock lasts 15 minutes and lifts by itself. Advise waiting rather than retrying repeatedly.' },
        { fr: 'Les échecs et blocages apparaissent dans le journal d’audit, avec l’adresse IP.', en: 'Failures and lockouts appear in the audit log, with the IP address.' },
      ],
    },
    {
      titre: { fr: 'Paramètres, départements, types de congés', en: 'Settings, departments, leave types' },
      etapes: [
        { fr: '« Départements » : créez les services et rattachez les chefs.', en: '“Départements”: create the departments and assign heads.' },
        { fr: '« Types de congés » : délai minimum et seuil d’alerte par type.', en: '“Types de congés”: minimum notice and alert threshold per type.' },
        { fr: '« Paramètres » : valeurs générales. Chaque changement est inscrit au journal d’audit.', en: '“Paramètres”: general values. Each change is written to the audit log.' },
      ],
    },
    {
      titre: { fr: 'Sauvegardes (sur le serveur)', en: 'Backups (on the server)' },
      etapes: [
        { fr: 'Lancez « python manage.py sauvegarder » : base de données, fichiers joints et empreintes de contrôle.', en: 'Run “python manage.py sauvegarder”: database, attached files and checksums.' },
        { fr: 'Vérifiez qu’elle se restaure avec « python manage.py verifier_sauvegarde ».', en: 'Check it can be restored with “python manage.py verifier_sauvegarde”.' },
        { fr: 'Copiez les sauvegardes hors du serveur.', en: 'Copy the backups off the server.' },
      ],
    },
  ],
}
export const guidesPourRole = (role) => GUIDES[role] || GUIDES_EMPLOYE

const FAQ_ADMIN = [
  {
    q: { fr: 'Le solde d’un nouvel utilisateur est faux', en: 'A new user’s balance is wrong' },
    r: {
      fr: 'Vérifiez sa date d’entrée, son sexe et, pour les femmes, la présence d’un enfant de 6 ans ou moins (21 jours au lieu de 18). Le cumul saisi à la création ne peut pas dépasser 2 fois le droit annuel, ni l’ancienneté.',
      en: 'Check the hire date, the sex and, for women, whether the last child is 6 or younger (21 days instead of 18). The carry-over entered at creation cannot exceed twice the annual entitlement, nor the length of service.',
    },
  },
  {
    q: { fr: 'Un problème technique que je ne peux pas régler', en: 'A technical problem I cannot fix' },
    r: {
      fr: 'Relevez l’heure, l’action tentée et le message affiché, puis copiez les informations d’assistance. Transmettez-les à l’équipe qui a développé l’application ou à l’hébergeur (tableau de bord PythonAnywhere pour le serveur, Netlify pour le site), selon les accords de votre entreprise. Ne joignez jamais de mot de passe ni de clé.',
      en: 'Note the time, the action you tried and the message shown, then copy the support information. Pass it to the team that built the application or to the host (PythonAnywhere dashboard for the server, Netlify for the site), according to your company’s arrangements. Never attach a password or a key.',
    },
  },
]
export const faqPourRole = (role) => [
  ...(role === 'ADMINISTRATEUR' ? FAQ_ADMIN : FAQ_CONGES),
  ...FAQ_COMMUNE,
]

export const DEMARRAGE = {
  EMPLOYE: { fr: 'Vous déposez vos demandes de congé et suivez leur avancement. Chaque demande passe par votre chef de département, puis par la Direction.', en: 'You submit leave requests and follow their progress. Each request goes through your department head, then the Management.' },
  MANAGER: { fr: 'Vous validez les demandes de votre équipe, consultez les absences et posez vos propres congés. Vos demandes vont directement à la Direction.', en: 'You approve your team’s requests, check absences and submit your own leave. Your own requests go straight to the Management.' },
  DIRECTEUR: { fr: 'Vous prenez la décision finale sur les demandes des employés et des chefs de département. Vos propres demandes sont validées par la RH.', en: 'You take the final decision on employees’ and department heads’ requests. Your own requests are approved by HR.' },
  RH: { fr: 'Vous suivez l’activité des congés, gérez les types de congés et les jours fériés, exportez les données validées et validez les demandes des directeurs. Vos propres demandes vont à la Direction.', en: 'You monitor leave activity, manage leave types and public holidays, export approved data and approve directors’ requests. Your own requests go to the Management.' },
  ADMINISTRATEUR: { fr: 'Vous gérez les comptes, les départements et les paramètres. Vous êtes aussi le premier contact pour tout problème technique.', en: 'You manage accounts, departments and settings. You are also the first contact for any technical problem.' },
}
