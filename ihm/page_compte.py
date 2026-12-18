# SAE S5.C.01 - Site web : se connecter, créer un compte, se déconnecter et gérer son compte.
# Les fonctions de comptes sont les mêmes que celles du terminal (donnees/comptes.py).

import streamlit as st

from moteur_series.donnees.comptes import (
    creer_compte, modifier_mot_de_passe, se_connecter, supprimer_compte,
)

# ----------------------------------
# Formulaire de connexion
# ----------------------------------
def formulaire_connexion(conn):
    # Un formulaire n'envoie les champs qu'au clic sur le bouton, pas à chaque lettre tapée
    with st.form("connexion"):
        pseudo = st.text_input("Pseudo", key="connexion_pseudo")
        mdp = st.text_input("Mot de passe", type="password", key="connexion_mdp")
        valider = st.form_submit_button("Se connecter")
    if not valider:
        return

    if pseudo == "":
        st.error("Tapez votre pseudo.")
        return
    resultat, id_utilisateur = se_connecter(conn, pseudo, mdp)
    if resultat == "ok":
        # session_state garde l'utilisateur connecté entre deux clics
        st.session_state.utilisateur = (id_utilisateur, pseudo)
        st.session_state.message = "Bienvenue " + pseudo + " !"
        st.rerun()
    elif resultat == "mauvais_mdp":
        st.error("Mot de passe incorrect, réessayez.")
    else:
        st.error("Le pseudo « " + pseudo + " » n'existe pas. Créez-le avec le formulaire « Créer un compte ».")


# ----------------------------------
# Formulaire de création de compte
# ----------------------------------
def formulaire_inscription(conn):
    with st.form("inscription"):
        pseudo = st.text_input("Pseudo", key="inscription_pseudo")
        email = st.text_input("Email", key="inscription_email")
        mdp = st.text_input("Mot de passe", type="password", key="inscription_mdp")
        confirmation = st.text_input("Confirmation", type="password", key="inscription_confirmation")
        valider = st.form_submit_button("Créer le compte")
    if not valider:
        return

    if pseudo == "" or email == "" or mdp == "":
        st.error("Tous les champs sont obligatoires.")
    elif mdp != confirmation:
        st.error("Les deux mots de passe sont différents.")
    elif creer_compte(conn, pseudo, email, mdp):
        st.success("Compte créé, vous pouvez vous connecter.")
    else:
        st.error("Ce pseudo ou cet email est déjà utilisé.")

# ----------------------------------
# Page Se connecter
# ----------------------------------
def page_connexion(conn):
    st.header("Se connecter")
    st.caption("Un compte sert à noter des séries et à recevoir des recommandations.")
    colonne_connexion, colonne_inscription = st.columns(2, gap="large")
    with colonne_connexion:
        st.subheader("J'ai un compte")
        formulaire_connexion(conn)
    with colonne_inscription:
        st.subheader("Créer un compte")
        formulaire_inscription(conn)
    st.caption("Site de démonstration : les comptes sont effacés quand le serveur redémarre.")


# ----------------------------------
# Se déconnecter
# ----------------------------------
def deconnecter():
    """
    Appelée par Streamlit quand on clique sur « Déconnexion », juste avant de réafficher la page.
    """
    st.session_state.utilisateur = None
    st.session_state.message = "Vous êtes déconnecté."


# ----------------------------------
# Changer le mot de passe
# ----------------------------------
def formulaire_mot_de_passe(conn, utilisateur):
    with st.form("mot_de_passe", clear_on_submit=True):
        ancien = st.text_input("Mot de passe actuel", type="password", key="mdp_ancien")
        nouveau = st.text_input("Nouveau mot de passe", type="password", key="mdp_nouveau")
        confirmation = st.text_input("Confirmation", type="password", key="mdp_confirmation")
        valider = st.form_submit_button("Changer le mot de passe")
    if not valider:
        return

    if nouveau == "":
        st.error("Le nouveau mot de passe ne peut pas être vide.")
    elif nouveau != confirmation:
        st.error("Les deux mots de passe sont différents.")
    elif modifier_mot_de_passe(conn, utilisateur[0], ancien, nouveau):
        st.success("Mot de passe changé.")
    else:
        st.error("Mot de passe actuel incorrect.")


# ----------------------------------
# Supprimer son compte
# ----------------------------------
def formulaire_suppression(conn, utilisateur):
    """
    Demande une confirmation et le mot de passe avant de supprimer le compte.
    """
    with st.form("suppression", clear_on_submit=True):
        st.warning("Votre compte et toutes vos notes seront supprimés définitivement.")
        confirme = st.checkbox("Oui, je veux supprimer mon compte", key="suppression_confirme")
        mdp = st.text_input("Mot de passe", type="password", key="suppression_mdp")
        valider = st.form_submit_button("Supprimer mon compte")
    if not valider:
        return

    if not confirme:
        st.error("Cochez la case pour confirmer la suppression.")
    elif supprimer_compte(conn, utilisateur[0], mdp):
        # Le compte n'existe plus : on déconnecte et on relance la page
        st.session_state.utilisateur = None
        st.session_state.message = "Compte supprimé."
        st.rerun()
    else:
        st.error("Mot de passe incorrect, le compte n'a pas été supprimé.")


# ----------------------------------
# Page Mon compte
# ----------------------------------
def page_mon_compte(conn, utilisateur):
    st.header("Mon compte")
    st.caption("Connecté en tant que " + utilisateur[1] + ".")
    colonne_mdp, colonne_suppression = st.columns(2, gap="large")
    with colonne_mdp:
        st.subheader("Changer le mot de passe")
        formulaire_mot_de_passe(conn, utilisateur)
    with colonne_suppression:
        st.subheader("Supprimer mon compte")
        formulaire_suppression(conn, utilisateur)
