# SAE S5.C.01 - Site web : affichage d'une liste de séries, une ligne par série.
# Chaque ligne montre le rang, le nom, une barre, le pourcentage et une bulle pour noter.

import sqlite3

import streamlit as st

from moteur_series.config import BASE
from moteur_series.moteurs.recommandation import charger_notes, noter_serie


# ----------------------------------
# Mettre une majuscule au titre
# ----------------------------------
def joli_titre(titre):
    """
    Les titres sont en minuscules dans la base (lost -> Lost).
    """
    return titre[:1].upper() + titre[1:]


# ----------------------------------
# Une note en étoiles
# ----------------------------------
def etoiles(note):
    return "★" * note + "☆" * (5 - note)


# ----------------------------------
# Enregistrer une note
# ----------------------------------
def enregistrer_note(id_utilisateur, titre, cle):
    """
    Appelée par Streamlit quand on clique sur une étoile, juste avant de réafficher la page.
    """
    choix = st.session_state[cle]
    # Cliquer à nouveau sur l'étoile choisie l'enlève : il n'y a alors rien à enregistrer
    if choix is None:
        return
    # Les étoiles valent 0 (une étoile) à 4 (cinq étoiles)
    note = choix + 1
    # La page n'est pas encore relue, sa connexion n'existe donc pas : on ouvre la nôtre
    connexion = sqlite3.connect(BASE)
    noter_serie(connexion, id_utilisateur, titre, note)
    connexion.close()
    st.session_state.message = "Note enregistrée : " + joli_titre(titre) + " " + str(note) + "/5"


# ----------------------------------
# Bulle pour noter une série
# ----------------------------------
def bouton_noter(utilisateur, titre, note_actuelle, cle):
    """
    Bouton qui ouvre une bulle avec cinq étoiles.
    Si la série est déjà notée, le bouton montre sa note.
    """
    if note_actuelle is None:
        etiquette = "☆ Noter"
        defaut = None
    else:
        etiquette = etoiles(note_actuelle)
        defaut = note_actuelle - 1
    with st.popover(etiquette, key=cle + "_bulle"):
        st.write("Noter **" + joli_titre(titre) + "**")
        st.feedback("stars", key=cle, default=defaut,
                    on_change=enregistrer_note, args=(utilisateur[0], titre, cle))


# ----------------------------------
# Afficher une liste de séries
# ----------------------------------
def afficher_lignes(resultats, utilisateur, cle):
    """
    Affiche une ligne par série : rang, nom, barre, pourcentage et bulle pour noter.
    Le pourcentage compare chaque série à la première, qui vaut 100 %.
    cle donne un nom différent aux bulles de chaque page.
    """
    notes = {}
    if utilisateur is not None:
        notes = charger_notes(utilisateur[0])

    meilleur = resultats[0][1]
    # La clé « resultats_... » permet à style.css de placer les lignes sur téléphone
    with st.container(key="resultats_" + cle):
        for rang, (titre, score) in enumerate(resultats, start=1):
            if meilleur > 0:
                part = score / meilleur
            else:
                part = 0
            col_rang, col_nom, col_barre, col_pct, col_note = st.columns(
                [0.5, 4, 2.5, 1, 1.8], vertical_alignment="center")
            col_rang.write(str(rang))
            if rang == 1:
                col_nom.write("**" + joli_titre(titre) + "**")
            else:
                col_nom.write(joli_titre(titre))
            col_barre.progress(part)
            col_pct.write(f"{part * 100:.0f} %")
            if utilisateur is not None:
                with col_note:
                    bouton_noter(utilisateur, titre, notes.get(titre), cle + "_" + titre)

    if utilisateur is None:
        st.caption("Connectez-vous (menu à gauche) pour noter ces séries.")
