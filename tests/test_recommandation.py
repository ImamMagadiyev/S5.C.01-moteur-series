import sqlite3

import pytest

from moteur_series.moteurs.recommandation import (
    calculer_similarites, series_similaires, suggerer_titres,
    recommander_selon_notes, noter_serie, lister_series,
)

# a et b ont le meme vecteur, c n'a aucun mot en commun avec eux
VECTEURS = {"a": {1: 1.0}, "b": {1: 1.0}, "c": {2: 1.0}}


# Scores calcules a la main (voir l'explication du calcul plus bas),
# symetrie, et une serie n'est jamais comparee a elle-meme
def test_calculer_similarites():
    sim = calculer_similarites(VECTEURS)
    assert sim["a"]["b"] == 1.0
    assert sim["a"]["c"] == -0.5
    assert sim["a"]["c"] == sim["c"]["a"]
    assert "a" not in sim["a"]


# Les series sont triees de la plus proche a la moins proche,
# et une serie inconnue renvoie une liste vide
def test_series_similaires():
    sim = calculer_similarites(VECTEURS)
    # scores en pourcentage : la plus proche vaut 100, la moins proche 0
    assert series_similaires("a", sim) == [("b", 100.0), ("c", 0.0)]
    assert series_similaires("zz", sim) == []


# Faute de frappe et titre partiel donnent des propositions, une saisie absurde rien
def test_suggerer_titres():
    titres = {"prisonbreak", "stargatesg1", "starwars", "lost"}
    assert suggerer_titres("prisonbrek", titres) == ["prisonbreak"]
    assert sorted(suggerer_titres("star", titres)) == ["stargatesg1", "starwars"]
    assert suggerer_titres("xyz", titres) == []


# L'utilisateur aime lost (5) et deteste charmed (1) :
# fringe (proche de lost) passe en tete, buffy (proche de charmed) en bas,
# et les series deja notees ne sont pas recommandees
def test_recommander_selon_notes():
    sim = {
        "lost":    {"fringe": 0.8, "charmed": -0.2, "buffy": 0.1},
        "charmed": {"buffy": 0.9, "lost": -0.2, "fringe": -0.1},
    }
    resultats = recommander_selon_notes({"lost": 5, "charmed": 1}, sim)
    assert [titre for titre, _ in resultats] == ["fringe", "buffy"]
    # scores bruts 1.8 et -1.6, ramenes en pourcentage : 100 et 0
    assert resultats[0][1] == pytest.approx(100)
    assert resultats[1][1] == pytest.approx(0)
    # une note de 3 est neutre : aucune recommandation
    assert recommander_selon_notes({"lost": 3}, sim) == []


# Prepare la base : un utilisateur (id 1) et une serie "lost"
def preparer(conn):
    conn.execute("INSERT INTO utilisateur (pseudo, email, mot_de_passe) VALUES ('kenny', 'k@mail.fr', 'x')")
    conn.execute("INSERT INTO Serie (Titre) VALUES ('lost')")


# Serie inconnue -> False ; renoter remplace l'ancienne note (une seule ligne)
def test_noter_serie(conn):
    preparer(conn)
    assert noter_serie(conn, 1, "inconnue", 4) == False
    assert noter_serie(conn, 1, "lost", 4) == True
    assert noter_serie(conn, 1, "lost", 2) == True
    assert conn.execute("SELECT note FROM Noter").fetchall() == [(2,)]


# Une note hors de 1..5 est refusee par la base (contrainte CHECK)
def test_noter_serie_note_invalide(conn):
    preparer(conn)
    with pytest.raises(sqlite3.IntegrityError):
        noter_serie(conn, 1, "lost", 6)


# La moyenne porte sur tous les utilisateurs, et une serie
# jamais notee apparait quand meme (moyenne None, 0 note)
def test_lister_series(conn):
    conn.execute("INSERT INTO Serie (Titre) VALUES ('lost'), ('dexter')")
    conn.execute(
        "INSERT INTO utilisateur (pseudo, email, mot_de_passe)"
        " VALUES ('a', 'a@a.fr', 'x'), ('b', 'b@b.fr', 'x')"
    )
    noter_serie(conn, 1, "lost", 5)
    noter_serie(conn, 2, "lost", 2)
    assert lister_series(conn) == [("dexter", None, 0), ("lost", 3.5, 2)]