# SAE S5.C.01
# Écrans de recherche, de séries similaires et de liste de toutes les séries.
# Ils sont accessibles sans compte, seule la notation demande d'être connecté.

import time

from moteur_series.interface.saisies import demander_titre, proposer_de_noter
from moteur_series.interface.terminal import (
    GRAS, GRIS, JAUNE, ROUGE, afficher_entete, afficher_resultats, couleur, saisir,
)
from moteur_series.moteurs.recherche import rechercher
from moteur_series.moteurs.recommandation import lister_series, series_similaires


# ----------------------------------
# Écran de recherche par mots-clés
# ----------------------------------
def ecran_recherche(conn, index, index_vo, utilisateur):
    afficher_entete("RECHERCHE", utilisateur)
    print(couleur(" Tapez des mots-clés (ligne vide pour revenir au menu).", GRIS))
    while True:
        print()
        requete = saisir(couleur(" Recherche : ", JAUNE))
        if requete is None or requete == "":
            return "menu"
        debut = time.time()
        resultats = rechercher(requete, index, index_vo=index_vo)
        duree = (time.time() - debut) * 1000
        if len(resultats) == 0:
            print(" " + couleur("Aucune série trouvée.", ROUGE))
        else:
            afficher_resultats(resultats)
            print(couleur(f" ({duree:.0f} ms)", GRIS))
            proposer_de_noter(conn, utilisateur, resultats)


# ----------------------------------
# Écran des séries similaires
# ----------------------------------
def ecran_similaires(conn, similarites, utilisateur):
    afficher_entete("SÉRIES SIMILAIRES", utilisateur)
    print(couleur(" Tapez le nom d'une série (ligne vide pour revenir au menu).", GRIS))
    while True:
        print()
        titre = demander_titre(similarites, " Série : ")
        if titre is None:
            return "menu"
        print(" Les séries les plus proches de " + couleur(titre, GRAS) + " :")
        resultats = series_similaires(titre, similarites)
        afficher_resultats(resultats)
        proposer_de_noter(conn, utilisateur, resultats)


# ----------------------------------
# Une case de la liste des séries
# ----------------------------------
def formater_serie(serie):
    """
    Renvoie le titre suivi de la note moyenne et du nombre de notes.
    """
    titre, moyenne, nb_notes = serie
    # On aligne avant d'ajouter les couleurs, car leurs codes comptent dans la longueur
    if nb_notes == 0:
        note = couleur("-".ljust(10), GRIS)
    else:
        note = couleur((f"{moyenne:.1f}★ ({nb_notes})").ljust(10), JAUNE)
    return titre.ljust(26) + note


# ----------------------------------------------------
# Écran de toutes les séries et de leur note moyenne
# ----------------------------------------------------
def ecran_toutes_series(conn, utilisateur):
    """
    Affiche toutes les séries sur deux colonnes avec leur note moyenne.
    """
    afficher_entete("TOUTES LES SÉRIES", utilisateur)
    series = lister_series(conn)
    print(" " + str(len(series)) + " séries. Note moyenne de tous les utilisateurs (nombre de notes) :")
    print()
    # La liste se lit de haut en bas, colonne de gauche puis colonne de droite
    moitie = (len(series) + 1) // 2
    for i in range(moitie):
        ligne = "   " + formater_serie(series[i])
        if i + moitie < len(series):
            ligne = ligne + "   " + formater_serie(series[i + moitie])
        print(ligne)
    print()
    saisir(couleur(" Entrée pour revenir au menu ", GRIS))
    return "menu"
