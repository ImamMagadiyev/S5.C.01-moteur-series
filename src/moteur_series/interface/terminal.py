# SAE S5.C.01
# Outils du terminal pour les couleurs, la saisie au clavier, l'en-tête et les menus.
# Ce module ne connaît ni les séries ni les comptes.

import os
import sys

from getpass import getpass

# msvcrt lit le clavier touche par touche sous Windows, ce qui permet de détecter Échap
if os.name == "nt":
    import msvcrt

LARGEUR = 52

# Codes couleur ANSI
RESET = "\033[0m"
GRAS = "\033[1m"
GRIS = "\033[90m"
ROUGE = "\033[91m"
VERT = "\033[92m"
JAUNE = "\033[93m"
CYAN = "\033[96m"

# L'écran est effacé à chaque page, les messages sont donc affichés sur la page suivante
messages = []


# ----------------------------------
# Mettre un texte en couleur
# ----------------------------------
def couleur(texte, code):
    return code + texte + RESET


# -----------------------------------------
# Garder un message pour la page suivante
# -----------------------------------------
def annoncer(texte, code):
    messages.append(couleur(texte, code))


# ----------------------------------
# Effacer l'écran
# ----------------------------------
def effacer_ecran():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


# -------------------------------------------
# Lire une saisie au clavier (Échap annule)
# -------------------------------------------
def saisir(invite, masque=False):
    """
    Remplace input() et renvoie None si l'utilisateur appuie sur Échap.
    Avec masque=True, les caractères s'affichent en étoiles.
    """
    # Hors Windows ou pendant les tests, on lit simplement une ligne
    if os.name != "nt" or not sys.stdin.isatty():
        if masque and sys.stdin.isatty():
            return getpass(invite)
        texte = input(invite)
        if masque:
            return texte
        return texte.strip()

    print(invite, end="", flush=True)
    texte = ""
    while True:
        touche = msvcrt.getwch()
        if touche == "\r":                  # Entrée
            print()
            if masque:
                return texte
            return texte.strip()
        if touche == "\x1b":                # Échap
            print()
            return None
        if touche == "\x03":                # Ctrl+C
            raise KeyboardInterrupt
        if touche == "\x08":                # Retour arrière
            if len(texte) > 0:
                texte = texte[:-1]
                print("\b \b", end="", flush=True)
            continue
        if touche in ("\x00", "\xe0"):      # Les flèches envoient deux codes
            msvcrt.getwch()
            continue
        if touche < " ":                    # Autres touches de contrôle
            continue
        texte = texte + touche
        if masque:
            print("*", end="", flush=True)
        else:
            print(touche, end="", flush=True)


# ----------------------------------
# Afficher l'en-tête d'une page
# ----------------------------------
def afficher_entete(titre, utilisateur):
    """
    Efface l'écran puis affiche le cadre, le titre, l'utilisateur connecté et les messages.
    """
    effacer_ecran()
    bord = couleur("║", CYAN)
    print(couleur("╔" + "═" * LARGEUR + "╗", CYAN))
    print(bord + couleur("MOTEUR DE SERIES".center(LARGEUR), GRAS) + bord)
    print(bord + couleur("Recherche et recommandation par les sous-titres".center(LARGEUR), GRIS) + bord)
    print(couleur("╚" + "═" * LARGEUR + "╝", CYAN))
    print()

    if utilisateur is None:
        statut = "Non connecté"
        code_statut = GRIS
    else:
        statut = "Connecté : " + utilisateur[1]
        code_statut = VERT
    # On aligne avant d'ajouter les couleurs, car leurs codes comptent dans len()
    espace = LARGEUR - len(titre) - len(statut)
    print(" " + couleur(titre, GRAS + JAUNE) + " " * espace + couleur(statut, code_statut))
    print(" " + couleur("-" * LARGEUR, GRIS))
    if titre != "ACCUEIL":
        print(couleur(" Échap : revenir en arrière", GRIS))

    for message in messages:
        print(" " + message)
    messages.clear()
    print()


# -----------------------------------
# Afficher un menu et lire le choix
# -----------------------------------
def choisir(options):
    """
    Affiche le menu et redemande tant que le choix n'est pas valide.
    Renvoie la touche choisie, ou None si Échap.
    """
    touches = []
    for touche, libelle in options:
        print("   " + couleur("[" + touche + "]", CYAN) + "  " + libelle)
        touches.append(touche)
    print()
    while True:
        choix = saisir(couleur(" > ", JAUNE))
        if choix is None or choix in touches:
            return choix
        print(" " + couleur("Choix invalide, tapez " + ", ".join(touches) + ".", ROUGE))


# -------------------------------------------
# Afficher une liste de résultats numérotée
# -------------------------------------------
def afficher_resultats(resultats):
    rang = 1
    for titre, score in resultats:
        numero = couleur(str(rang).rjust(2) + ".", CYAN)
        print("   " + numero + " " + titre.ljust(30) + couleur(f"{score:.3f}", GRIS))
        rang = rang + 1
