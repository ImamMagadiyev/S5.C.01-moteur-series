# SAE S5.C.01
# Nettoie les sous-titres et écrit un fichier de mots par série et par langue dans data/corpus_propre.
# Écrit aussi la liste des noms propres utilisée par la recommandation.
# Lancement avec uv run scripts/preparation/nettoyage.py

import os

from moteur_series.config import CORPUS, CORPUS_PROPRE, NOMS_PROPRES
from moteur_series.traitement.sous_titres import detecter_langue, extraire_repliques, lire_fichier
from moteur_series.traitement.texte import choisir_noms_propres, compter_majuscules, nettoyer_texte


print("Corpus :", CORPUS)

if not os.path.exists(CORPUS_PROPRE):
    os.makedirs(CORPUS_PROPRE)

nombre_series = 0
fichiers_ignores = []
# Compteurs utilisés pour repérer les noms propres dans la VF
majuscules = {}
minuscules = {}

for serie in sorted(os.listdir(CORPUS)):

    dossier_serie = os.path.join(CORPUS, serie)
    if not os.path.isdir(dossier_serie):
        continue

    mots_vf = []
    mots_vo = []
    episodes_deja_lus = set()

    # L'arborescence change d'une série à l'autre, on parcourt donc tous les sous-dossiers
    for chemin, dossiers, fichiers in os.walk(dossier_serie):
        for fichier in fichiers:

            if not fichier.lower().endswith(".srt"):
                continue

            chemin_fichier = os.path.join(chemin, fichier)
            try:
                contenu = lire_fichier(chemin_fichier)
            except Exception as erreur:
                print("  ERREUR lecture", chemin_fichier, ":", erreur)
                continue

            texte_episode = extraire_repliques(contenu)

            # La langue est lue dans le texte, car les noms de dossiers sont souvent faux
            langue = detecter_langue(texte_episode)
            if langue is None:
                fichiers_ignores.append(chemin_fichier)
                continue

            # Un même épisode existe souvent en plusieurs versions, on n'en garde qu'une.
            # La langue fait partie de la clé pour garder à la fois la VF et la VO.
            cle = (langue, fichier.lower())
            if cle in episodes_deja_lus:
                continue
            episodes_deja_lus.add(cle)

            mots_episode = nettoyer_texte(texte_episode)

            # extend évite de recopier toute la liste à chaque épisode
            if langue == "vf":
                mots_vf.extend(mots_episode)
                compter_majuscules(texte_episode, majuscules, minuscules)
            else:
                mots_vo.extend(mots_episode)

    if len(mots_vf) == 0 and len(mots_vo) == 0:
        print(serie, ": aucun sous-titre exploitable")
        continue

    if len(mots_vf) > 0:
        fichier_vf = os.path.join(CORPUS_PROPRE, serie + ".vf.txt")
        with open(fichier_vf, "w", encoding="utf-8") as sortie:
            sortie.write(" ".join(mots_vf))

    if len(mots_vo) > 0:
        fichier_vo = os.path.join(CORPUS_PROPRE, serie + ".vo.txt")
        with open(fichier_vo, "w", encoding="utf-8") as sortie:
            sortie.write(" ".join(mots_vo))

    nombre_series = nombre_series + 1
    print(serie, ":", len(episodes_deja_lus), "episodes,",
          len(mots_vf), "mots VF,", len(mots_vo), "mots VO")

print()
print(nombre_series, "series traitees. Sortie :", CORPUS_PROPRE)

print()
print(len(fichiers_ignores), "fichiers ignores (langue non reconnue ou texte trop court) :")
for chemin_fichier in fichiers_ignores:
    print("   ", os.path.relpath(chemin_fichier, CORPUS))

# Un nom propre par ligne
noms_propres = choisir_noms_propres(majuscules, minuscules)
with open(NOMS_PROPRES, "w", encoding="utf-8") as sortie:
    sortie.write("\n".join(noms_propres))
print()
print(len(noms_propres), "noms propres reperes. Sortie :", NOMS_PROPRES)
