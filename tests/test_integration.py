# Tests d'integration : plusieurs modules s'enchainent avec de vraies donnees.
# On construit une petite base temporaire avec le VRAI code d'indexation,
# puis on verifie que la recherche, la recommandation et les comptes l'utilisent bien.

import sqlite3

import pytest

from main import peupler_langue                  # scripts/preparation/indexation
from database import obtenir_ou_creer_serie
from moteur_series.config import SCRIPT_SQL
import moteur_series.moteurs.recherche as recherche
import moteur_series.moteurs.recommandation as recommandation
from moteur_series.donnees.comptes import creer_compte, se_connecter
from moteur_series.traitement.sous_titres import extraire_repliques
from moteur_series.traitement.texte import nettoyer_texte

# Mini corpus deja nettoye : 3 series "mystere / fbi" et 3 series "magie / demons"
CORPUS_VF = {
    "lost":         "ile avion crash survie mystere experience ile avion".split(),
    "fringe":       "experience mystere avion scientifique fbi experience".split(),
    "xfiles":       "fbi extraterrestre mystere complot experience fbi".split(),
    "charmed":      "sorciere demon magie soeur pouvoir sorciere".split(),
    "buffy":        "vampire demon magie lycee pouvoir vampire".split(),
    "supernatural": "demon magie chasseur frere pouvoir demon".split(),
}
# Quelques series ont aussi des sous-titres en anglais
CORPUS_VO = {
    "lost":    "island plane crash island".split(),
    "buffy":   "vampire slayer school".split(),
    "charmed": "witch sisters magic".split(),
}


# Construit une vraie base dans un dossier temporaire avec le code d'indexation,
# puis fait pointer la recherche et la recommandation dessus le temps du test.
# Renvoie une connexion a cette base
@pytest.fixture
def base(tmp_path, monkeypatch):
    chemin = str(tmp_path / "mini.db")
    conn = sqlite3.connect(chemin)
    with open(SCRIPT_SQL, encoding="utf-8") as fichier:
        conn.executescript(fichier.read())

    ids = {}
    for titre in sorted(CORPUS_VF):
        ids[titre] = obtenir_ou_creer_serie(conn, titre)
    conn.commit()
    peupler_langue(conn, CORPUS_VF, "vf", ids)
    peupler_langue(conn, CORPUS_VO, "vo", ids)

    # BASE designe la mini base et non data/db/series.db, seulement pendant le test
    monkeypatch.setattr(recherche, "BASE", chemin)
    monkeypatch.setattr(recommandation, "BASE", chemin)
    # Pas de liste de noms propres : la recommandation fonctionne sans
    monkeypatch.setattr(recommandation, "NOMS_PROPRES", str(tmp_path / "absent.txt"))

    yield conn
    conn.close()


# Preparation du corpus : un .srt brut passe par extraire_repliques (sous_titres.py)
# puis par nettoyer_texte (texte.py). La chanson et le credit disparaissent,
# il ne reste que les mots utiles de la replique
def test_srt_vers_mots():
    srt = (
        "1\n00:00:01,000 --> 00:00:02,000\n<i>L'avion s'est écrasé sur l'île</i>\n\n"
        "2\n00:00:03,000 --> 00:00:04,000\n♪ la la la ♪\n\n"
        "3\n00:00:05,000 --> 00:00:06,000\nTrad : Travis\n"
    )
    assert nettoyer_texte(extraire_repliques(srt)) == ["avion", "ecrase", "ile"]


# Indexation -> charger_index -> rechercher :
# la serie indexee est retrouvee par une requete en francais
def test_indexation_vers_recherche(base):
    index = recherche.charger_index("vf")
    resultats = recherche.rechercher("vampire lycée", index)
    assert resultats[0][0] == "buffy"


# Recherche bilingue : un mot anglais n'est trouve que si l'index VO est charge
def test_recherche_en_anglais(base):
    index_vf = recherche.charger_index("vf")
    index_vo = recherche.charger_index("vo")
    assert recherche.rechercher("plane island", index_vf) == []
    resultats = recherche.rechercher("plane island", index_vf, index_vo=index_vo)
    assert resultats[0][0] == "lost"


# Indexation -> charger_vecteurs -> calculer_similarites -> series_similaires :
# chaque serie est rapprochee des series de son groupe
def test_indexation_vers_series_similaires(base):
    sim = recommandation.calculer_similarites(recommandation.charger_vecteurs())
    top2 = recommandation.series_similaires("charmed", sim, nb_resultats=2)
    assert {titre for titre, _ in top2} == {"buffy", "supernatural"}
    assert recommandation.series_similaires("lost", sim)[0][0] == "fringe"


# Parcours complet : creer un compte -> se connecter -> noter -> recommandations.
# L'utilisateur aime charmed (5) et deteste lost (1)
def test_parcours_utilisateur(base):
    sim = recommandation.calculer_similarites(recommandation.charger_vecteurs())

    assert creer_compte(base, "kenny", "k@mail.fr", "azerty") == True
    statut, id_kenny = se_connecter(base, "kenny", "azerty")
    assert statut == "ok"

    recommandation.noter_serie(base, id_kenny, "charmed", 5)
    recommandation.noter_serie(base, id_kenny, "lost", 1)
    notes = recommandation.charger_notes(id_kenny)
    resultats = recommandation.recommander_selon_notes(notes, sim)
    titres = [titre for titre, _ in resultats]

    assert set(titres[:2]) == {"buffy", "supernatural"}   # proches de charmed
    assert titres[-1] == "fringe"                          # proche de lost
    assert "charmed" not in titres and "lost" not in titres


# Les notes sont enregistrees sur le disque : apres fermeture de la connexion,
# elles sont toujours la (comme apres avoir quitte l'application)
def test_notes_conservees(base):
    creer_compte(base, "kenny", "k@mail.fr", "azerty")
    recommandation.noter_serie(base, 1, "buffy", 4)
    base.close()
    assert recommandation.charger_notes(1) == {"buffy": 4}