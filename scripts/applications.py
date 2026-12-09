# SAE S5.C.01
# Application en ligne de commande, avec le menu et la boucle qui enchaîne les écrans.
# Les écrans eux-mêmes sont dans src/moteur_series/interface.
# Lancement avec uv run scripts/applications.py

import os
import time

from moteur_series.donnees.base import connexion
from moteur_series.config import BASE
from moteur_series.interface.ecrans_compte import (
    ecran_accueil, ecran_connexion, ecran_creer_compte, ecran_mon_compte,
)
from moteur_series.interface.ecrans_notes import ecran_mes_recommandations, ecran_noter
from moteur_series.interface.ecrans_series import ecran_recherche, ecran_similaires, ecran_toutes_series
from moteur_series.interface.terminal import (
    CYAN, GRIS, ROUGE, afficher_entete, annoncer, choisir, couleur,
)
from moteur_series.moteurs.recherche import charger_index
from moteur_series.moteurs.recommandation import calculer_similarites, charger_vecteurs


# --------------------------------------
# Menu principal (avec ou sans compte)
# --------------------------------------
def ecran_menu(utilisateur):
    afficher_entete("MENU", utilisateur)
    options = [
        ("1", "Rechercher une série par mots-clés"),
        ("2", "Séries similaires à une série"),
        ("3", "Toutes les séries et leur note moyenne"),
    ]
    if utilisateur is None:
        print(couleur(" Connectez-vous pour noter des séries et recevoir des recommandations.", GRIS))
        print()
        options.append(("0", "Retour à l'accueil"))
    else:
        options.append(("4", "Noter une série"))
        options.append(("5", "Mes recommandations"))
        options.append(("6", "Mon compte"))
        options.append(("0", "Se déconnecter"))

    choix = choisir(options)
    if choix == "1":
        return "recherche"
    if choix == "2":
        return "similaires"
    if choix == "3":
        return "toutes"
    if choix == "4":
        return "noter"
    if choix == "5":
        return "recommandations"
    if choix == "6":
        return "compte"
    # 0 ou Échap ramène à l'accueil, ce qui déconnecte l'utilisateur
    if utilisateur is not None:
        annoncer("Vous êtes déconnecté.", GRIS)
    return "accueil"


# ------------------------------------------------------
# Chargement des index et des similarités au démarrage
# ------------------------------------------------------
def charger_donnees():
    """
    Charge les index VF et VO et calcule les similarités entre séries.
    Ce travail est fait une seule fois, les requêtes sont ensuite instantanées.
    """
    debut = time.time()
    print(couleur(" Chargement de l'index de recherche...", GRIS))
    index = charger_index("vf")
    index_vo = charger_index("vo")
    print(couleur(" Calcul des similarités entre séries...", GRIS))
    similarites = calculer_similarites(charger_vecteurs())
    print(couleur(" Prêt en " + str(round(time.time() - debut, 1)) + " s", GRIS))
    return index, index_vo, similarites


# -------------------------------------------
# Boucle principale qui enchaîne les écrans
# -------------------------------------------
def main():
    # Active les couleurs dans la console Windows
    os.system("")
    # Sans ce test, sqlite3 créerait une base vide
    if not os.path.exists(BASE):
        print(couleur(" ERREUR : base introuvable : " + BASE, ROUGE))
        print(" Lancer d'abord la préparation (create_base.py puis indexation/main.py).")
        return
    index, index_vo, similarites = charger_donnees()
    conn = connexion()

    ecran = "accueil"
    # utilisateur vaut None ou (id, pseudo) quand quelqu'un est connecté
    utilisateur = None
    while ecran != "quitter":
        if ecran == "accueil":
            utilisateur = None
            ecran = ecran_accueil()
        elif ecran == "connexion":
            ecran, utilisateur = ecran_connexion(conn)
        elif ecran == "inscription":
            ecran = ecran_creer_compte(conn)

        elif ecran == "menu":
            ecran = ecran_menu(utilisateur)
        elif ecran == "recherche":
            ecran = ecran_recherche(conn, index, index_vo, utilisateur)
        elif ecran == "similaires":
            ecran = ecran_similaires(conn, similarites, utilisateur)
        elif ecran == "toutes":
            ecran = ecran_toutes_series(conn, utilisateur)
        elif ecran == "noter":
            ecran = ecran_noter(conn, similarites, utilisateur)
        elif ecran == "recommandations":
            ecran = ecran_mes_recommandations(conn, similarites, utilisateur)
        elif ecran == "compte":
            ecran, utilisateur = ecran_mon_compte(conn, utilisateur)

    conn.close()
    print(couleur(" Au revoir !", CYAN))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C à n'importe quel moment quitte proprement
        print()
        print(couleur(" Au revoir !", CYAN))
