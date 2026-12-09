from moteur_series.traitement.sous_titres import (
    lire_fichier, est_un_credit, est_une_chanson, extraire_repliques, detecter_langue,
)

# Le corpus melange plusieurs encodages : on ecrit "Il a été" en UTF-8, UTF-8 avec BOM,
# cp1252 (Windows) et UTF-16, et on doit toujours relire le meme texte, accents compris.
# tmp_path est un dossier temporaire fourni par pytest
def test_lire_fichier_tous_encodages(tmp_path):
    for encodage in ["utf-8", "utf-8-sig", "cp1252", "utf-16"]:
        chemin = tmp_path / ("episode_" + encodage + ".srt")
        chemin.write_bytes("Il a été".encode(encodage))
        assert lire_fichier(chemin) == "Il a été"


# Les adresses de site et credits sont reconnus,
# mais replique normale ne l'est pas
def test_est_un_credit():
    assert est_un_credit("www.addic7ed.com") == True
    assert est_un_credit("Trad : Travis") == True
    assert est_un_credit("<i>Sync by fant0m</i>") == True
    assert est_un_credit("TVS - TITRA FILM") == True
    assert est_un_credit("SDI Media Group") == True
    assert est_un_credit("<i>Sous-titrage</i> :") == True
    assert est_un_credit("Bonjour Marie") == False


# Une ligne qui commence ou finit par # ou ♪ sont des chansons, meme entouree
# de balises <i> ou {\an8}. Un # au milieu ("#1") ou une ligne vide n'en est pas une
def test_est_une_chanson():
    assert est_une_chanson("♪ Never lonely ♪") == True
    assert est_une_chanson("<i># I am lonely #</i>") == True
    assert est_une_chanson(r"{\an8}♪ la la") == True
    assert est_une_chanson("Il est #1") == False
    # l'asterisque n'est pas une marque de chanson : vraie replique dans lost
    assert est_une_chanson("*S'il te plait Jin, parle-moi.") == False
    assert est_une_chanson("Bonjour") == False
    assert est_une_chanson("") == False

# Mini fichier pour tester la fonctions extraire_repliques
# Seules les repliques doivent rester, collees en une seule chaine
def test_extraire_repliques():
    srt = (
        "1\n00:00:01,000 --> 00:00:02,000\nBonjour Marie.\n\n"
        "2\n00:00:03,000 --> 00:00:04,000\n♪ la la la ♪\n\n"
        "3\n00:00:05,000 --> 00:00:06,000\nTrad : Travis\n\n"
        "4\n00:00:07,000 --> 00:00:08,000\nTu viens ?\nOui.\n"
    )
    assert extraire_repliques(srt) == "Bonjour Marie. Tu viens ? Oui."

# ON VA TESTER LE DETECTEUR DE LANGUES
FRANCAIS = "je suis dans la maison avec elle et nous mangeons " * 12   # 120 mots
ANGLAIS = "i am in the house with you and we are eating " * 12          # 132 mots

# Un texte assez long en francais RENVOIE "vf", en anglais renvoie "vo"
def test_detecter_langue_vf_vo():
    assert detecter_langue(FRANCAIS) == "vf"
    assert detecter_langue(ANGLAIS) == "vo"


# On renvoie None quand on ne peut pas decider :
# par ex , moins de 100 mots, ou moitie-moitie
def test_detecter_langue_indecidable():
    assert detecter_langue("je suis la " * 33) == None       # 99 mots : trop court
    assert detecter_langue("zut " * 150) == None             # langue inconnue
    assert detecter_langue(FRANCAIS[:250] + ANGLAIS[:230]) == None   # melange