# SAE S5.C.01
# Tous les chemins du projet sont définis ici et nulle part ailleurs.

import os

# Dossier racine du projet, trois niveaux au-dessus de ce fichier
RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Le dossier data n'est pas versionné, tout son contenu peut être regénéré
DOSSIER_DATA = os.path.join(RACINE, "data")
CORPUS = os.path.join(DOSSIER_DATA, "sous-titres")              # sous-titres bruts (.srt)
CORPUS_PROPRE = os.path.join(DOSSIER_DATA, "corpus_propre")     # un fichier de mots par série et par langue
BASE = os.path.join(DOSSIER_DATA, "db", "series.db")            # index, comptes et notes
NOMS_PROPRES = os.path.join(DOSSIER_DATA, "noms_propres.txt")   # écrit par nettoyage.py

SCRIPT_SQL = os.path.join(RACINE, "modele_relationnel.sql")
