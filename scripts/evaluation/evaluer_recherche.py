# SAE S5.C.01
# Évaluation du moteur de recherche sur 20 requêtes en français puis les mêmes en anglais.
# Pour chaque requête, on regarde à quel rang sort la série attendue.
# Lancement avec uv run scripts/evaluation/evaluer_recherche.py

import os
import time

from moteur_series.config import BASE
from moteur_series.moteurs.recherche import charger_index, rechercher

# Requête et série attendue
REQUETES_TEST = [
    ("crash avion ile", "lost"),
    ("sorciere magie soeurs", "charmed"),
    ("mafia famille new jersey", "thesopranos"),
    ("prison evasion frere", "prisonbreak"),
    ("medecin hopital chirurgie", "greysanatomy"),
    ("prison tatouage", "prisonbreak"),
    ("vampire tueuse lycee", "buffy"),
    ("professeur chimie cancer drogue", "breakingbad"),
    ("tueur en serie police scientifique miami", "dexter"),
    ("diagnostic lupus vicodin", "house"),
    ("extraterrestres fbi complot", "xfiles"),
    ("physicien colocataire comics", "thebigbangtheory"),
    ("chasseurs demons freres", "supernatural"),
    ("superman kryptonite", "smallville"),
    ("agence publicite new york", "madmen"),
    ("baltimore drogue ecoutes", "thewire"),
    ("pompes funebres famille", "sixfeetunder"),
    ("terminator robot futur", "thesarahconnorchronicles"),
    ("vaisseau cylons", "battlestargalactica"),
    ("porte etoiles goauld", "stargatesg1"),
]

# Les mêmes requêtes traduites en anglais
REQUETES_ANGLAIS = [
    ("plane crash island", "lost"),
    ("witch magic sisters", "charmed"),
    ("mafia family new jersey", "thesopranos"),
    ("prison escape brother", "prisonbreak"),
    ("doctor hospital surgery", "greysanatomy"),
    ("prison tattoo", "prisonbreak"),
    ("vampire slayer high school", "buffy"),
    ("chemistry teacher cancer drugs", "breakingbad"),
    ("serial killer blood forensics miami", "dexter"),
    ("diagnosis lupus vicodin", "house"),
    ("aliens fbi conspiracy", "xfiles"),
    ("physicist roommate comics", "thebigbangtheory"),
    ("hunting demons brothers", "supernatural"),
    ("superman kryptonite", "smallville"),
    ("advertising agency new york", "madmen"),
    ("baltimore drugs wiretap", "thewire"),
    ("funeral home family", "sixfeetunder"),
    ("terminator robot future", "thesarahconnorchronicles"),
    ("ship cylons", "battlestargalactica"),
    ("stargate goauld", "stargatesg1"),
]

# Plus grand que le nombre de séries, pour garder le classement complet
NB_RESULTATS = 200


# -----------------------------------------------------------
# Évaluer une liste de requêtes (rang, top 1, top 3, temps)
# -----------------------------------------------------------
def evaluer(titre, requetes, index, index_vo):
    """
    Affiche le rang de la série attendue pour chaque requête, puis le top 1, le top 3 et le temps moyen.
    """
    print(titre)
    nb_top1 = 0
    nb_top3 = 0
    duree_totale = 0

    for requete, attendue in requetes:
        debut = time.time()
        resultats = rechercher(requete, index, NB_RESULTATS, index_vo=index_vo)
        duree_totale = duree_totale + (time.time() - debut)

        # Le rang vaut 0 si la série attendue n'apparaît pas
        rang = 0
        position = 1
        for titre_serie, score in resultats:
            if titre_serie == attendue:
                rang = position
                break
            position = position + 1

        if rang == 1:
            nb_top1 = nb_top1 + 1
        if 1 <= rang <= 3:
            nb_top3 = nb_top3 + 1

        if len(resultats) > 0:
            premier = resultats[0][0]
        else:
            premier = "-"
        if rang == 0:
            rang_texte = "absent"
        else:
            rang_texte = str(rang)

        print(f"{rang_texte:>6} {requete:42} attendu {attendue:25} 1er {premier}")

    nb = len(requetes)
    print()
    print(f"TOP 1 : {nb_top1}/{nb} ({100 * nb_top1 / nb:.0f} %)")
    print(f"TOP 3 : {nb_top3}/{nb} ({100 * nb_top3 / nb:.0f} %)")
    print(f"Temps moyen par requete : {1000 * duree_totale / nb:.1f} ms")
    print()


if not os.path.exists(BASE):
    print("Erreur : base introuvable :", BASE)
    print("Lance d'abord : uv run scripts/preparation/create_base.py puis uv run scripts/preparation/indexation/main.py")
    raise SystemExit(1)

print("Chargement des index VF et VO...")
index = charger_index("vf")
index_vo = charger_index("vo")
print()

evaluer("=== Requetes en francais ===", REQUETES_TEST, index, index_vo)
evaluer("=== Requetes en anglais ===", REQUETES_ANGLAIS, index, index_vo)