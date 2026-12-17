# Frontend — Gestionnaire de Congés (React)

Interface React 19 (Vite) de l'application, branchée sur l'API Django
(`../gestionnaire_conges`). Authentification JWT (jeton d'accès en mémoire, rafraîchissement par cookie HttpOnly), routes protégées par rôle.

## Démarrage

```bash
# 1. Backend (autre terminal) : voir ../gestionnaire_conges/README.md
#    python manage.py migrate && python manage.py seed_demo && python manage.py runserver

# 2. Frontend
npm install
npm run dev          # http://localhost:5173
```

Le serveur de développement relaie `/api` et `/media` vers
`http://127.0.0.1:8000`. Pour viser un autre backend :
`VITE_API_PROXY_TARGET=http://hote:8000 npm run dev`.

Comptes de démonstration (mot de passe `Conges#2026`) : `e.employe`,
`j.manager`, `p.directeur`, `r.rh`, `a.admin`.

## Aide, confidentialité et accessibilité

- `/aide` (connecté) : guides, questions fréquentes et contacts selon le rôle. Le contenu est dans `src/pages/aide/contenuAide.js`
  (français et anglais côte à côte). Les contacts viennent de `GET /api/aide/contacts/`. Le bouton « Copier les informations pour
  l'assistance » n'inclut ni mot de passe ni jeton.
- `/aide-connexion` (public) : que faire quand la connexion échoue.
- `/confidentialite` (public) : politique de confidentialité, texte dans `src/pages/confidentialite/contenu.js`.
  À faire valider par le service juridique de Delifood avant la mise en production.
- Le logo passe par `src/components/Logo.jsx`, qui porte le texte alternatif traduit ; les icônes seules ont un `aria-label`.

## Authentification et sécurité

- **Jeton d'accès** (15 min) : conservé uniquement **en mémoire** (`src/api/client.js`). Rien n'est écrit dans
  `localStorage`/`sessionStorage` (les anciennes clés `gc_access_token` / `gc_refresh_token` sont purgées au chargement).
- **Jeton de rafraîchissement** : cookie `gc_refresh`, `HttpOnly`, posé par l'API et invisible du JavaScript.
  Au chargement de la page, l'application appelle `POST /api/auth/token/refresh/` (silencieux) pour restaurer la session.
- **CSRF** : le cookie lisible `gc_csrf` est renvoyé dans l'en-tête `X-CSRF-Token` pour le rafraîchissement et la
  déconnexion (`POST /api/auth/logout/`).
- **En-têtes de sécurité** : `public/_headers` (Netlify) définit Content-Security-Policy, HSTS, X-Frame-Options,
  Referrer-Policy, Permissions-Policy, etc. `npm run preview` applique les mêmes en-têtes (`vite.config.js`) ;
  `npm run dev` n'en pose pas (le rechargement à chaud serait bloqué).
- **Aucun secret dans le frontend** : tout ce qui est préfixé `VITE_` est **public** (embarqué dans le bundle) —
  n'y mettre ni clé, ni mot de passe, ni jeton. Le build n'utilise aucune sourcemap et `npm run build` exécute
  ensuite `scripts/verifier-secrets.mjs`, qui analyse `dist/` et fait échouer le build si une clé ou un secret y apparaît.
- **Titres et descriptions** : `src/utils/useMetaPage.js` pose `document.title` et la méta description de chaque écran
  (FR/EN). L'application étant privée, toutes les pages sont en `noindex` (`robots.txt` : `Disallow: /`).

## Écrans par rôle (RBAC)

| Rôle | Routes |
| --- | --- |
| Tous | `/` (tableau de bord), `/notifications` (un clic ouvre la demande concernée), `/demandes/:id` (détail d'une demande ; le Manager et le Directeur y décident), `/mon-compte` |
| Employé | `/mes-demandes` |
| Manager | `/validations/manager`, `/equipe`, `/absences` (collaborateurs en congé : coordonnées, départ, retour) |
| Directeur | `/validations/direction` |
| RH | `/rh/dashboard` (effectifs, éligibles au congé annuel et congés pris par département), `/rh/demandes-en-attente`, `/rh/employes-sans-conge-annuel`, `/rh/alertes-solde` (listes ouvertes depuis les cartes du tableau de bord), `/rh/types-conge`, `/rh/jours-feries`, `/rh/export` (CSV, demandes validées uniquement) |
| Administrateur | `/admin/utilisateurs` (création avec date d'entrée pour les employés, modification complète, suppression, tri de l'annuaire par nom, rôle ou département), `/admin/departements` (chef, directeur superviseur, suppression), `/admin/types-conge` (délai minimum et seuil d'alerte par type de congé), `/admin/parametres` (valeurs par défaut) |

`RequireAuth` masque les écrans non autorisés (redirection vers
`/acces-refuse`), mais **la sécurité réelle est côté API** : chaque endpoint
Django vérifie le rôle, le frontend ne fait que refléter ces règles.

## Charte graphique

Couleurs relevées sur le logo « Belles Tomates » : rouge tomate, vert feuille et blanc.
Elles sont définies une seule fois, en variables CSS, en tête de `src/styles/index.css`.
Les teintes exactes du logo (`--rouge-logo`, `--vert-logo`) servent aux aplats décoratifs
(liseré sous l'en-tête, pastille de notifications) ; le texte et les boutons utilisent des
variantes un peu plus foncées (`--rouge`, `--vert`) pour un contraste ≥ 4,5:1 avec le blanc.

## Scripts

- `npm run lint` — oxlint
- `npm run build` — build de production dans `dist/` (suivi du contrôle anti-secrets `postbuild`)
- `npm run verifier-secrets` — relance seule le contrôle anti-secrets sur `dist/`
- Test de bout en bout : `e2e/parcours_complet.py` (Playwright Python +
  Chromium). Lancer backend (base seedée) et `npm run dev`, puis
  `python3 e2e/parcours_complet.py`. Parcourt les 5 rôles, le circuit à deux
  niveaux, les refus RBAC, la modification de comptes par l'admin, les congés
  réservés à un sexe, le directeur multi-départements, l'ouverture du
  justificatif par le Manager et la Direction, le téléphone, la suppression d'un employé et d'un département, la liste des absences du Manager, le changement de mot de passe
  la date d'entrée et le droit au congé annuel, les notifications qui ouvrent la demande, le tri de l'annuaire, les indicateurs par département et l'export CSV limité aux congés validés et les seuils par type configurés par l'Admin (dont le champ « solde restant de congé annuel » à la création d'un compte).

## Production

`npm run build`, servir `dist/` avec Nginx, proxy `/api` et `/media` vers
Django (même origine → pas de CORS). Voir la section « Mise en production »
du README backend.
