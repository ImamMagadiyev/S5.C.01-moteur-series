# SAE S5.C.01
# Lecture du corpus nettoyé écrit par nettoyage.py dans data/corpus_propre.

import os


# -------------------------------------
# Lire les fichiers du corpus nettoyé
# -------------------------------------
def charger_corpus(chemin, suffixe):
    """
    Renvoie {série: liste de ses mots} pour les fichiers qui finissent par suffixe.
    """
    corpus = {}
    for fichier in os.listdir(chemin):
        if fichier.lower().endswith(suffixe):
            # lost.vf.txt donne lost
            nom = fichier.split(".")[0]
            with open(os.path.join(chemin, fichier), "r", encoding="utf-8") as f:
                corpus[nom] = f.read().split()
    return corpus
