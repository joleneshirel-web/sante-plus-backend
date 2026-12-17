# SANTÉ+ — Backend FastAPI

Backend REST pour le frontend HTML SANTÉ+. Le projet contient une authentification JWT, un profil et les modules antécédents, vaccinations, consultations et traitements.

## Lancer en local

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate
# macOS/Linux :
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Dans `.env`, remplacez impérativement `SECRET_KEY` par une longue clé aléatoire. Puis :

```bash
uvicorn app.main:app --reload
```

Documentation interactive : http://127.0.0.1:8000/docs

SQLite est utilisé par défaut. Pour PostgreSQL, renseignez `DATABASE_URL` dans `.env`.

## Avec Docker

```bash
docker compose up --build
```

## Routes principales

| Méthode | Route | Utilité |
|---|---|---|
| POST | `/api/auth/register` | Créer un compte |
| POST | `/api/auth/login` | Obtenir un jeton JWT |
| GET | `/api/profile` | Lire le profil |
| PUT | `/api/profile` | Mettre à jour le profil |
| GET | `/api/entries?category=history&q=...` | Lister/rechercher |
| POST | `/api/entries` | Créer une entrée |
| GET | `/api/entries/{id}` | Lire une entrée |
| PATCH | `/api/entries/{id}` | Modifier une entrée |
| DELETE | `/api/entries/{id}` | Supprimer une entrée |
| GET | `/api/dashboard` | Statistiques et activités récentes |
| GET | `/health` | Vérifier l'état de l'API |

Catégories : `history`, `vaccines`, `consultations`, `treatments`.

## Exemple de création d'une entrée

```json
{
  "category": "vaccines",
  "title": "Vaccin de démonstration",
  "date": "2026-12-01",
  "next_date": "2027-06-01",
  "notes": "Données fictives uniquement"
}
```

Pour les routes protégées, transmettre l'en-tête :
`Authorization: Bearer <access_token>`.

## Connexion depuis le frontend

Le frontend doit remplacer ses accès `localStorage` par des appels `fetch` vers `http://127.0.0.1:8000`. Le jeton reçu à la connexion doit être transmis dans l'en-tête Authorization. Ne stockez pas de données médicales réelles dans le navigateur sans conception de sécurité adaptée.

## Sécurité et limites

Ce code est une base pédagogique fonctionnelle, pas un dossier médical certifié ni un service prêt à recevoir de vraies données de santé. Avant toute utilisation réelle : audit de sécurité, HTTPS, gestion des secrets, migrations Alembic, sauvegardes chiffrées, journalisation/audit, limitation de débit, politique de conservation, contrôle d'accès renforcé et conformité aux lois applicables sur les données de santé. Ne mettez pas de données réelles dans cette version de démonstration.
