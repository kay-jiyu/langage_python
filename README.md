# PyMoney — Projet de contrôle continu Python

PyMoney est une application bancaire pédagogique en console. Elle permet de gérer plusieurs comptes, d'effectuer des dépôts, retraits et transferts, de conserver un historique, de sauvegarder les données et d'analyser les transactions.

> **Périmètre pédagogique :** ce projet est une simulation. Il ne traite pas de vrais paiements et ne doit pas être utilisé pour gérer de l'argent réel.

## Membres du binôme et répartition du travail

Complétez cette section avec les véritables noms et les tâches effectivement réalisées. Ne conservez pas les exemples entre crochets sans les vérifier.

### Membre 1 — [Nom et prénom]
- **Degré d'implication :** [ex. 50 % — à confirmer par le binôme].
- Conception et implémentation de : [modules/fonctionnalités réellement réalisés].
- Tests effectués : [scénarios réellement testés].
- Participation à la relecture et à la compréhension du code de l'autre membre : [préciser].

### Membre 2 — [Nom et prénom]
- **Degré d'implication :** [ex. 50 % — à confirmer par le binôme].
- Conception et implémentation de : [modules/fonctionnalités réellement réalisés].
- Tests effectués : [scénarios réellement testés].
- Participation à la relecture et à la compréhension du code de l'autre membre : [préciser].

**Important :** la répartition ci-dessus est un modèle à compléter. Les deux membres doivent être capables d'expliquer l'ensemble du programme pendant la soutenance.

## Fonctionnalités

- **v0.1 :** compte initial, numéro masqué, dépôt, retrait, frais et reçu.
- **v0.2 :** trois comptes, connexion en boucle, menu persistant et historique.
- **v0.3 :** fonctions métier, transferts, frais de transfert et plafond journalier.
- **v0.4 :** séparation en modules, transactions horodatées et génération de données de test.
- **v0.5 :** exceptions, saisies robustes, sauvegarde JSON, récupération d'un fichier corrompu et export CSV.
- **v1.0 :** nettoyage des données CSV et statistiques avec Pandas.
- **v2.0 :** règles explicables de détection d'opérations atypiques et rapport opérateur.

Les graphiques ont été volontairement exclus conformément à la consigne communiquée par l'enseignant : `graphiques()` et les fichiers PNG ne sont pas nécessaires pour cette remise.

## Prérequis

- Python 3.11 ou supérieur
- [uv](https://docs.astral.sh/uv/)

## Installation

Depuis le dossier `PyMoney` :

```bash
uv sync
```

## Lancement

```bash
uv run main.py
```

Rapport opérateur :

```bash
uv run rapport.py
```

Génération de 20 transactions de démonstration :

```bash
uv run generateur.py
```

Tests automatisés :

```bash
uv run python -m unittest discover -s tests -v
```

## Menu de l'application

| Choix | Action |
|---|---|
| 1 | Consulter le solde |
| 2 | Dépôt |
| 3 | Retrait |
| 4 | Transfert |
| 5 | Historique |
| 6 | Export CSV |
| 8 | Statistiques du compte |
| 0 | Quitter |

## Règles métier principales

- Dépôt minimum : 100 FCFA.
- Solde maximum : 2 000 000 FCFA.
- Plafond journalier des sorties : 1 000 000 FCFA (montant hors frais).
- Frais de transfert : 1 % du montant, arrondi à l'entier inférieur.
- Frais de retrait : 50 FCFA jusqu'à 5 000 ; 150 FCFA jusqu'à 20 000 ; 400 FCFA jusqu'à 100 000 ; 1 000 FCFA jusqu'à 500 000. Au-delà, le retrait est refusé.

Les paramètres de détection de fraude sont centralisés dans `config.py`. Les seuils fournis dans ce projet sont des paramètres de démonstration et doivent être confrontés aux valeurs exactes enseignées si elles figurent dans un autre support de cours.

## Organisation des fichiers

```text
PyMoney/
├── config.py          # Constantes et seuils
├── donnees.py         # Comptes initiaux
├── operations.py      # Dépôts, retraits, transferts et historique
├── stockage.py        # JSON et CSV
├── generateur.py      # Transactions de démonstration
├── analyse.py         # Nettoyage et statistiques Pandas
├── fraude.py          # Règles de détection
├── rapport.py         # Rapport opérateur
├── main.py            # Menu et point d'entrée
├── tests/
│   └── test_operations.py
├── pyproject.toml
└── README.md
```

## Fichiers générés à l'exécution

- `comptes.json` : sauvegarde des comptes et historiques.
- `comptes.json.bak` : copie de secours si le fichier JSON est corrompu.
- `transactions.csv` : export des transactions.
- `rapport/alertes.csv` : transactions signalées par les règles de détection.

Ces fichiers de données locales ne doivent pas être ajoutés au dossier de remise. Le fichier `uv.lock`, lui, doit être conservé.

## Limites connues

- Les comptes et opérations sont fictifs.
- Les règles de fraude sont heuristiques : une alerte indique une opération à examiner, pas une fraude prouvée.
- Les seuils de détection sont configurables et doivent être validés avec le cahier de cours complet.
- L'application ne comporte pas de système de mot de passe ou d'authentification sécurisée : la connexion se fait par numéro de compte pour l'exercice.
