# SAE S5.C.01
# Lecture des fichiers de sous-titres (.srt).
# On gère l'encodage, on garde les répliques et on détecte la langue.

import codecs
import re


# Une ligne qui contient un de ces mots est un crédit de sous-titrage
MOTS_CREDITS = [
    ".com", ".net", ".org", "forom", "presynchro", "relecture",
    "soustitre", "sous-titre", "subtitle", "synchro", "traduction",
    "transcript", "www.",
    # Sociétés de sous-titrage qui signent chaque épisode.
    # Sans elles, Les Soprano et Friends se ressemblaient par leurs crédits.
    "titrage", "titra film", "sdi media",
]

# Crédit abrégé en début de ligne, comme Trad par Travis ou Sync by fant0m.
# Le mot doit être suivi de deux-points, par ou by pour ne pas jeter une vraie réplique.
DEBUT_CREDIT = re.compile(
    r"^(<[^>]*>|\{[^}]*\}|\W)*"
    r"(trad|synch?|resynch?|corrections?|relu|adapt|ripped|encoded|subs?)"
    r"\s*(:|par\b|by\b)",
    re.IGNORECASE,
)

# Une ligne qui commence ou finit par une de ces marques est une chanson.
# L'astérisque n'en fait pas partie car certains fichiers l'utilisent pour de vraies répliques.
MARQUES_CHANSON = "#♪♫¶"

# Mots-outils très fréquents propres à chaque langue, utilisés pour la détecter
MOTS_FRANCAIS = {
    "le", "la", "les", "et", "est", "je", "tu", "vous", "pas", "une",
    "des", "que", "qui", "ce", "il", "elle", "nous", "pour", "dans", "mais",
    "avec", "suis", "oui", "non", "sur",
}

MOTS_ANGLAIS = {
    "the", "and", "you", "is", "to", "of", "it", "that", "what", "this",
    "with", "for", "are", "was", "have", "not", "just", "my", "your", "he",
    "she", "we", "yes", "no", "do",
}


# --------------------------------------------
# Lire un fichier quel que soit son encodage
# --------------------------------------------
def lire_fichier(chemin_fichier):
    """
    Lit un fichier de sous-titres en UTF-16, UTF-8 ou cp1252.
    """
    with open(chemin_fichier, "rb") as fichier:
        contenu = fichier.read()

    # Un fichier UTF-16 commence par une marque spéciale
    if contenu.startswith(codecs.BOM_UTF16_LE) or contenu.startswith(codecs.BOM_UTF16_BE):
        return contenu.decode("utf-16", errors="ignore")

    # UTF-8 est essayé avant cp1252, car cp1252 accepte presque tout et abîmerait les accents
    try:
        return contenu.decode("utf-8-sig")
    except UnicodeDecodeError:
        return contenu.decode("cp1252", errors="ignore")


# ----------------------------------
# Reconnaître une ligne de crédit
# ----------------------------------
def est_un_credit(ligne):
    """
    Renvoie True si la ligne est un crédit de sous-titrage et non une réplique.
    """
    ligne_minuscule = ligne.lower()
    for mot in MOTS_CREDITS:
        if mot in ligne_minuscule:
            return True
    if DEBUT_CREDIT.match(ligne):
        return True
    return False


# -----------------------------------
# Reconnaître une parole de chanson
# -----------------------------------
def est_une_chanson(ligne):
    """
    Renvoie True si la ligne commence ou finit par une marque de chanson.
    """
    texte = re.sub(r"<[^>]*>|\{[^}]*\}", "", ligne).strip()
    if texte == "":
        return False
    return texte[0] in MARQUES_CHANSON or texte[-1] in MARQUES_CHANSON


# ----------------------------------
# Garder seulement les répliques
# ----------------------------------
def extraire_repliques(contenu):
    """
    Renvoie le texte d'un épisode sans les numéros, les horaires, les crédits et les chansons.
    """
    repliques = []
    for ligne in contenu.splitlines():
        ligne = ligne.strip()
        if ligne == "":
            continue
        if ligne.isdigit():
            continue
        if "-->" in ligne:
            continue
        if est_un_credit(ligne):
            continue
        if est_une_chanson(ligne):
            continue
        repliques.append(ligne)

    return " ".join(repliques)


# ----------------------------------
# Deviner la langue d'un épisode
# ----------------------------------
def detecter_langue(texte):
    """
    Renvoie vf, vo ou None si la langue n'est pas reconnue.
    On lit le texte car les noms de dossiers sont souvent faux.
    """
    mots = re.findall(r"[a-z]+", texte.lower())
    if len(mots) < 100:
        return None

    nb_francais = 0
    nb_anglais = 0
    for mot in mots:
        if mot in MOTS_FRANCAIS:
            nb_francais = nb_francais + 1
        if mot in MOTS_ANGLAIS:
            nb_anglais = nb_anglais + 1

    # Il faut au moins 10 % de mots-outils et deux fois plus que l'autre langue
    if nb_francais > 0.10 * len(mots) and nb_francais > 2 * nb_anglais:
        return "vf"
    if nb_anglais > 0.10 * len(mots) and nb_anglais > 2 * nb_francais:
        return "vo"
    return None
