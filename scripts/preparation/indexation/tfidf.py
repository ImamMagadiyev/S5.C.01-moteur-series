# SAE S5.C.01
# Calcul du tf-idf de chaque mot d'une série.
# Le tf est la part du mot dans la série, l'idf mesure la rareté du mot parmi les séries.

from collections import Counter

import numpy as np


# --------------------------------------------------
# Nombre de séries qui contiennent chaque mot (df)
# --------------------------------------------------
def calculer_document_frequencies(corpus):
    """
    Renvoie {mot: nombre de séries qui contiennent le mot}.
    """
    df = Counter()
    for document in corpus.values():
        # Un mot compte une seule fois par série
        for mot in set(document):
            df[mot] += 1
    return df


# ----------------------------------
# Calcul de l'idf d'un mot
# ----------------------------------
def idf_depuis_df(df_mot, nb_documents):
    """
    Un mot présent partout vaut 1, un mot rare vaut plus.
    Le + 1 évite une division par zéro.
    """
    return np.log10((nb_documents + 1) / (df_mot + 1)) + 1


# -----------------------------------
# Poids tf-idf des mots d'une série
# -----------------------------------
def top_mots_serie(document, document_frequencies, nb_documents, n):
    """
    Renvoie les n mots les plus forts d'une série, avec n=None pour tous les garder.
    Chaque mot est donné avec son poids, sa fréquence et son idf.
    """
    compteur = Counter(document)
    scores = []
    for mot, frequence in compteur.items():
        tf_score = frequence / len(document)
        idf_score = idf_depuis_df(document_frequencies.get(mot, 0), nb_documents)
        poids = tf_score * idf_score
        scores.append((mot, poids, frequence, idf_score))
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[:n]
