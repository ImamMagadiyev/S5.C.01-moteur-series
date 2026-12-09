# SAE S5.C.01
# Moteur de recherche par mots-clés.
# Les index sont chargés une seule fois en mémoire, chaque requête est ensuite instantanée.

import sqlite3

from moteur_series.config import BASE
from moteur_series.traitement.texte import nettoyer_texte


# -----------------------------------------
# Charger l'index de recherche en mémoire
# -----------------------------------------
def charger_index(langue="vf"):
    """
    Renvoie l'index d'une langue sous la forme {mot: {titre: poids}}.
    Les tables sont lues séparément, une jointure SQL serait sept fois plus lente.
    """
    connexion = sqlite3.connect(BASE)

    libelle_du_mot = {}
    for id_mot, libelle in connexion.execute("SELECT Id_MOT, libelle FROM Mot"):
        libelle_du_mot[id_mot] = libelle

    titre_de_la_serie = {}
    for id_serie, titre in connexion.execute("SELECT ID_Serie, Titre FROM Serie"):
        titre_de_la_serie[id_serie] = titre

    index = {}
    lignes = connexion.execute(
        "SELECT fk_MOT, fk_serie, poids FROM apparait WHERE langue = ?", (langue,)
    )
    for id_mot, id_serie, poids in lignes:
        mot = libelle_du_mot[id_mot]
        if mot not in index:
            index[mot] = {}
        index[mot][titre_de_la_serie[id_serie]] = poids

    connexion.close()
    return index


# -------------------------------------
# Rechercher des séries par mots-clés
# -------------------------------------
def rechercher(requete, index, nb_resultats=10, index_vo=None):
    """
    Renvoie les séries les plus pertinentes pour la requête, de la meilleure à la moins bonne.
    Chaque mot rapporte au plus 1 point à une série.
    Avec index_vo, la recherche marche aussi en anglais. Une série garde alors
    son meilleur score entre la VF et la VO pour ne pas compter un mot deux fois.
    """
    # La requête subit le même nettoyage que le corpus
    mots = nettoyer_texte(requete)

    index_utilises = [index]
    if index_vo is not None:
        index_utilises.append(index_vo)

    scores = {}
    for mot in mots:
        points_du_mot = {}
        for un_index in index_utilises:
            if mot not in un_index:
                continue
            series_du_mot = un_index[mot]
            # Diviser par le plus gros poids empêche un mot fréquent d'écraser les autres
            poids_max = max(series_du_mot.values())
            for titre, poids in series_du_mot.items():
                points = poids / poids_max
                if points > points_du_mot.get(titre, 0):
                    points_du_mot[titre] = points
        for titre, points in points_du_mot.items():
            if titre not in scores:
                scores[titre] = 0
            scores[titre] = scores[titre] + points

    classement = sorted(scores.items(), key=lambda paire: paire[1], reverse=True)
    return classement[:nb_resultats]
