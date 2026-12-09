# SAE S5.C.01
# Lecture du corpus nettoye (data/corpus_propre), utilise par main.py
# nettoyage.py y a ecrit un fichier par serie et par langue : <serie>.vf.txt, <serie>.vo.txt

import os


def charger_corpus(chemin, suffixe):
    """
    Charge les fichiers de chemin qui finissent par suffixe (ex : "vf.txt")
    Renvoie {nom de la serie: liste de ses mots}
    """
    corpus = {}
    for fichier in os.listdir(chemin):
        if fichier.lower().endswith(suffixe):
            nom = fichier.split(".")[0]   # "lost.vf.txt" -> "lost"
            with open(os.path.join(chemin, fichier), "r", encoding="utf-8") as f:
                corpus[nom] = f.read().split()
    return corpus
