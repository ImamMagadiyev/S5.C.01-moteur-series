# SAE S5.C.01
# Écriture de l'index dans les tables Mot, Serie et apparait.
# Ces fonctions ne valident rien, c'est main.py qui fait un commit par série.


# -----------------------------------------------
# Vider l'ancien index (tables apparait et Mot)
# -----------------------------------------------
def vider_index(conn):
    """
    Efface l'ancien index pour pouvoir relancer le script.
    La table Serie est gardée, car supprimer une série effacerait aussi ses notes.
    """
    conn.execute("DELETE FROM apparait")
    conn.execute("DELETE FROM Mot")


# -------------------------------------------
# Identifiant d'une série (créée si besoin)
# -------------------------------------------
def obtenir_ou_creer_serie(conn, titre):
    ligne = conn.execute("SELECT ID_Serie FROM Serie WHERE Titre = ?", (titre,)).fetchone()
    if ligne:
        return ligne[0]
    curseur = conn.execute("INSERT INTO Serie (Titre) VALUES (?)", (titre,))
    return curseur.lastrowid


# ---------------------------------------
# Identifiant d'un mot (créé si besoin)
# ---------------------------------------
def obtenir_ou_creer_mot(conn, libelle, idf_value):
    ligne = conn.execute("SELECT Id_MOT FROM Mot WHERE libelle = ?", (libelle,)).fetchone()
    if ligne:
        return ligne[0]
    curseur = conn.execute("INSERT INTO Mot (libelle, idf) VALUES (?, ?)", (libelle, idf_value))
    return curseur.lastrowid


# ----------------------------------------------------
# Enregistrer un mot dans une série (table apparait)
# ----------------------------------------------------
def inserer_apparait(conn, id_mot, id_serie, langue, poids, frequence):
    """
    Ajoute une ligne par couple mot, série et langue, avec le poids et la fréquence du mot.
    """
    conn.execute(
        "INSERT INTO apparait (fk_MOT, fk_serie, langue, poids, frequence) VALUES (?, ?, ?, ?, ?)",
        (id_mot, id_serie, langue, poids, frequence)
    )
