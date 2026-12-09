# SAE S5.C.01
# Crée la base de données à partir de modele_relationnel.sql.
# Attention, ce script supprime puis recrée toutes les tables, comptes compris.
# Lancement avec uv run scripts/preparation/create_base.py

import os
import sqlite3

from moteur_series.config import BASE, SCRIPT_SQL

print("Script SQL :", SCRIPT_SQL)
print("Base     :", BASE)
print()

if not os.path.exists(SCRIPT_SQL):
    print("ERREUR : fichier SQL introuvable")
    print("Il doit se trouver a la racine du projet")
    raise SystemExit(1)

# Le dossier data n'est pas versionné, il peut ne pas exister
if not os.path.exists(os.path.dirname(BASE)):
    os.makedirs(os.path.dirname(BASE))
    print("Dossier", os.path.dirname(BASE), "cree")

fichier = open(SCRIPT_SQL, encoding="utf-8")
sql = fichier.read()
fichier.close()

connexion = sqlite3.connect(BASE)
connexion.execute("PRAGMA foreign_keys = ON")
connexion.executescript(sql)
connexion.commit()

# On affiche ce qui a vraiment été créé
tables = connexion.execute(
    "SELECT name FROM sqlite_master WHERE type = 'table'"
    " AND name NOT LIKE 'sqlite_%' ORDER BY name"
).fetchall()

index = connexion.execute(
    "SELECT name FROM sqlite_master WHERE type = 'index'"
    " AND name NOT LIKE 'sqlite_%' ORDER BY name"
).fetchall()

print(len(tables), "tables creees :")
for table in tables:
    print("  ", table[0])

print()
print(len(index), "index crees :")
for i in index:
    print("  ", i[0])

connexion.close()

print()
print("Base prete.")