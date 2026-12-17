# Gestionnaire de Congés — Delifood Agro-Industry

Application web de gestion des congés (cahier des charges v1.1, circuit de
validation à deux niveaux : Manager → Direction).

```
gestionnaire_conges/   Backend Django / DRF / JWT   → README.md dedans
frontend/              Frontend React 19 / Vite     → README.md dedans
```

## Spécifications (Spec-Driven Development)
Le projet est documenté selon la méthode Spec Kit : `.specify/memory/constitution.md` (principes), puis `specs/` — un dossier par fonctionnalité (`spec.md` avec exigences numérotées et traçabilité vers les tests, `tasks.md`) et `specs/000-fondations/` (plan, recherche, modèle de données, contrats d'API, démarrage rapide). Index et ordre de lecture : `specs/README.md`.

## Lancer en local

```bash
# Terminal 1 — API
cd gestionnaire_conges
python3 -m venv .venv 
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt     # mysqlclient requiert les en-têtes MySQL ;
                                    # commentez-le dans requirements.txt si vous restez sur SQLite
cp .env.example .env                # puis renseigner DJANGO_SECRET_KEY et mettre DJANGO_DEBUG=1 en local
                                    # (clé : python -c "import secrets; print(secrets.token_urlsafe(64))")

python -c "import secrets; print(secrets.token_urlsafe(64))"
$env:DJANGO_SECRET_KEY="PASTE_YOUR_GENERATED_KEY_HERE"
python manage.py migrate
python manage.py seed_demo
python manage.py runserver          # http://127.0.0.1:8000

# Terminal 2 — interface
cd frontend
npm install
npm run dev                         # http://localhost:5173
```

Connexion avec `e.employe`, `j.manager`, `p.directeur`, `r.rh` ou `a.admin`
(mot de passe `Conges#2026`).

## Vérifications

- Backend : `python manage.py test` (325 tests)
- Frontend : `npm run lint && npm run build`
- Bout en bout : `python3 frontend/e2e/parcours_complet.py` (serveurs lancés)

## Congé annuel : cumul sur 3 ans
Le reliquat d'une année s'ajoute au droit de l'année suivante, sur 3 ans au plus : 18 jours de l'année + 36 jours de cumul = 54 jours, le maximum. À l'ouverture de la 4ᵉ année, ce qui reste de la plus ancienne n'est plus compté. À la création d'un compte, l'administrateur peut saisir le cumul d'un employé présent depuis 1 an ou plus.

## Aide et confidentialité
Le bouton « Aide » ouvre un guide propre au rôle de l'utilisateur, avec les contacts (RH, administrateur) et un résumé à copier pour l'assistance. La politique de confidentialité est publique (`/confidentialite`) ; son texte doit être validé par Delifood.

## Sécurité
Les 15 mesures du document « Mesures de sécurité » sont appliquées : voir `SECURITE.md`
(mise en œuvre, variables d'environnement de production, déploiement, rotation des clés, sauvegardes).
