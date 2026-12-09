# SAE S5.C.01
# Ecrans des series : recherche par mots-cles, series similaires, toutes les series
# Accessibles avec ou sans compte (noter n'est propose qu'aux connectes)

import time

from moteur_series.interface.saisies import demander_titre, proposer_de_noter
from moteur_series.interface.terminal import (
    GRAS, GRIS, JAUNE, ROUGE, afficher_entete, afficher_resultats, couleur, saisir,
)
from moteur_series.moteurs.recherche import rechercher
from moteur_series.moteurs.recommandation import lister_series, series_similaires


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


def formater_serie(serie):
    """
    Une case de la liste : titre puis note moyenne et nombre de notes
    serie : (titre, moyenne, nb_notes) comme renvoye par lister_series
    """
    titre, moyenne, nb_notes = serie
    # ljust AVANT couleur : les codes couleur fausseraient l'alignement
    if nb_notes == 0:
        note = couleur("-".ljust(10), GRIS)
    else:
        note = couleur((f"{moyenne:.1f}★ ({nb_notes})").ljust(10), JAUNE)
    return titre.ljust(26) + note


def ecran_toutes_series(conn, utilisateur):
    """
    Affiche toutes les series sur deux colonnes (ordre alphabetique de haut
    en bas), avec la note moyenne de tous les utilisateurs
    """
    afficher_entete("TOUTES LES SÉRIES", utilisateur)
    series = lister_series(conn)
    print(" " + str(len(series)) + " séries. Note moyenne de tous les utilisateurs (nombre de notes) :")
    print()
    moitie = (len(series) + 1) // 2
    for i in range(moitie):
        ligne = "   " + formater_serie(series[i])
        if i + moitie < len(series):
            ligne = ligne + "   " + formater_serie(series[i + moitie])
        print(ligne)
    print()
    saisir(couleur(" Entrée pour revenir au menu ", GRIS))   # Entree ou Echap
    return "menu"
