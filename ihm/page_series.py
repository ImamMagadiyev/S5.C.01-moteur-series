# SAE S5.C.01 - Site web : rechercher, séries proches et toutes les séries.
# Ces pages sont ouvertes à tous, comme dans le terminal.

import time
from pathlib import Path

import streamlit as st

from lignes import afficher_lignes, joli_titre
from moteur_series.moteurs.recherche import rechercher
from moteur_series.moteurs.recommandation import lister_series, series_similaires

DOSSIER_IHM = Path(__file__).parent


# ----------------------------------
# Page Rechercher
# ----------------------------------
def page_recherche(index, index_vo, utilisateur):
    # Le titre en bandeau jaune et sa phrase d'aide sont écrits dans entete.html
    st.html(DOSSIER_IHM / "entete.html")
    requete = st.text_input("Mots-clés", placeholder="crash avion île")
    if requete == "":
        return
    debut = time.time()
    resultats = rechercher(requete, index, index_vo=index_vo)
    duree = (time.time() - debut) * 1000
    if len(resultats) == 0:
        st.warning("Aucune série ne contient ces mots. Essayez d'autres mots, en français ou en anglais.")
        return
    st.caption(f"{len(resultats)} séries trouvées en {duree:.0f} ms, de la plus pertinente à la moins pertinente.")
    afficher_lignes(resultats, utilisateur, "recherche")


# ----------------------------------
# Page Séries proches
# ----------------------------------
def page_proches(similarites, utilisateur):
    st.header("Séries proches")
    st.caption("Choisissez une série que vous aimez : voici celles dont les dialogues lui ressemblent le plus.")
    titre = st.selectbox("Une série que vous aimez", sorted(similarites), format_func=joli_titre)
    resultats = series_similaires(titre, similarites)
    if len(resultats) == 0:
        st.warning("Aucune série proche trouvée.")
        return
    afficher_lignes(resultats, utilisateur, "proches")


# ----------------------------------
# Page Toutes les séries
# ----------------------------------
def page_toutes(conn):
    st.header("Toutes les séries")
    st.caption("Les séries du moteur, avec la note moyenne donnée par les utilisateurs.")
    filtre = st.text_input("Filtrer", placeholder="Tapez une partie du nom")
    # Les titres de la base sont collés (thebigbangtheory) : on enlève les espaces du filtre
    filtre = filtre.lower().replace(" ", "")

    nb_affichees = 0
    # La clé « liste_... » garde chaque série sur une ligne sur téléphone (style.css)
    with st.container(key="liste_toutes"):
        for titre, moyenne, nb_notes in lister_series(conn):
            if filtre not in titre:
                continue
            nb_affichees = nb_affichees + 1
            col_nom, col_moyenne, col_nb = st.columns([4, 1.5, 1.5], vertical_alignment="center")
            col_nom.write(joli_titre(titre))
            if nb_notes == 0:
                col_moyenne.caption("pas encore notée")
            else:
                col_moyenne.write(f"★ {moyenne:.1f}".replace(".", ","))
                if nb_notes == 1:
                    col_nb.caption("1 note")
                else:
                    col_nb.caption(str(nb_notes) + " notes")

    if nb_affichees == 0:
        st.info("Aucune série ne correspond à ce filtre.")
