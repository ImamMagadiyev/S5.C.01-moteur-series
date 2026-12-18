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

## Interface web (IHM)

En ligne, sans installation : **https://moteur-series-tv.streamlit.app**

En local, après la préparation des données, depuis la racine du projet (pour que
`.streamlit/config.toml`, les couleurs du site, soit lu) :

```powershell
uv run --with streamlit streamlit run ihm/streamlit_app.py
```

puis ouvrir http://localhost:8501 (Ctrl + C dans le terminal pour l'arrêter).
Le site offre les mêmes fonctions que le terminal, avec un menu à gauche :

- sans compte : **Rechercher** (mots-clés en français ou en anglais), **Séries proches**
  (les séries dont les dialogues ressemblent à une série choisie), **Toutes les séries**
  (avec la note moyenne, et un filtre par nom) et **Se connecter** (connexion ou création
  de compte) ;
- une fois connecté : un bouton **Noter** sur chaque ligne de résultats ouvre une bulle
  de cinq étoiles, et le menu ajoute **Mes notes** (changer ou retirer ses notes, noter
  une autre série), **Pour moi** (recommandations selon ses notes) et **Mon compte**
  (changer le mot de passe, supprimer le compte et ses notes). Le bouton **Déconnexion**
  est sous le menu.

Le site n'écrit aucune logique : il appelle les mêmes fonctions de `src/` que le terminal
(`rechercher`, `series_similaires`, `se_connecter`, `noter_serie`, `recommander_selon_notes`…).
La version en ligne part d'une copie de la base sans comptes ni notes, et Streamlit Cloud
ne garde pas les fichiers : les comptes créés en ligne sont effacés quand le serveur redémarre.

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
ihm/                   le site web (Streamlit)
    streamlit_app.py   démarrage, chargement des index, menu à gauche
    lignes.py          une ligne par série (rang, nom, barre, %) et bulle pour noter
    page_series.py     rechercher, séries proches, toutes les séries
    page_notes.py      mes notes, pour moi
    page_compte.py     se connecter, créer un compte, se déconnecter, mon compte
    entete.html        titre du site (seul HTML du site)
    style.css          apparence du titre (couleurs et police : .streamlit/config.toml)
src/moteur_series/
    config.py          tous les chemins du projet
    donnees/           connexion à la base, comptes utilisateurs
    traitement/        lecture des sous-titres, nettoyage du texte
    moteurs/           moteur de recherche, moteur de recommandation
    interface/         écrans du terminal
modele_relationnel.sql schéma SQLite (Mot, Serie, apparait, utilisateur, Noter)
tests/                 tests unitaires (pytest)
```
