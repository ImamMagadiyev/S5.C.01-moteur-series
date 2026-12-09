# Fixtures partages par tous les fichiers de tests (pytest lit conftest.py tout seul)

import sqlite3

import pytest

from moteur_series.config import SCRIPT_SQL


@pytest.fixture
def conn():
    """Base vide en memoire, creee avec le vrai script SQL du projet"""
    connexion = sqlite3.connect(":memory:")      # avec memory on touche pas à la bd sur notre disque (serie.db), crée plutot une base uniquement dans la ram
    with open(SCRIPT_SQL, encoding="utf-8") as fichier:
        connexion.executescript(fichier.read())
    yield connexion                               # le test s'execute ici
    connexion.close()                             # puis on ferme -- la base est detruite
