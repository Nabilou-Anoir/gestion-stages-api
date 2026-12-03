# API Gestion des Stages

Mini-projet **Cloud Computing, Microservices & API**. Cette API REST gère les stages des étudiants d'une école d'ingénieurs. Elle utilise **FastAPI** et **SQLite**, s'exécute dans **Docker** et est configurée pour un déploiement sur **Render**.

| Livrable | Où le trouver |
|---|---|
| Code source | [Application](app/), [tests](tests/) et collection [Postman](postman/gestion-stages.postman_collection.json) |
| Dockerfile | [`Dockerfile`](Dockerfile) |
| URL publique de l'API | À renseigner après le déploiement Render |
| Documentation des endpoints | section [Endpoints](#endpoints) ci-dessous |
| Captures d'écran | [Démonstration locale](docs/captures/). Captures Render à ajouter après le déploiement. |

---

## 1. Architecture

```
gestion-stages-api/
├── app/
│   ├── main.py        # Application FastAPI : routes / endpoints REST
│   ├── schemas.py     # Schémas Pydantic : validation des entrées et format JSON des sorties
│   ├── models.py      # Modèle ORM SQLAlchemy : table "stages"
│   ├── crud.py        # Accès aux données : Create / Read / Update / Delete
│   └── database.py    # Connexion à la base SQLite
├── tests/test_api.py  # Tests automatisés (pytest)
├── postman/           # Collection Postman prête à l'emploi
├── docs/captures/     # Captures d'écran
├── Dockerfile         # Construction de l'image Docker
├── render.yaml        # Blueprint Render (optionnel)
└── requirements.txt   # Dépendances Python
```

Le client (navigateur, Postman ou Swagger) envoie des requêtes HTTP/JSON à l'API. FastAPI valide les données avec Pydantic, puis SQLAlchemy les lit ou les écrit dans le fichier SQLite `data/stages.db`. Les tables sont créées automatiquement au démarrage.

Comme le décrit le cours, l'API respecte les règles **REST** :
- chaque ressource a une URI unique (`/stages/{id}`) ;
- les opérations CRUD passent par les méthodes HTTP `POST`, `GET`, `PUT` et `DELETE` ;
- les réponses sont au format **JSON** ;
- la spécification **OpenAPI** est générée automatiquement (`/openapi.json`, affichée par Swagger sur `/docs`).

## 2. Modèle de données : un stage

| Champ | Type | Contraintes |
|---|---|---|
| `id` | entier | généré automatiquement |
| `nom_etudiant` | texte | obligatoire, 1 à 100 caractères |
| `entreprise` | texte | obligatoire, 1 à 100 caractères |
| `intitule` | texte | obligatoire, 1 à 200 caractères |
| `date_debut` | date `AAAA-MM-JJ` | obligatoire |
| `date_fin` | date `AAAA-MM-JJ` | obligatoire, ≥ `date_debut` |

## Endpoints

En local, l'URL de base est `http://localhost:18080` avec Docker et `http://localhost:8000` avec Uvicorn. Sur Render, utilisez l'URL HTTPS affichée dans le tableau de bord.

| Méthode | URI | Description | Codes de retour |
|---|---|---|---|
| `GET` | `/` | Message d'accueil et liens utiles | 200 |
| `GET` | `/health` | Vérifie que le service est en vie (utilisé par Render) | 200 |
| `GET` | `/stages` | Liste paginée. Paramètres facultatifs `entreprise` (filtre partiel), `skip` (0 par défaut), `limit` (100 par défaut, 1 à 1 000) | 200, 422 |
| `GET` | `/stages/{id}` | Renvoie un stage | 200, **404**, 422 |
| `POST` | `/stages` | Crée un stage | **201**, 422 |
| `PUT` | `/stages/{id}` | Modifie un stage (remplacement complet) | 200, **404**, 422 |
| `DELETE` | `/stages/{id}` | Supprime un stage | 200, **404**, 422 |

Les codes d'erreur ont le sens suivant :
- **404 Not Found** : le stage demandé n'existe pas. Réponse : `{"detail": "Stage avec l'id 999 introuvable"}`
- **422 Unprocessable Entity** : les données sont invalides (champ manquant, date mal formée, date de fin avant la date de début).

### Exemples avec Uvicorn en local

```bash
# Créer un stage
curl -X POST http://localhost:8000/stages \
  -H "Content-Type: application/json" \
  -d '{"nom_etudiant":"Etudiant A","entreprise":"Entreprise Alpha","intitule":"Développement backend","date_debut":"2026-02-01","date_fin":"2026-07-31"}'
# -> 201 {"nom_etudiant":"Etudiant A", ..., "id":1}

# Lister les stages
curl http://localhost:8000/stages

# Filtrer par entreprise
curl "http://localhost:8000/stages?entreprise=alpha"

# Consulter un stage
curl http://localhost:8000/stages/1

# Modifier un stage
curl -X PUT http://localhost:8000/stages/1 \
  -H "Content-Type: application/json" \
  -d '{"nom_etudiant":"Etudiant A","entreprise":"Entreprise Alpha","intitule":"Développement backend et Cloud","date_debut":"2026-02-01","date_fin":"2026-07-31"}'

# Supprimer un stage
curl -X DELETE http://localhost:8000/stages/1
# -> 200 {"detail":"Stage 1 supprimé avec succès"}

# Stage inexistant
curl -i http://localhost:8000/stages/999
# -> 404 {"detail":"Stage avec l'id 999 introuvable"}
```

---

## 3. Lancer l'API en local avec Python 3.12

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m uvicorn app.main:app --reload
```

Swagger est alors disponible sur http://localhost:8000/docs.

## 4. Tester l'API (Partie 2)

- **Swagger**. Ouvrir `/docs`, déplier un endpoint, cliquer sur **Try it out** puis **Execute**.
- **Postman**. Importer la [collection](postman/gestion-stages.postman_collection.json) et régler `baseUrl` sur l'adresse du service, sans barre oblique finale. Lancer **Run collection** dans l'ordre. Le scénario crée un stage fictif, vérifie sa présence, le modifie, le supprime et confirme le `404` sur le même identifiant. Il vérifie aussi un `422` pour des dates invalides.
- **Tests automatisés**. Lancer `.venv/bin/python -m pytest -v`.

La même collection s'exécute en ligne de commande avec Newman. Utiliser l'URL Render comme `baseUrl` pour la vérification à distance.

```bash
npx --yes newman@6.2.2 run postman/gestion-stages.postman_collection.json \
  --env-var baseUrl=http://127.0.0.1:18080
```

Le 3 décembre 2026, les 11 tests pytest et les 13 assertions de la collection Postman exécutée avec Newman sur le conteneur local ont réussi.

## 5. Conteneurisation avec Docker (Partie 3)

```bash
# 1. Construire l'image
docker build -t gestion-stages-api .

# 2. Lancer un conteneur
docker run --rm -d --name stages-api -p 127.0.0.1:18080:8000 gestion-stages-api

# 3. Vérifier que l'API répond dans le conteneur
curl -fsS http://127.0.0.1:18080/health   # {"status":"ok"}
docker ps --filter name=stages-api
docker logs stages-api

# 4. Ouvrir la documentation Swagger
open http://localhost:18080/docs
```

Choix faits dans le [Dockerfile](Dockerfile) :
- image de base légère `python:3.12-slim` ;
- dépendances copiées avant le code, ce qui garde le cache Docker de `pip install` tant que `requirements.txt` ne change pas ;
- exécution avec un utilisateur **non-root** (sécurité) ;
- port lu dans la variable d'environnement `PORT`, que Render injecte au démarrage (8000 par défaut).

## 6. Déploiement sur Render (Partie 4)

1. **Publier le code sur GitHub.** Créer un dépôt vide `gestion-stages-api`, puis envoyer la branche `main` depuis le dossier du projet. Si le dépôt est privé, prévoir un accès pour l'évaluateur.
   ```bash
   git remote add origin https://github.com/<utilisateur>/gestion-stages-api.git
   git push -u origin main
   ```
2. **Créer un compte** sur https://render.com, de préférence avec **Sign in with GitHub**.
3. Dans le tableau de bord, cliquer sur **New + → Web Service** puis **connecter le dépôt GitHub** `gestion-stages-api`.
4. Configurer le service avec le nom `gestion-stages-api-fastapi` ou un autre nom disponible, la branche `main`, le runtime **Docker**, le plan **Free** et le chemin de vérification `/health`.
5. Cliquer sur **Deploy Web Service** et attendre l'état **Live**.
6. Copier l'adresse HTTPS affichée par Render dans le tableau des livrables en haut de ce fichier.
7. Ouvrir `/docs` et `/health` sur cette adresse, puis exécuter la collection Postman avec cette même URL de base. Conserver une capture du déploiement **Live** et une du test à distance.

> Autre méthode : **New + → Blueprint** avec le fichier [`render.yaml`](render.yaml) crée le même service automatiquement.

Sur le plan gratuit, une requête peut prendre environ une minute après une mise en veille. Le stockage est éphémère et les données SQLite peuvent être perdues lors d'un redémarrage, d'un redéploiement ou d'une mise en veille. [Documentation Render](https://render.com/docs/free)

Les routes de démonstration sont publiques sur Render. Utiliser des données fictives pour tous les essais.

---

## 7. Captures d'écran

| # | Contenu |
|---|---|
| 1 | [Swagger : vue d'ensemble des endpoints](docs/captures/01_swagger_docs.png) |
| 2 | [POST /stages : création, réponse 201](docs/captures/02_post_creation_stage.png) |
| 3 | [GET /stages : liste des stages](docs/captures/03_get_liste_stages.png) |
| 4 | [PUT /stages/2 : modification](docs/captures/04_put_modification_stage.png) |
| 5 | [DELETE /stages/1 : suppression](docs/captures/05_delete_suppression_stage.png) |
| 6 | [GET /stages/999 : stage inexistant, réponse 404](docs/captures/06_get_stage_inexistant_404.png) |
| 7 | [GET /stages dans le navigateur](docs/captures/07_navigateur_get_stages.png) |

Ces captures illustrent la démonstration locale. Pour le rendu, ajouter une capture du tableau de bord Render avec l'état **Live** et l'URL publique, puis une capture du test de l'API sur cette URL.

## 8. Lien avec le cours

| Notion du cours | Mise en œuvre dans le projet |
|---|---|
| API REST (URI unique, CRUD HTTP, JSON) | endpoints `/stages` et `/stages/{id}` |
| Spécification OpenAPI | générée par FastAPI, affichée par Swagger UI sur `/docs` |
| Docker : Dockerfile → image → conteneur | `docker build` puis `docker run` |
| Cloud public, modèle **PaaS** | Le service Render est configuré pour construire et héberger le conteneur |
| Déploiement continu | Avec le dépôt GitHub connecté et le déploiement automatique activé, chaque modification de `main` déclenche un déploiement Render |
| Supervision | endpoint `/health` (health check) et logs Uvicorn |
