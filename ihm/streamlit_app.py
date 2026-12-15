# SAE S5.C.01 - Site web (Streamlit), hébergé sur Streamlit Community Cloud.
# Il offre les mêmes fonctions que le terminal et appelle les mêmes fonctions de src/.
# À lancer depuis la racine du projet, pour que .streamlit/config.toml soit lu :
#   uv run --with streamlit streamlit run ihm/streamlit_app.py

import gzip
import os
import shutil
import sqlite3
import sys
from pathlib import Path

# Rend le paquet moteur_series importable : il est dans src/, un dossier au-dessus de ihm/.
# ihm/ est ajouté aussi, pour importer les fichiers page_... d'où que le site soit lancé.
DOSSIER_IHM = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(DOSSIER_IHM)
sys.path.insert(0, os.path.join(RACINE, "src"))
sys.path.insert(0, DOSSIER_IHM)

import streamlit as st

from moteur_series.config import BASE

# GitHub refuse les fichiers de plus de 100 Mo : la base est envoyée compressée
# et décompressée au premier démarrage du serveur.
if not os.path.exists(BASE):
    with gzip.open(BASE + ".gz", "rb") as source, open(BASE + ".tmp", "wb") as cible:
        shutil.copyfileobj(source, cible)
    os.replace(BASE + ".tmp", BASE)

from moteur_series.moteurs.recherche import charger_index
from moteur_series.moteurs.recommandation import calculer_similarites, charger_vecteurs
from page_compte import deconnecter, page_connexion, page_mon_compte
from page_notes import page_mes_notes, page_pour_moi
from page_series import page_proches, page_recherche, page_toutes

st.set_page_config(page_title="Moteur de séries TV", page_icon="🎬")

# Le style de toutes les pages est dans ihm/style.css.
# st.html lit le fichier : Path indique que c'est un chemin, pas du texte à afficher.
st.html(Path(DOSSIER_IHM, "style.css"))


@st.cache_resource
def charger_donnees():
    """
    Charge les index et calcule les similarités une seule fois pour tous les visiteurs.
    """
    index = charger_index("vf")
    index_vo = charger_index("vo")
    similarites = calculer_similarites(charger_vecteurs())
    return index, index_vo, similarites


with st.spinner("Chargement de l'index..."):
    index, index_vo, similarites = charger_donnees()

# Streamlit relit ce fichier à chaque clic : on ouvre donc une connexion à chaque fois,
# car une connexion SQLite ne doit pas être partagée entre plusieurs visiteurs.
conn = sqlite3.connect(BASE)

# session_state garde l'utilisateur connecté entre deux clics : (id, pseudo), ou None sans compte
if "utilisateur" not in st.session_state:
    st.session_state.utilisateur = None
utilisateur = st.session_state.utilisateur

# Le menu à gauche, comme celui du terminal. Chaque page est une fonction de page_....py.
# st.Page attend une fonction sans paramètre : la lambda en fabrique une
# qui appelle la page avec les données dont elle a besoin.
pages_series = [
    st.Page(lambda: page_recherche(index, index_vo, utilisateur),
            title="Rechercher", icon="🔍", url_path="rechercher", default=True),
    st.Page(lambda: page_proches(similarites, utilisateur),
            title="Séries proches", icon="🔗", url_path="series-proches"),
    st.Page(lambda: page_toutes(conn),
            title="Toutes les séries", icon="📋", url_path="toutes-les-series"),
]

if utilisateur is None:
    menu = {
        "Séries TV": pages_series,
        "Compte": [
            st.Page(lambda: page_connexion(conn),
                    title="Se connecter", icon="🔑", url_path="se-connecter"),
        ],
    }
else:
    # Le nom de la section rappelle qui est connecté
    menu = {
        "Séries TV": pages_series,
        "Connecté : " + utilisateur[1]: [
            st.Page(lambda: page_mes_notes(similarites, utilisateur),
                    title="Mes notes", icon="⭐", url_path="mes-notes"),
            st.Page(lambda: page_pour_moi(similarites, utilisateur),
                    title="Pour moi", icon="🎯", url_path="pour-moi"),
            st.Page(lambda: page_mon_compte(conn, utilisateur),
                    title="Mon compte", icon="👤", url_path="mon-compte"),
        ],
    }
    st.sidebar.button("🚪 Déconnexion", on_click=deconnecter)

page = st.navigation(menu)

# Message laissé par une action avant que la page soit relue (ex. « Note enregistrée »)
if "message" in st.session_state:
    st.success(st.session_state.message)
    del st.session_state.message

page.run()
