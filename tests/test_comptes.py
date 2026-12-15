from moteur_series.donnees.comptes import (
    hacher_mot_de_passe, verifier_mot_de_passe, creer_compte, se_connecter,
    modifier_mot_de_passe, supprimer_compte,
)

# Le fixture conn (base vide en memoire) est dans conftest.py, partage par tous les tests


# Les caracteres speciaux (accents, euro, emoji) sont bien geres par l'encodage UTF-8
def test_verifier_accents_emoji():
    h = hacher_mot_de_passe("éà€")
    assert verifier_mot_de_passe("éà€", h) == True

def test_hachage_sel_aleatoire():
    # On vérifie que deux mots de passe identique sont n'ont pas le même hash
    assert hacher_mot_de_passe("azerty") != hacher_mot_de_passe("azerty")


# --------------------------------------------------------------------
# ----------------------------CREATION DE COMPTE ---------------------
#----------------------------------------------------------------------


def test_creer_compte_existant(conn):
    #On vérifie que l'on ne peut pas créer deux comptes identique
    assert creer_compte(conn, "kenny", "k@mail.fr", "azerty") == True
    assert creer_compte(conn, "kenny", "k@mail.fr", "azerty") == False

# Un compte refusé ne doit pas laisser la transaction ouverte : sur le site, chaque clic
# ouvre une nouvelle connexion, qui serait bloquée (« database is locked »).
def test_creer_compte_existant_libere_la_base(conn):
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    assert conn.in_transaction == False

# Le mot de passe enregistre en base n'est jamais lisible en clair :
# on lit directement la colonne et on verifie que "azerty" n'y apparait pas puisqu'il est haché
def test_mot_de_passe_pas_en_clair(conn):
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    stocke = conn.execute("SELECT mot_de_passe FROM utilisateur").fetchone()[0]
    assert stocke != "azerty"

def test_meme_mot_de_passe_hash_differents(conn):
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    creer_compte(conn, "imam", "i@mail.fr", "azerty")
    lignes = conn.execute("SELECT mot_de_passe FROM utilisateur").fetchall()
    assert lignes[0][0] != lignes[1][0]


# ---------------------------------------------------------------
# se_connecter
# ---------------------------------------------------------------

# Bon pseudo + bon mot de passe -> connexion reussie avec l'id du compte
def test_connexion_ok(conn):
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    assert se_connecter(conn, "kenny", "azerty") == ("ok", 1)


# Bon pseudo mais mauvais mot de passe -> refus, et aucun id n'est renvoye
def test_connexion_mauvais_mot_de_passe(conn):
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    assert se_connecter(conn, "kenny", "faux") == ("mauvais_mdp", None)


# Pseudo qui n'existe pas dans la base -> "inconnu"
def test_connexion_pseudo_inconnu(conn):
    assert se_connecter(conn, "personne", "x") == ("inconnu", None)


# Tentative d'injection SQL dans le pseudo : grace a la requete parametree (?),
# le texte est traite comme un pseudo et pas comme du SQL.
# Sans protection, la requete deviendrait "WHERE pseudo = '' OR 1=1"
# et renverrait le premier compte de la base
def test_connexion_injection_sql(conn):
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    assert se_connecter(conn, "' OR 1=1 --", "x") == ("inconnu", None)


# ---------------------------------------------------------------
# Casse du pseudo : comportement actuel (verifie)
# ---------------------------------------------------------------

# Le pseudo tient compte des majuscules : "kenny" et "Kenny" sont deux comptes
# differents, et "KENNY" ne permet pas de se connecter au compte "kenny"
def test_pseudo_sensible_a_la_casse(conn):
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    assert creer_compte(conn, "Kenny", "k2@mail.fr", "azerty") == True
    assert se_connecter(conn, "KENNY", "azerty") == ("inconnu", None)


# ---------------------------------------------------------------
# Modification et suppression du compte
# ---------------------------------------------------------------

def test_modifier_mot_de_passe(conn):
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    _, id_kenny = se_connecter(conn, "kenny", "azerty")
    assert modifier_mot_de_passe(conn, id_kenny, "azerty", "nouveau") == True
    # L'ancien mot de passe ne marche plus, le nouveau oui
    assert se_connecter(conn, "kenny", "azerty") == ("mauvais_mdp", None)
    assert se_connecter(conn, "kenny", "nouveau") == ("ok", id_kenny)


def test_modifier_mot_de_passe_ancien_faux(conn):
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    _, id_kenny = se_connecter(conn, "kenny", "azerty")
    assert modifier_mot_de_passe(conn, id_kenny, "faux", "nouveau") == False
    assert se_connecter(conn, "kenny", "azerty") == ("ok", id_kenny)


def test_supprimer_compte_et_ses_notes(conn):
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    creer_compte(conn, "imam", "i@mail.fr", "azerty")
    _, id_kenny = se_connecter(conn, "kenny", "azerty")
    _, id_imam = se_connecter(conn, "imam", "azerty")
    conn.execute("INSERT INTO Serie (Titre) VALUES ('lost')")
    conn.execute("INSERT INTO Noter (fk_serie, fk_utilisateur, note) VALUES (1, ?, 5)", (id_kenny,))
    conn.execute("INSERT INTO Noter (fk_serie, fk_utilisateur, note) VALUES (1, ?, 2)", (id_imam,))

    assert supprimer_compte(conn, id_kenny, "azerty") == True
    assert se_connecter(conn, "kenny", "azerty") == ("inconnu", None)
    # Les notes de kenny ont disparu, celles d'imam sont toujours là
    notes = conn.execute("SELECT fk_utilisateur FROM Noter").fetchall()
    assert notes == [(id_imam,)]


def test_supprimer_compte_mauvais_mot_de_passe(conn):
    creer_compte(conn, "kenny", "k@mail.fr", "azerty")
    _, id_kenny = se_connecter(conn, "kenny", "azerty")
    assert supprimer_compte(conn, id_kenny, "faux") == False
    assert se_connecter(conn, "kenny", "azerty") == ("ok", id_kenny)
