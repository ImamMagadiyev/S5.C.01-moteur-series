# SAE S5.C.01
# Connexion à la base SQLite.

import sqlite3
from moteur_series.config import BASE


# ------------------------------------------------
# Connexion à la base (clés étrangères activées)
# ------------------------------------------------
def connexion():
    conn = sqlite3.connect(BASE)
    # SQLite désactive les clés étrangères par défaut, il faut les activer à chaque connexion
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
