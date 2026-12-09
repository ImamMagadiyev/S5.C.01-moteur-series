# SAE S5.C.01
# Écrans d'accueil, de connexion, de création de compte et de gestion du compte.
# Chaque écran renvoie le nom de l'écran suivant.

from moteur_series.donnees.comptes import (
    creer_compte, modifier_mot_de_passe, se_connecter, supprimer_compte,
)
from moteur_series.interface.terminal import (
    GRIS, ROUGE, VERT, afficher_entete, annoncer, choisir, couleur, saisir,
)


# ----------------------------------
# Écran d'accueil
# ----------------------------------
def ecran_accueil():
    afficher_entete("ACCUEIL", None)
    choix = choisir([
        ("1", "Se connecter"),
        ("2", "Créer un compte"),
        ("3", "Continuer sans compte"),
        ("0", "Quitter"),
    ])
    if choix == "1":
        return "connexion"
    if choix == "2":
        return "inscription"
    if choix == "3":
        return "menu"
    if choix == "0":
        return "quitter"
    # Échap sur l'accueil ne mène nulle part
    return "accueil"


# ----------------------------------
# Écran de connexion
# ----------------------------------
def ecran_connexion(conn):
    """
    Renvoie l'écran suivant et l'utilisateur connecté (id, pseudo), ou None.
    """
    afficher_entete("CONNEXION", None)
    print(couleur(" Laissez le pseudo vide pour revenir à l'accueil.", GRIS))
    print()
    pseudo = saisir(" Pseudo       : ")
    if pseudo is None or pseudo == "":
        return ("accueil", None)
    mdp = saisir(" Mot de passe : ", masque=True)
    if mdp is None:
        return ("accueil", None)

    resultat, id_utilisateur = se_connecter(conn, pseudo, mdp)
    if resultat == "ok":
        annoncer("Bienvenue " + pseudo + " !", VERT)
        return ("menu", (id_utilisateur, pseudo))
    if resultat == "mauvais_mdp":
        annoncer("Mot de passe incorrect, réessayez.", ROUGE)
        return ("connexion", None)

    # Le pseudo n'existe pas
    print()
    print(" " + couleur("Le pseudo « " + pseudo + " » n'existe pas.", ROUGE))
    print()
    choix = choisir([
        ("1", "Créer un compte"),
        ("2", "Continuer sans compte"),
        ("0", "Retour à l'accueil"),
    ])
    if choix == "1":
        return ("inscription", None)
    if choix == "2":
        return ("menu", None)
    return ("accueil", None)


# ----------------------------------
# Écran de création de compte
# ----------------------------------
def ecran_creer_compte(conn):
    afficher_entete("CRÉER UN COMPTE", None)
    print(couleur(" Laissez le pseudo vide pour revenir à l'accueil.", GRIS))
    print()
    pseudo = saisir(" Pseudo       : ")
    if pseudo is None or pseudo == "":
        return "accueil"
    email = saisir(" Email        : ")
    if email is None:
        return "accueil"
    mdp = saisir(" Mot de passe : ", masque=True)
    if mdp is None:
        return "accueil"
    confirmation = saisir(" Confirmation : ", masque=True)
    if confirmation is None:
        return "accueil"

    if email == "" or mdp == "":
        annoncer("Tous les champs sont obligatoires.", ROUGE)
        return "inscription"
    if mdp != confirmation:
        annoncer("Les deux mots de passe sont différents.", ROUGE)
        return "inscription"

    if creer_compte(conn, pseudo, email, mdp):
        annoncer("Compte créé, vous pouvez vous connecter.", VERT)
        return "connexion"

    annoncer("Ce pseudo ou cet email est déjà utilisé.", ROUGE)
    return "inscription"


# ----------------------------------
# Écran de gestion du compte
# ----------------------------------
def ecran_mon_compte(conn, utilisateur):
    """
    Renvoie l'écran suivant et l'utilisateur, qui vaut None si le compte est supprimé.
    """
    afficher_entete("MON COMPTE", utilisateur)
    choix = choisir([
        ("1", "Changer le mot de passe"),
        ("2", "Supprimer mon compte"),
        ("0", "Retour au menu"),
    ])
    if choix == "1":
        changer_mot_de_passe(conn, utilisateur)
        return ("compte", utilisateur)
    if choix == "2":
        return supprimer_mon_compte(conn, utilisateur)
    return ("menu", utilisateur)


# ----------------------------------
# Changer le mot de passe
# ----------------------------------
def changer_mot_de_passe(conn, utilisateur):
    print()
    ancien = saisir(" Mot de passe actuel  : ", masque=True)
    if ancien is None:
        return
    nouveau = saisir(" Nouveau mot de passe : ", masque=True)
    if nouveau is None:
        return
    confirmation = saisir(" Confirmation         : ", masque=True)
    if confirmation is None:
        return

    if nouveau == "":
        annoncer("Le nouveau mot de passe ne peut pas être vide.", ROUGE)
    elif nouveau != confirmation:
        annoncer("Les deux mots de passe sont différents.", ROUGE)
    elif modifier_mot_de_passe(conn, utilisateur[0], ancien, nouveau):
        annoncer("Mot de passe changé.", VERT)
    else:
        annoncer("Mot de passe actuel incorrect.", ROUGE)


# ----------------------------------
# Supprimer son compte
# ----------------------------------
def supprimer_mon_compte(conn, utilisateur):
    """
    Demande une confirmation puis le mot de passe avant de supprimer le compte.
    """
    print()
    print(" " + couleur("Votre compte et toutes vos notes seront supprimés définitivement.", ROUGE))
    print()
    choix = choisir([
        ("1", "Oui, supprimer mon compte"),
        ("0", "Non, annuler"),
    ])
    if choix != "1":
        return ("compte", utilisateur)

    mdp = saisir(" Mot de passe : ", masque=True)
    if mdp is None:
        return ("compte", utilisateur)
    if supprimer_compte(conn, utilisateur[0], mdp):
        annoncer("Compte supprimé.", VERT)
        return ("accueil", None)
    annoncer("Mot de passe incorrect, le compte n'a pas été supprimé.", ROUGE)
    return ("compte", utilisateur)
