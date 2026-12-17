# Sécurité : mise en œuvre des 15 mesures

| # | Mesure | Où / comment |
|---|--------|--------------|
| 1 | Paramètres sensibles hors du code | `config/settings.py` : `DJANGO_SECRET_KEY` obligatoire (`os.environ[...]`, erreur claire sinon, clé faible refusée), `DEBUG` désactivé par défaut, `ALLOWED_HOSTS` depuis `DJANGO_ALLOWED_HOSTS` (pas de `*`). Les 3 lignes codées en dur ont disparu. `.env` est ignoré par Git ; `.env.example` ne contient que des modèles vides. |
| 2 | Clés non visibles (GitHub, site, frontend) | Aucune clé d'API tierce n'existait dans le code ni l'historique ; seule la `SECRET_KEY` de développement l'était. Frontend : aucune variable `VITE_*` secrète, pas de sourcemap, script `postbuild` `scripts/verifier-secrets.mjs` qui fait échouer la compilation si un motif de clé apparaît dans `dist/`. |
| 3 | Dépendances à jour | Django 6.1.4, DRF 3.18.2, PyJWT 2.15.0 ; `npm audit fix` (0 vulnérabilité). Les deux `requirements.txt` sont alignés (le fichier racine, en UTF-16, est réécrit en UTF-8). |
| 4 | Limite de tentatives de connexion | `django-axes` : 5 échecs (compte + IP) → blocage 15 min, réponse `429` JSON + `Retry-After`. `/admin/` est exclu du verrouillage (liste blanche), comme demandé ; il est protégé par la mesure 10. |
| 5 | HTTPS | Actif dès que `DEBUG` est désactivé : redirection, HSTS 1 an, cookies `Secure`, `SECURE_PROXY_SSL_HEADER` (PythonAnywhere). |
| 6 | Concurrence des validations | `valider_niveau` verrouille la demande (`select_for_update`) puis la relit avant toute vérification ; le solde est lu sous verrou. Test : une demande déjà traitée ne peut pas être revalidée. |
| 7 | `actif` ⇄ `is_active` | `Utilisateur.save()` aligne `is_active` sur `actif` ; `is_active` retiré du formulaire de l'admin ; migration `accounts/0006` alignant l'existant (jamais plus permissif). |
| 8 | Jetons hors `localStorage` | Jeton d'accès 15 min en mémoire ; jeton de rafraîchissement dans un cookie `HttpOnly` + `Secure` + `SameSite=Strict`, rotation et liste noire, CSRF par double soumission signée (HMAC). Déconnexion et changement de mot de passe invalident les jetons. |
| 9 | En-têtes de sécurité | Frontend : `public/_headers` (CSP, HSTS, nosniff, frame-ancestors none, Referrer-Policy, Permissions-Policy, COOP) ; backend : middleware `EnTetesSecuriteMiddleware` (CSP `default-src 'none'`, `no-store` sur l'API). |
| 10 | `/admin/` et API navigable | Interface navigable DRF uniquement en développement ; `/admin/` fermé en production (404) sauf si `DJANGO_ADMIN_ENABLED=1` **et** IP dans `DJANGO_ADMIN_ALLOWED_IPS`; chemin changeable via `DJANGO_ADMIN_URL`. |
| 11 | Page 404 | Frontend : page de marque bilingue ; backend : JSON pour `/api/`, page HTML sans trace technique ailleurs (+ 500). |
| 12 | Journal d'audit complet | Ajoutés : connexions réussies/échouées, verrouillages, annulations, changement de mot de passe, paramètres système, types de congé, jours fériés (en plus de l'existant). |
| 13 | Injection de formule CSV | `neutraliser_formule_csv` préfixe d'une apostrophe tout texte commençant par `= + - @` (ou tabulation / retour chariot). |
| 14 | Sauvegardes testées | `python manage.py sauvegarder` (base + justificatifs + empreintes SHA-256, rotation) et `python manage.py verifier_sauvegarde` (restauration dans un dossier temporaire, `integrity_check`). À planifier chaque nuit et à copier hors du serveur. |
| 15 | Métas SEO | `index.html` + titre et description par page et par langue ; `noindex` (outil interne). |

## Variables d'environnement de production
`DJANGO_SECRET_KEY` (obligatoire), `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS` (et `CSRF_TRUSTED_ORIGINS`), `DJANGO_TRUSTED_PROXY_COUNT=1`, `DJANGO_DEBUG=0` (défaut), puis les `DB_*` / `EMAIL_*` existants. Détail : `gestionnaire_conges/.env.example`.

## À faire par vous (hors code)
- **Faire tourner les secrets** : tout secret qui a pu figurer sur GitHub (l'ancienne clé de développement, mots de passe de base ou de messagerie) est à considérer comme public même après suppression, car l'historique Git le conserve. Générez une nouvelle `DJANGO_SECRET_KEY` pour la production.
- Le dépôt GitHub n'a pas été modifié : appliquez cette livraison vous-même (copie des fichiers puis commit).
- Planifier `sauvegarder` (tâche planifiée PythonAnywhere) et tester la restauration MySQL sur une base vide.
- Si le frontend n'est pas sur Netlify, reporter les valeurs de `public/_headers` chez votre hébergeur.
