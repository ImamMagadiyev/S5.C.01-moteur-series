# Moteur de recherche et de recommandation de séries TV

SAÉ S5.C.01 — BUT Informatique, parcours AGED — IUT Paul Sabatier

Moteur de recherche par mots-clés et moteur de recommandation de séries TV,
construits à partir des sous-titres de 128 séries par des méthodes de fouille de texte
(nettoyage, TF-IDF, similarité cosinus).

## Équipe

- **Groupe 7**, statut : **alternants**
- Imam Magadiyev
- Kenny Hilaire

## Prérequis

- Python 3.11
- [uv](https://docs.astral.sh/uv/) (gestion de l'environnement et des dépendances)
- Le chemin du projet ne doit pas contenir d'accent

```powershell
uv sync
```

## Préparation des données (une seule fois, dans cet ordre)

Décompresser l'archive des sous-titres fournie sur Moodle dans `data/sous-titres/`, puis :

```powershell
uv run scripts/preparation/extraction.py          # extrait les .zip de chaque série
uv run scripts/preparation/nettoyage.py           # .srt -> data/corpus_propre (un fichier par série et par langue)
uv run scripts/preparation/create_base.py         # crée data/db/series.db (ATTENTION : vide toutes les tables, comptes compris)
uv run scripts/preparation/indexation/main.py     # calcule le TF-IDF et remplit l'index
```

## Lancer l'application

```powershell
uv run scripts/applications.py
```

Sans compte : recherche par mots-clés (en français ou en anglais), séries similaires, liste de toutes les séries
avec leur note moyenne. Avec un compte : noter une série (1 à 5, 0 pour supprimer
la note), recevoir des recommandations selon ses notes, changer son mot de passe ou
supprimer son compte et ses notes (menu « Mon compte »). Échap revient en arrière.

## Tests et évaluation

```powershell
uv run pytest -q tests                              # tests unitaires
uv run scripts/evaluation/evaluer_recherche.py      # 20 requêtes en français + 20 en anglais : top 1, top 3, temps
uv run scripts/evaluation/evaluer_recommandation.py # 20 paires de séries proches : top 1, top 5
```

## Organisation du code

```
scripts/preparation/   extraction, nettoyage, création de la base, indexation
scripts/evaluation/    mesure de la pertinence des deux moteurs
scripts/applications.py   l'application (menu en ligne de commande)
src/moteur_series/
    config.py          tous les chemins du projet
    donnees/           connexion à la base, comptes utilisateurs
    traitement/        lecture des sous-titres, nettoyage du texte
    moteurs/           moteur de recherche, moteur de recommandation
    interface/         écrans du terminal
modele_relationnel.sql schéma SQLite (Mot, Serie, apparait, utilisateur, Noter)
tests/                 tests unitaires (pytest)
```
