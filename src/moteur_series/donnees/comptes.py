# SAE S5.C.01
# Comptes utilisateurs avec création, connexion et mots de passe hachés.

import hashlib
import hmac
import os
import sqlite3

# Plus le nombre d'itérations est grand, plus le hash est long à casser
NB_ITERATIONS = 200_000


# ---------------------------------------
# Hacher un mot de passe (PBKDF2 + sel)
# ---------------------------------------
def hacher_mot_de_passe(mot_de_passe):
    """
    Renvoie le texte stocké en base, sous la forme sel$hash.
    Le sel est aléatoire, deux mots de passe identiques n'ont donc jamais le même hash.
    """
    sel = os.urandom(16)
    empreinte = hashlib.pbkdf2_hmac(
        "sha256", mot_de_passe.encode("utf-8"), sel, NB_ITERATIONS
    )
    return sel.hex() + "$" + empreinte.hex()


# ----------------------------------
# Vérifier un mot de passe
# ----------------------------------
def verifier_mot_de_passe(mot_de_passe, stocke):
    """
    Renvoie True si le mot de passe correspond au hash stocké en base.
    """    # On recalcule l'empreinte avec le sel stocke (pas un nouveau) : si le mot
    # de passe est le bon, on retombe sur la meme empreinte

    sel_hex, empreinte = stocke.split("$")
    sel = bytes.fromhex(sel_hex)
    nouvelle = hashlib.pbkdf2_hmac(
        "sha256", mot_de_passe.encode("utf-8"), sel, NB_ITERATIONS
    )
    # compare_digest prend toujours le même temps, on ne peut donc pas deviner le hash en chronométrant
    return hmac.compare_digest(empreinte, nouvelle.hex())


# ----------------------------------
# Créer un compte utilisateur
# ----------------------------------
def creer_compte(conn, pseudo, email, mot_de_passe):
    """
    Renvoie True si le compte est créé, False si le pseudo ou l'email est déjà pris.
    """
    try:
        conn.execute(
            "INSERT INTO utilisateur (pseudo,email,mot_de_passe) VALUES (?, ?, ?)",
            (pseudo, email,hacher_mot_de_passe(mot_de_passe)),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


# ------------------------------------------
# Se connecter avec pseudo et mot de passe
# ------------------------------------------
def se_connecter(conn, pseudo, mot_de_passe):
    """
    Renvoie ("ok", id_utilisateur), ("mauvais_mdp", None) ou ("inconnu", None).
    """
    ligne = conn.execute(
        "SELECT Id_utilisateur, mot_de_passe FROM utilisateur WHERE pseudo = ?",
        (pseudo,),
    ).fetchone()

    if ligne is None:
        return ("inconnu", None)

    id_utilisateur, stocke = ligne
    if verifier_mot_de_passe(mot_de_passe, stocke):
        return ("ok", id_utilisateur)
    return ("mauvais_mdp", None)
