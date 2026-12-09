# SAE S5.C.01
# Questions posées à l'utilisateur et communes à plusieurs écrans.

from moteur_series.interface.terminal import GRIS, JAUNE, ROUGE, VERT, couleur, saisir
from moteur_series.moteurs.recommandation import noter_serie, suggerer_titres
from moteur_series.traitement.texte import normaliser_titre


# ----------------------------------
# Demander le nom d'une série
# ----------------------------------
def demander_titre(similarites, invite):
    """
    Redemande le nom d'une série jusqu'à ce qu'il soit connu.
    Renvoie le titre de la base, ou None si Échap ou ligne vide.
    """
    while True:
        saisie = saisir(couleur(invite, JAUNE))
        if saisie is None or saisie == "":
            return None
        titre = normaliser_titre(saisie)
        if titre in similarites:
            return titre

        propositions = suggerer_titres(titre, similarites)
        if len(propositions) > 0:
            print(" " + couleur("Série inconnue. Vouliez-vous dire : " + ", ".join(propositions) + " ?", ROUGE))
        else:
            print(" " + couleur("Série inconnue.", ROUGE))


# ----------------------------------
# Demander une note de 1 à 5
# ----------------------------------
def demander_note(accepter_zero=False):
    """
    Redemande tant que la saisie n'est pas une note de 1 à 5.
    Avec accepter_zero, 0 est aussi accepté pour supprimer la note.
    Renvoie None si Échap.
    """
    autorisees = ["1", "2", "3", "4", "5"]
    invite = " Note de 1 à 5 : "
    if accepter_zero:
        autorisees.append("0")
        invite = " Note de 1 à 5 (0 pour supprimer la note) : "
    while True:
        saisie = saisir(couleur(invite, JAUNE))
        if saisie is None:
            return None
        if saisie in autorisees:
            return int(saisie)
        print(" " + couleur("La note doit être un nombre entier de 1 à 5.", ROUGE))


# -------------------------------------------------
# Proposer de noter une série parmi les résultats
# -------------------------------------------------
def proposer_de_noter(conn, utilisateur, resultats):
    """
    Propose à un utilisateur connecté de noter une des séries affichées.
    Renvoie True si au moins une note a été enregistrée.
    """
    if utilisateur is None or len(resultats) == 0:
        return False
    a_note = False
    while True:
        saisie = saisir(couleur(" Numéro de la série à noter (Entrée pour continuer) : ", JAUNE))
        if saisie is None or saisie == "":
            return a_note
        # isdecimal évite que int() plante sur une saisie comme abc ou -1
        if not saisie.isdecimal() or int(saisie) < 1 or int(saisie) > len(resultats):
            print(" " + couleur("Tapez un numéro entre 1 et " + str(len(resultats)) + ", ou Entrée.", ROUGE))
            continue
        titre = resultats[int(saisie) - 1][0]
        note = demander_note()
        if note is None:
            print(couleur(" Note annulée.", GRIS))
            continue
        noter_serie(conn, utilisateur[0], titre, note)
        print(" " + couleur("Note enregistrée : " + titre + " " + str(note) + "/5", VERT))
        a_note = True
