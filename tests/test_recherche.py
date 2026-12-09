from moteur_series.moteurs.recherche import rechercher
'''
On va utiliser un petit index dont on connait deja les poids
C'est plus fiable que la vraie base, 
où les poids changent à chaque réindexation.
'''
INDEX = {
    "vampire": {"buffy": 0.8, "trueblood": 0.4},
    "lycee":   {"buffy": 0.5},
    "avion":   {"lost": 0.9},
}

'''
Pour rappel la fonction recherche divise le poids de chaque serie par le plus gros poids de ce mot
Si l'user cherche les mots vampire + lycée 
pour vampire le plus gros poids est buffy avec 0.8 donc :
les points seront attribué ainsi (buffy = 08/08 = 1) (trueblood= 0.4/0.8 = 0.5)
pour lycee (buffy = 0.5/0.5 = 1)
on additionne (buffy = 2 et trueblood = 0.5)
On verifie que c bien ce que nous renvoie la fct rechercher
'''

def test_recherche_classement_et_scores():
    assert rechercher("vampire lycée", INDEX) == [("buffy", 2.0), ("trueblood", 0.5)]

from moteur_series.moteurs.recherche import rechercher

# La requete subit le meme nettoyage que le corpus :
# majuscules et accents ne changent pas le resultat
def test_recherche_majuscules_accents():
    assert rechercher("VAMPIRE LYCEE", INDEX) == rechercher("vampire lycée", INDEX)

# Un mot absent de l'index ne fait pas planter et ne renvoie rien
def test_recherche_mot_inconnu():
    assert rechercher("xyzqwv", INDEX) == []

# Requete vide ==> aucun resultat, pas d'erreur
def test_recherche_requete_vide():
    assert rechercher("", INDEX) == []

# Une requete faite seulement de mots comme le la ou du, ne donne rien :
# ils sont retires par nettoyer_texte avant la recherche
def test_recherche_que_des_stop_words():
    assert rechercher("le du les", INDEX) == []

# Un mot inconnu au milieu de mots connus est simplement ignore
def test_recherche_mot_inconnu_ignore():
    resultats = rechercher("vampire avion zzz", INDEX)
    assert dict(resultats) == {"buffy": 1.0, "lost": 1.0, "trueblood": 0.5}

# nb_resultats limite la taille de la liste renvoyee
def test_recherche_nb_resultats():
    assert rechercher("vampire lycée", INDEX, nb_resultats=1) == [("buffy", 2.0)]


# Normalisation par le poids max : un mot avec de tres gros poids ne doit pas
# ecraser les autres. Chaque mot rapporte au plus 1 point.
# xfiles a les deux mots (0.5 + 1 = 1.5) et passe devant buffy (1.0),
# alors que buffy a le plus gros poids brut (100)
def test_recherche_normalisation():
    index = {
        "vampire": {"buffy": 100, "xfiles": 50},
        "lycee":   {"xfiles": 0.1},
    }
    assert rechercher("vampire lycee", index) == [("xfiles", 1.5), ("buffy", 1.0)]

# Recherche bilingue : un mot anglais est trouve grace a l'index VO,
# et un mot present dans les deux langues ne compte pas double :
# buffy a 1 en VF et 0.25 en VO -> garde 1 (et pas 1.25)
# trueblood a 0.5 en VF et 1 en VO -> garde 1
INDEX_VO = {
    "plane":   {"lost": 2.0},
    "vampire": {"buffy": 0.1, "trueblood": 0.4},
}

def test_recherche_bilingue():
    assert rechercher("plane", INDEX) == []
    assert rechercher("plane", INDEX, index_vo=INDEX_VO) == [("lost", 1.0)]
    resultats = rechercher("vampire", INDEX, index_vo=INDEX_VO)
    assert dict(resultats) == {"buffy": 1.0, "trueblood": 1.0}