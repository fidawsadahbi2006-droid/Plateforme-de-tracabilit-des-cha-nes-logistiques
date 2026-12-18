# Plateforme de traçabilité des chaînes logistiques (Neo4j)

Projet NoSQL (P31) : traçabilité d'une chaîne logistique automobile avec une base de données orientée graphe.
Un défaut sur un composant ou un fournisseur permet d'identifier les produits touchés et les lots à rappeler.

## Technologies

- **Neo4j** (Community) : base de données orientée graphe, requêtes Cypher
- **Python** : scripts de génération et d'import des données
- **FastAPI** : API REST de traçabilité
- **Streamlit** : interface utilisateur

## Modèle de données

```
(Fournisseur) -[:FOURNIT]-> (Composant) -[:ENTRE_DANS]-> (Produit) -[:FABRIQUE_DANS]-> (Lot)
```

| Nœud | Propriétés |
|---|---|
| Fournisseur | id, nom, pays |
| Composant | id, nom, type |
| Produit | id, nom, modele |
| Lot | id, date_de_fabrication, quantite |

Volumes : 30 fournisseurs, 100 composants, 50 produits, 150 lots (données fictives).

## Structure du projet

```
projet-tracabilite/
├── api/main.py                 # API FastAPI
├── interface/app.py            # Interface Streamlit
├── scripts/
│   ├── generer_donnees.py      # Génération des données fictives (CSV)
│   ├── importer_neo4j.py       # Import des CSV dans Neo4j
│   ├── simulations.py          # Simulations de rappels
│   └── requetes.cypher         # Requêtes Cypher du projet
├── data/                       # Fichiers CSV
└── requirements.txt
```

## Prérequis

- Python 3.10 ou supérieur
- Neo4j Desktop avec une instance locale démarrée (adresse `bolt://127.0.0.1:7687`, utilisateur `neo4j`)

## Installation

```bash
git clone <url-du-depot>
cd projet-tracabilite
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Configuration

Le mot de passe de la base n'est jamais écrit dans le code. L'API le lit dans une variable d'environnement,
à définir dans **chaque** nouveau terminal :

```bash
export NEO4J_PASSWORD='votre_mot_de_passe'
```

## Import des données

Les fichiers CSV sont déjà dans `data/`. Pour les régénérer : `python scripts/generer_donnees.py`.

```bash
python scripts/importer_neo4j.py
```

Le script demande le mot de passe Neo4j au clavier (la saisie est masquée).

## Lancement

Terminal 1 : l'API

```bash
source venv/bin/activate
export NEO4J_PASSWORD='votre_mot_de_passe'
python -m uvicorn api.main:app --reload
```

Terminal 2 : l'interface

```bash
source venv/bin/activate
export NEO4J_PASSWORD='votre_mot_de_passe'
python -m streamlit run interface/app.py
```

- Interface : http://localhost:8501
- Documentation de l'API : http://localhost:8000/docs

## Routes de l'API

| Méthode | Route | Rôle |
|---|---|---|
| GET | `/composants` | lister les composants |
| POST | `/composants` | créer un composant (données validées) |
| PUT | `/composants/{id}` | modifier un composant |
| DELETE | `/composants/{id}` | supprimer un composant |
| GET | `/rappel/{composant_id}` | produits et lots à rappeler pour un composant défectueux |
| GET | `/fournisseur/{fournisseur_id}/impact` | impact d'un fournisseur défaillant |

## Requêtes Cypher

Les requêtes principales (parcours de graphe, recherche de chemin, agrégation) sont dans `scripts/requetes.cypher`.

## Scénario de test

1. Déclarer le composant `C001` (Roue R-01) défectueux.
2. Appeler `GET /rappel/C001` : produits touchés, lots et nombre de véhicules à rappeler.
3. Identifier son fournisseur et mesurer son impact global avec `GET /fournisseur/{id}/impact`.

## Sécurité

- Aucun mot de passe ni secret dans le code (variable d'environnement `NEO4J_PASSWORD`)
- Requêtes Cypher paramétrées (protection contre l'injection)
- Validation des données entrantes (Pydantic) et gestion des erreurs HTTP (404, 409, 422)
- Données entièrement fictives