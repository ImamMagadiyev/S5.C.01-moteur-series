# SAE S5.C.01
# Nettoyage du texte, qui transforme un texte brut en liste de mots utiles.
# Le corpus et les requêtes passent par le même traitement, sinon rien ne correspond.

import re
import unicodedata


# Mots trop fréquents pour distinguer une série d'une autre
STOP_WORDS_FR = {
    "accord", "ai", "aller", "allez", "allons", "alors", "apres", "as",
    "assez", "au", "aussi", "aux", "avaient", "avait", "avant", "avec",
    "avez", "avoir", "avons", "bah", "ben", "bien", "bon", "ca",
    "car", "ce", "cela", "celle", "celles", "celui", "ces", "cet",
    "cette", "ceux", "chez", "chose", "comme", "comment", "dans", "de",
    "deja", "depuis", "des", "desole", "devez", "dire", "dis", "dit",
    "dois", "doit", "donc", "dont", "du", "elle", "elles", "encore",
    "entre", "est", "et", "etaient", "etait", "ete", "etes", "etre",
    "euh", "faire", "fais", "fait", "faut", "font", "hein", "ici",
    "il", "ils", "jamais", "je", "juste", "la", "le", "les",
    "leur", "leurs", "lui", "ma", "maintenant", "mais", "me", "meme",
    "merci", "mes", "moi", "mon", "ne", "non", "nos", "notre",
    "nous", "on", "ont", "ou", "ouais", "oui", "par", "parce",
    "pardon", "pas", "personne", "peu", "peut", "peuvent", "peux", "plus",
    "pour", "pourquoi", "pouvez", "pouvoir", "quand", "que", "quelque", "qui",
    "quoi", "rien", "sa", "sais", "sait", "sans", "savez", "savoir",
    "se", "sera", "seront", "ses", "sommes", "son", "sont", "sous",
    "suis", "sur", "ta", "te", "tes", "toi", "ton", "toujours",
    "tous", "tout", "toute", "toutes", "tres", "trop", "tu", "un",
    "une", "va", "vais", "vas", "vers", "veut", "veux", "voir",
    "vois", "vont", "vos", "votre", "voulez", "vouloir", "vous", "vraiment",
    "vu",
    # Fautes d'OCR pour les, lui et leur, que corriger_ocr ne répare pas en début de mot
    "ies", "iui", "ieur",
}

STOP_WORDS_EN = {
    "a", "about", "after", "again", "all", "am", "an", "and",
    "any", "are", "at", "be", "been", "before", "being", "between",
    "but", "can", "could", "did", "do", "does", "done", "down",
    "during", "each", "every", "for", "from", "gonna", "gotta", "had",
    "has", "have", "he", "her", "here", "hey", "him", "his",
    "hmm", "how", "huh", "i", "in", "into", "is", "it",
    "its", "just", "may", "me", "might", "more", "most", "must",
    "my", "never", "no", "nor", "not", "now", "of", "off",
    "oh", "ok", "okay", "on", "only", "or", "other", "our",
    "out", "over", "shall", "she", "should", "so", "some", "than",
    "that", "the", "their", "them", "then", "there", "these", "they",
    "this", "those", "to", "too", "uh", "under", "up", "us",
    "very", "wanna", "was", "we", "were", "what", "when", "where",
    "which", "who", "whom", "why", "will", "with", "without", "would",
    "yeah", "yep", "yes", "you", "your",
}

STOP_WORDS = STOP_WORDS_FR | STOP_WORDS_EN


# ----------------------------------
# Enlever les accents
# ----------------------------------
def supprimer_accents(texte):
    """
    Remplace les lettres accentuées par des lettres simples.
    """
    decompose = unicodedata.normalize("NFD", texte)
    resultat = ""
    for caractere in decompose:
        if unicodedata.category(caractere) != "Mn":
            resultat = resultat + caractere
    return resultat


# -------------------------------------
# Normaliser un titre tapé au clavier
# -------------------------------------
def normaliser_titre(saisie):
    """
    Met un titre sous la forme utilisée dans la base, par exemple greysanatomy.
    """
    return re.sub(r"[^a-z0-9]", "", supprimer_accents(saisie.lower()))


# Lettres minuscules, accents compris
MINUSCULES = "abcdefghijklmnopqrstuvwxyzàâäçéèêëîïôöùûüÿœæ"


# ----------------------------------
# Corriger un mot mal lu par l'OCR
# ----------------------------------
def corriger_mot_ocr(mot):
    """
    Remplace par un l les I majuscules mal lus par l'OCR, comme dans pIus ou EIIe.
    Un I qui touche une minuscule et n'est pas en première position devient un l.
    """
    # Les sigles au pluriel comme VIPs restent intacts, mais pas IIs qui veut dire Ils
    if mot.endswith("s") and mot[:-1].isupper() and mot[:-1].strip("I") != "":
        return mot

    lettres = list(mot)
    change = True
    while change:
        change = False
        for i in range(1, len(lettres)):
            if lettres[i] != "I":
                continue
            avant = lettres[i - 1]
            apres = ""
            if i + 1 < len(lettres):
                apres = lettres[i + 1]
            if avant in MINUSCULES or (apres != "" and apres in MINUSCULES):
                lettres[i] = "l"
                change = True
    return "".join(lettres)


# --------------------------------------------
# Corriger les fautes d'OCR de tout un texte
# --------------------------------------------
def corriger_ocr(texte):
    """
    Corrige chaque mot du texte.
    À faire avant de passer en minuscules, sinon on ne distingue plus I de i.
    """
    mots_corriges = []
    morceaux = re.split(r"([A-Za-zÀ-ÖØ-öø-ÿ]+)", texte)
    for morceau in morceaux:
        mots_corriges.append(corriger_mot_ocr(morceau))
    return "".join(mots_corriges)


# ----------------------------------------
# Nettoyer un texte (corpus et requêtes)
# ----------------------------------------
def nettoyer_texte(texte):
    """
    Transforme un texte brut en liste de mots utiles.
    """
    # Balises de mise en forme des sous-titres
    texte = re.sub(r"<[^>]*>", "", texte)
    texte = re.sub(r"\{[^}]*\}", " ", texte)

    texte = corriger_ocr(texte)
    texte = texte.lower()
    texte = supprimer_accents(texte)

    # Les numéros d'épisode reliaient toutes les séries qui ont une saison 3
    texte = re.sub(r"\b(\d{1,2}x\d{1,2}|s\d{1,2}e\d{1,2})\b", " ", texte)

    # Adresses des sites de sous-titrage
    texte = re.sub(r"[a-z0-9._-]+\.(com|fr|net|org)", " ", texte)

    texte = texte.replace("’", "'").replace("`", "'")

    # Ces mots sont retirés avant de couper sur l'apostrophe, sinon quelqu'un donnerait quelqu et un
    for mot_compose in ["aujourd'hui", "quelqu'un", "quelqu'une",
                        "d'accord", "jusqu'a", "lorsqu'", "puisqu'", "quoiqu'"]:
        texte = texte.replace(mot_compose, " ")

    # Élisions, l'attentat devient attentat
    texte = re.sub(r"\b[ldjnmtscqu]{1,2}'", " ", texte)
    # Élision mal lue par l'OCR, I'air veut dire l'air
    texte = re.sub(r"\bi'", " ", texte)

    # Pour goa'uld, on garde les morceaux et on ajoute aussi le mot collé goauld
    mot_colles = []
    for mot in re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)+", texte):
        mot_colles.append(mot.replace("'", ""))
    texte = texte + " " + " ".join(mot_colles)

    texte = re.sub(r"[^a-z0-9]", " ", texte)

    mots_utiles = []
    for mot in texte.split():

        if mot in STOP_WORDS:
            continue

        # Les nombres comme 42 ou 815 sont gardés, les mots de deux lettres non
        if mot.isdigit():
            if len(mot) >= 2:
                mots_utiles.append(mot)
        elif len(mot) > 2:
            mots_utiles.append(mot)

    return mots_utiles


# ---------------------------------------------------
# Compter les majuscules (repérer les noms propres)
# ---------------------------------------------------
def compter_majuscules(texte, majuscules, minuscules):
    """
    Compte pour chaque mot vu en milieu de phrase combien de fois il a une majuscule.
    Les débuts de phrase sont ignorés car tous les mots y ont une majuscule.
    À faire sur le texte brut, avant le passage en minuscules.
    """
    texte = re.sub(r"<[^>]*>", "", texte)
    texte = re.sub(r"\{[^}]*\}", " ", texte)
    texte = corriger_ocr(texte)

    debut_de_phrase = True
    # On découpe en mots et en signes de fin de phrase
    for morceau in re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ]+|[.!?…:-]", texte):
        if not morceau[0].isalpha():
            debut_de_phrase = True
            continue
        # Les sigles comme FBI ne sont pas comptés
        if not debut_de_phrase and len(morceau) > 2 and not morceau.isupper():
            mot = supprimer_accents(morceau.lower())
            if morceau[0].isupper():
                majuscules[mot] = majuscules.get(mot, 0) + 1
            else:
                minuscules[mot] = minuscules.get(mot, 0) + 1
        debut_de_phrase = False


# ----------------------------------------------
# Choisir les noms propres (majuscule >= 90 %)
# ----------------------------------------------
def choisir_noms_propres(majuscules, minuscules, seuil=0.9, nb_min=3):
    """
    Renvoie la liste triée des mots qui ont une majuscule au moins 90 % du temps.
    Scofield est retenu, Dieu (83 %) et Paris (76 %) ne le sont pas.
    Un mot vu moins de nb_min fois est ignoré.
    """
    noms = []
    for mot, nb_majuscules in majuscules.items():
        total = nb_majuscules + minuscules.get(mot, 0)
        if total >= nb_min and nb_majuscules / total >= seuil:
            noms.append(mot)
    return sorted(noms)
