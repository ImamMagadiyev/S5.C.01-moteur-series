# SAE S5.C.01
# Calcul du TF-IDF de chaque mot d'une serie, utilise par main.py
# tf  = nombre d'occurrences du mot dans la serie / nombre total de mots de la serie
# idf = log10((N + 1) / (df + 1)) + 1, ou N est le nombre de series et df le
#       nombre de series qui contiennent le mot (le + 1 evite une division par 0)

from collections import Counter

import numpy as np


def calculer_document_frequencies(corpus):
    """
    Une seule passe sur tout le corpus
    Renvoie {mot: nombre de series qui contiennent le mot}
    """
    df = Counter()
    for document in corpus.values():
        for mot in set(document):  # set() : chaque mot compte une fois par serie, pas par occurrence
            df[mot] += 1
    return df


def idf_depuis_df(df_mot, nb_documents):
    """
    idf d'un mot a partir du nombre de series qui le contiennent (df_mot)
    Un mot present partout vaut 1, un mot rare vaut plus
    """
    return np.log10((nb_documents + 1) / (df_mot + 1)) + 1


def top_mots_serie(document, document_frequencies, nb_documents, n):
    """
    Calcule le tf-idf de chaque mot different de document (liste des mots d'une serie)
    Renvoie les n meilleurs, du plus fort au plus faible, sous la forme
    [(mot, poids tf-idf, frequence, idf), ...] ; n=None : tous les mots
    """
    compteur = Counter(document)   # {mot: nombre d'occurrences dans la serie}
    scores = []
    for mot, frequence in compteur.items():
        tf_score = frequence / len(document)
        idf_score = idf_depuis_df(document_frequencies.get(mot, 0), nb_documents)
        poids = tf_score * idf_score
        scores.append((mot, poids, frequence, idf_score))
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[:n]
