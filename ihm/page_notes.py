# SAE S5.C.01 - Site web : mes notes et mes recommandations.
# Ces pages n'apparaissent dans le menu qu'une fois connecté, comme dans le terminal.

import sqlite3

import streamlit as st

from lignes import afficher_lignes, bouton_noter, enregistrer_note, joli_titre
from moteur_series.config import BASE
from moteur_series.moteurs.recommandation import charger_notes, recommander_selon_notes, supprimer_note


# ----------------------------------
# Retirer une note
# ----------------------------------
def retirer_note(id_utilisateur, titre):
    """
    Appelée par Streamlit quand on clique sur « Retirer », juste avant de réafficher la page.
    """
    connexion = sqlite3.connect(BASE)
    supprimer_note(connexion, id_utilisateur, titre)
    connexion.close()
    st.session_state.message = "Note retirée : " + joli_titre(titre)


# ----------------------------------
# Page Mes notes
# ----------------------------------
def page_mes_notes(similarites, utilisateur):
    st.header("Mes notes")
    st.caption("Vos séries notées. Elles servent à calculer vos recommandations (page « Pour moi »).")
    notes = charger_notes(utilisateur[0])

    if len(notes) == 0:
        st.info("Vous n'avez encore noté aucune série.")
    else:
        classement = sorted(notes.items(), key=lambda paire: paire[1], reverse=True)
        # La clé « liste_... » garde chaque série sur une ligne sur téléphone (style.css)
        with st.container(key="liste_mes_notes"):
            for titre, note in classement:
                col_nom, col_note, col_retirer = st.columns([4, 1.8, 1.5], vertical_alignment="center")
                col_nom.write(joli_titre(titre))
                with col_note:
                    bouton_noter(utilisateur, titre, note, "mes_notes_" + titre)
                col_retirer.button("✕ Retirer", key="retirer_" + titre,
                                   on_click=retirer_note, args=(utilisateur[0], titre))
        st.caption("Cliquez sur les étoiles d'une série pour changer sa note.")

    st.subheader("Noter une autre série")
    pas_notees = []
    for titre in sorted(similarites):
        if titre not in notes:
            pas_notees.append(titre)
    titre = st.selectbox("Série", pas_notees, format_func=joli_titre, index=None, placeholder="Choisir une série")
    if titre is not None:
        st.feedback("stars", key="nouvelle_" + titre,
                    on_change=enregistrer_note, args=(utilisateur[0], titre, "nouvelle_" + titre))


# ----------------------------------
# Page Pour moi
# ----------------------------------
def page_pour_moi(similarites, utilisateur):
    st.header("Pour moi")
    st.caption("Des séries que vous n'avez pas encore notées, proches de celles que vous aimez.")
    notes = charger_notes(utilisateur[0])
    if len(notes) == 0:
        st.info("Notez quelques séries (page « Mes notes ») pour recevoir des recommandations.")
        return
    resultats = recommander_selon_notes(notes, similarites)
    if len(resultats) == 0:
        # Les notes de 3 sont neutres et ne produisent aucune recommandation
        st.info("Toutes vos notes valent 3 (neutre) : notez des séries que vous aimez (4 ou 5) "
                "ou que vous n'aimez pas (1 ou 2).")
        return
    if len(notes) == 1:
        st.write("D'après votre note :")
    else:
        st.write("D'après vos " + str(len(notes)) + " notes :")
    afficher_lignes(resultats, utilisateur, "pour_moi")
