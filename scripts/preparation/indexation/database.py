# SAE S5.C.01
# Ecriture de l'index dans la base (tables Mot, Serie, apparait), utilise par main.py
# Les fonctions ne font pas de commit : c'est main.py qui valide, une fois par serie


def vider_index(conn):
    """
    Efface l'ancien index pour pouvoir relancer le script
    On ne touche pas a la table Serie : supprimer une serie effacerait
    aussi ses notes (ON DELETE CASCADE dans Noter)
    """
    conn.execute("DELETE FROM apparait")
    conn.execute("DELETE FROM Mot")


def obtenir_ou_creer_serie(conn, titre):
    """
    Renvoie l'identifiant de la serie, en la creant si elle n'existe pas encore
    """
    ligne = conn.execute("SELECT ID_Serie FROM Serie WHERE Titre = ?", (titre,)).fetchone()
    if ligne:
        return ligne[0]
    curseur = conn.execute("INSERT INTO Serie (Titre) VALUES (?)", (titre,))
    return curseur.lastrowid


def obtenir_ou_creer_mot(conn, libelle, idf_value):
    """
    Renvoie l'identifiant du mot, en le creant (avec son idf) s'il n'existe pas encore
    """
    ligne = conn.execute("SELECT Id_MOT FROM Mot WHERE libelle = ?", (libelle,)).fetchone()
    if ligne:
        return ligne[0]
    curseur = conn.execute("INSERT INTO Mot (libelle, idf) VALUES (?, ?)", (libelle, idf_value))
    return curseur.lastrowid


def inserer_apparait(conn, id_mot, id_serie, langue, poids, frequence):
    """
    Enregistre qu'un mot apparait dans une serie : une ligne par couple
    (mot, serie, langue), avec son poids tf-idf et son nombre d'occurrences
    """
    conn.execute(
        "INSERT INTO apparait (fk_MOT, fk_serie, langue, poids, frequence) VALUES (?, ?, ?, ?, ?)",
        (id_mot, id_serie, langue, poids, frequence)
    )
