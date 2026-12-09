# SAE S5.C.01
# Moteur de recommandation par similarité cosinus.
# Chaque série devient un vecteur de mots pondérés, calculé une seule fois au démarrage.

import difflib
import math
import os
import sqlite3

from moteur_series.config import BASE, NOMS_PROPRES

# Un mot présent dans moins de séries est ignoré
NB_SERIES_MIN = 3

# Nombre de mots gardés par série
NB_MOTS_MAX = 1000

# Nombre de voisines utilisées pour pénaliser les séries proches de tout le monde
NB_VOISINS = 10

# Les noms propres comptent moitié moins.
# Ils rapprochaient des séries sans rapport, mais relient aussi les séries dérivées.
# Mesuré, le top 5 passe de 15/20 à 17/20.
POIDS_NOMS_PROPRES = 0.5


# ----------------------------------
# Lire la liste des noms propres
# ----------------------------------
def charger_noms_propres():
    """
    Renvoie l'ensemble des noms propres repérés par nettoyage.py.
    Renvoie un ensemble vide si le fichier n'existe pas encore.
    """
    noms = set()
    if not os.path.exists(NOMS_PROPRES):
        return noms
    with open(NOMS_PROPRES, encoding="utf-8") as fichier:
        for ligne in fichier:
            noms.add(ligne.strip())
    return noms


# ----------------------------------------------
# Construire le vecteur tf-idf de chaque série
# ----------------------------------------------
def charger_vecteurs(langue="vf"):
    """
    Renvoie {titre: {id_mot: poids}}, chaque vecteur étant de longueur 1.
    Le poids vaut (1 + log(fréquence)) x log(nb_séries / nb_séries_du_mot).
    """
    connexion = sqlite3.connect(BASE)

    titre_de_la_serie = {}
    for id_serie, titre in connexion.execute("SELECT ID_Serie, Titre FROM Serie"):
        titre_de_la_serie[id_serie] = titre

    noms_propres = charger_noms_propres()
    ids_noms_propres = set()
    for id_mot, libelle in connexion.execute("SELECT Id_mot, libelle FROM Mot"):
        if libelle in noms_propres:
            ids_noms_propres.add(id_mot)

    # Fréquences regroupées par mot
    frequences = {}
    lignes = connexion.execute(
        "SELECT fk_mot, fk_serie, frequence FROM apparait WHERE langue = ?", (langue,)
    )
    for id_mot, id_serie, frequence in lignes:
        if id_mot not in frequences:
            frequences[id_mot] = {}
        frequences[id_mot][titre_de_la_serie[id_serie]] = frequence
    connexion.close()

    series_presentes = set()
    for series_du_mot in frequences.values():
        for titre in series_du_mot:
            series_presentes.add(titre)
    nb_series = len(series_presentes)

    vecteurs = {}
    for id_mot, series_du_mot in frequences.items():
        nb_series_du_mot = len(series_du_mot)
        if nb_series_du_mot < NB_SERIES_MIN:
            continue
        # Un mot présent dans toutes les séries a un idf nul et ne compte pas
        idf = math.log(nb_series / nb_series_du_mot)
        if idf == 0:
            continue
        for titre, frequence in series_du_mot.items():
            if titre not in vecteurs:
                vecteurs[titre] = {}
            # Le logarithme évite qu'un mot répété 1000 fois écrase les autres
            poids = (1 + math.log(frequence)) * idf
            if id_mot in ids_noms_propres:
                poids = poids * POIDS_NOMS_PROPRES
            vecteurs[titre][id_mot] = poids

    # Chaque série garde le même nombre de mots.
    # Sinon les longues séries partagent des mots avec tout le monde.
    for titre in vecteurs:
        mots_tries = sorted(vecteurs[titre].items(), key=lambda paire: paire[1], reverse=True)
        vecteurs[titre] = dict(mots_tries[:NB_MOTS_MAX])

    # Avec des vecteurs de longueur 1, le cosinus devient une simple somme de produits
    for titre, vecteur in vecteurs.items():
        somme = 0
        for poids in vecteur.values():
            somme = somme + poids * poids
        norme = math.sqrt(somme)
        for id_mot in vecteur:
            vecteur[id_mot] = vecteur[id_mot] / norme

    return vecteurs


# -------------------------------------------
# Similarité de toutes les paires de séries
# -------------------------------------------
def calculer_similarites(vecteurs):
    """
    Renvoie {titre: {autre_titre: score}} pour toutes les paires de séries.
    Le score vaut 2 x cosinus(A, B) - moyenne_voisins(A) - moyenne_voisins(B).
    Une série proche de tout le monde est ainsi moins recommandée.
    """
    titres = list(vecteurs)

    # Le cosinus est symétrique, on le calcule une seule fois par paire
    cosinus = {}
    for titre in titres:
        cosinus[titre] = {}
    for i in range(len(titres)):
        titre_a = titres[i]
        vecteur_a = vecteurs[titre_a]
        for j in range(i + 1, len(titres)):
            titre_b = titres[j]
            vecteur_b = vecteurs[titre_b]
            produit = 0
            for id_mot, poids in vecteur_a.items():
                if id_mot in vecteur_b:
                    produit = produit + poids * vecteur_b[id_mot]
            cosinus[titre_a][titre_b] = produit
            cosinus[titre_b][titre_a] = produit

    # Ressemblance moyenne de chaque série avec ses plus proches voisines
    moyenne_voisins = {}
    for titre in titres:
        meilleurs = sorted(cosinus[titre].values(), reverse=True)[:NB_VOISINS]
        moyenne_voisins[titre] = sum(meilleurs) / len(meilleurs)

    similarites = {}
    for titre_a in titres:
        similarites[titre_a] = {}
        for titre_b, valeur in cosinus[titre_a].items():
            similarites[titre_a][titre_b] = (
                2 * valeur - moyenne_voisins[titre_a] - moyenne_voisins[titre_b]
            )
    return similarites


# -----------------------------------
# Ramener les scores entre 0 et 100
# -----------------------------------
def en_pourcentages(classement):
    """
    Ramène les scores d'un classement trié entre 0 et 100 sans changer l'ordre.
    La première série vaut 100 et la dernière vaut 0.
    """
    if len(classement) == 0:
        return []
    meilleure = classement[0][1]
    pire = classement[-1][1]
    ecart = meilleure - pire
    resultat = []
    for titre, score in classement:
        if ecart == 0:
            pourcentage = 100
        else:
            pourcentage = (score - pire) / ecart * 100
        resultat.append((titre, pourcentage))
    return resultat


# -------------------------------------
# Séries les plus proches d'une série
# -------------------------------------
def series_similaires(titre, similarites, nb_resultats=10):
    """
    Renvoie les séries les plus proches de titre, de la plus proche à la moins proche.
    Renvoie une liste vide si la série est inconnue.
    """
    if titre not in similarites:
        return []
    classement = sorted(similarites[titre].items(), key=lambda paire: paire[1], reverse=True)
    classement = en_pourcentages(classement)
    return classement[:nb_resultats]


# ---------------------------------------------------
# Proposer des titres proches d'une saisie inconnue
# ---------------------------------------------------
def suggerer_titres(titre, titres_connus, nb_max=5):
    """
    Propose des titres connus pour une saisie inconnue.
    D'abord ceux qui s'écrivent presque pareil, puis ceux qui contiennent la saisie.
    """
    propositions = difflib.get_close_matches(titre, list(titres_connus), n=3, cutoff=0.6)
    if titre != "":
        for titre_connu in sorted(titres_connus):
            if titre in titre_connu and titre_connu not in propositions:
                propositions.append(titre_connu)
    return propositions[:nb_max]


# ----------------------------------
# Lire les notes d'un utilisateur
# ----------------------------------
def charger_notes(id_utilisateur):
    """
    Renvoie les notes d'un utilisateur sous la forme {titre: note}.
    """
    connexion = sqlite3.connect(BASE)
    lignes = connexion.execute(
        "SELECT Serie.Titre, Noter.note FROM Noter"
        " JOIN Serie ON Serie.ID_Serie = Noter.fk_serie"
        " WHERE Noter.fk_utilisateur = ?",
        (id_utilisateur,),
    )
    notes = {}
    for titre, note in lignes:
        notes[titre] = note
    connexion.close()
    return notes


# ----------------------------------
# Enregistrer la note d'une série
# ----------------------------------
def noter_serie(conn, id_utilisateur, titre, note):
    """
    Enregistre la note d'un utilisateur pour une série et remplace l'ancienne.
    Renvoie False si la série n'existe pas.
    """
    ligne = conn.execute("SELECT ID_Serie FROM Serie WHERE Titre = ?", (titre,)).fetchone()
    if ligne is None:
        return False

    id_serie = ligne[0]
    # La clé primaire interdit deux notes pour la même série, REPLACE écrase donc l'ancienne
    conn.execute(
        "INSERT OR REPLACE INTO Noter (fk_serie, fk_utilisateur, note) VALUES (?, ?, ?)",
        (id_serie, id_utilisateur, note),
    )
    conn.commit()
    return True


# ----------------------------------
# Supprimer la note d'une série
# ----------------------------------
def supprimer_note(conn, id_utilisateur, titre):
    """
    Supprime la note d'un utilisateur pour une série.
    Renvoie False si la série n'était pas notée.
    """
    curseur = conn.execute(
        "DELETE FROM Noter WHERE fk_utilisateur = ?"
        " AND fk_serie = (SELECT ID_Serie FROM Serie WHERE Titre = ?)",
        (id_utilisateur, titre),
    )
    conn.commit()
    return curseur.rowcount > 0


# ------------------------------------------
# Toutes les séries avec leur note moyenne
# ------------------------------------------
def lister_series(conn):
    """
    Renvoie toutes les séries par ordre alphabétique avec leur note moyenne et leur nombre de notes.
    La moyenne vaut None pour une série jamais notée.
    """
    # LEFT JOIN garde aussi les séries qui n'ont aucune note
    lignes = conn.execute(
        "SELECT Serie.Titre, AVG(Noter.note), COUNT(Noter.note) FROM Serie"
        " LEFT JOIN Noter ON Noter.fk_serie = Serie.ID_Serie"
        " GROUP BY Serie.ID_Serie"
        " ORDER BY Serie.Titre"
    )
    return lignes.fetchall()


# ----------------------------------------------
# Recommander selon les notes de l'utilisateur
# ----------------------------------------------
def recommander_selon_notes(notes, similarites, nb_resultats=10):
    """
    Recommande des séries que l'utilisateur n'a pas encore notées.
    Chaque série notée pèse note - 3. Une série aimée attire ses voisines,
    une série détestée les repousse et une note de 3 est neutre.
    """
    scores = {}
    for titre_note, note in notes.items():
        if titre_note not in similarites:
            continue
        poids = note - 3
        if poids == 0:
            continue
        for titre, similarite in similarites[titre_note].items():
            if titre in notes:
                continue
            if titre not in scores:
                scores[titre] = 0
            scores[titre] = scores[titre] + poids * similarite

    classement = sorted(scores.items(), key=lambda paire: paire[1], reverse=True)
    classement = en_pourcentages(classement)
    return classement[:nb_resultats]
