import pytest

from tfidf import calculer_document_frequencies, idf_depuis_df, top_mots_serie

# Serie A : "chat" 2 fois, "chien" 1 fois (3 mots)   Serie B : "chat" 1 fois
CORPUS = {
    "A": ["chat", "chat", "chien"],
    "B": ["chat"],
}


# df = nombre de SERIES qui contiennent le mot, pas nombre d'occurrences :
# "chat" apparait 3 fois au total mais dans 2 series -> 2
def test_document_frequencies():
    df = calculer_document_frequencies(CORPUS)
    assert df["chat"] == 2
    assert df["chien"] == 1


# Mot present dans toutes les series (2 sur 2) : log10(3/3) + 1 = 1
#   -> grace au "+1", un mot present partout garde un poids (jamais 0)
# Mot present dans aucune des 9 series : log10(10/1) + 1 = 2
# Un mot rare a un idf plus grand qu'un mot frequent
def test_idf():
    assert idf_depuis_df(2, 2) == pytest.approx(1.0)
    assert idf_depuis_df(0, 9) == pytest.approx(2.0)
    assert idf_depuis_df(1, 9) > idf_depuis_df(5, 9)


# Serie A, calcul a la main :
#   chat  : tf = 2/3, idf = log10(3/3) + 1 = 1      -> poids = 0.667
#   chien : tf = 1/3, idf = log10(3/2) + 1 = 1.176  -> poids = 0.392
# Chat passe devant : il est plus frequent dans A, meme s'il est moins rare
# Chaque resultat est un tuple (mot, poids, frequence, idf)
def test_top_mots_serie():
    df = calculer_document_frequencies(CORPUS)
    resultats = top_mots_serie(CORPUS["A"], df, 2, n=None)

    assert [r[0] for r in resultats] == ["chat", "chien"]   #on verifie l' ordre
    assert resultats[0][1] == pytest.approx(2 / 3)          # poids de chat
    assert resultats[1][1] == pytest.approx(0.392, abs=0.001)
    assert resultats[0][2] == 2                             # frequence de chat


# n limite le nombre de mots renvoyes ; n=None les renvoie tous
# (main.py utilise n=None pour que la recherche connaisse tous les mots)
def test_top_mots_serie_limite():
    df = calculer_document_frequencies(CORPUS)
    assert len(top_mots_serie(CORPUS["A"], df, 2, n=1)) == 1
    assert len(top_mots_serie(CORPUS["A"], df, 2, n=None)) == 2