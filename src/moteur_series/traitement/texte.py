# SAE S5.C.01
# Nettoyage du texte transforme un texte brut en liste de mots utiles
# Utilise pour le corpus (scripts/preparation/nettoyage.py) et pour les requetes
# de recherche les deux doivent subir exactement le meme traitement 

import re 
import unicodedata


# Mots trop frequents pour distinguer une serie d'une autre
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
    # Fautes d'OCR en debut de mot (l lu comme I) que corriger_ocr ne repare pas
    # exprès, pour ne pas abimer Italie, Igor... : Ies = les, Iui = lui, Ieur = leur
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
# Fonction pour enlever les accents 
# ----------------------------------
def supprimer_accents(texte):
    """
    Transforme les lettres accentuées en lettres simples
    """
    decompose = unicodedata.normalize("NFD", texte)
    resultat = ""
    for caractere in decompose:
        if unicodedata.category(caractere) != "Mn": # Mn = accent
            resultat = resultat + caractere
    return resultat


# ----------------------------------
# Titre tape par l'utilisateur
# ----------------------------------
def normaliser_titre(saisie):
    """
    Met un titre tape au clavier sous la forme des titres de la base :
    colle, en minuscules, sans accents. "Grey's Anatomy" -> "greysanatomy"
    """
    return re.sub(r"[^a-z0-9]", "", supprimer_accents(saisie.lower()))


# ----------------------------------
# Correction des fautes d'OCR (l lu comme I)
# ----------------------------------

# Lettres minuscules, accents compris : sert a corriger_ocr
MINUSCULES = "abcdefghijklmnopqrstuvwxyzàâäçéèêëîïôöùûüÿœæ"


def corriger_mot_ocr(mot):
    """
    Corrige un mot passe par OCR : le logiciel a lu le l minuscule comme un I
    majuscule ("EIIe", "pIus", "MuIder"). Un I majuscule qui n'est pas la
    premiere lettre et qui touche une minuscule devient un l.
    On recommence tant qu'il y a des changements : "EIIe" -> "EIle" -> "Elle"
    """
    # Sigle au pluriel (MRIs, VIPs, OVNIs) : tout en majuscules sauf le s final.
    # Mais "IIs" (que des I) n'est pas un sigle, c'est "Ils" mal lu
    if mot.endswith("s") and mot[:-1].isupper() and mot[:-1].strip("I") != "":
        return mot

    lettres = list(mot)
    change = True
    while change:
        change = False
        for i in range(1, len(lettres)):      # 1 : on ne touche jamais la 1re lettre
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


def corriger_ocr(texte):
    """
    Applique corriger_mot_ocr a chaque mot du texte
    A faire AVANT de passer en minuscules : apres, on ne distingue plus I de i
    """
    mots_corriges = []
    morceaux = re.split(r"([A-Za-zÀ-ÖØ-öø-ÿ]+)", texte)
    for morceau in morceaux:
        mots_corriges.append(corriger_mot_ocr(morceau))
    return "".join(mots_corriges)


# ----------------------------------
# Nettoyage complet (corpus ET requetes)
# ----------------------------------
def nettoyer_texte(texte):
    """
    Transforme un texte brut en une liste de mots utiles
    """

    # Enlever les balises <i>, </i> et {\an8}
    texte = re.sub(r"<[^>]*>", "", texte)
    texte = re.sub(r"\{[^}]*\}", " ", texte)

    # Reparer les fautes d'OCR (pIus -> plus) AVANT les minuscules
    texte = corriger_ocr(texte)

    # Miniscules, puis suppression des accents
    texte = texte.lower()
    texte = supprimer_accents(texte)

    # Enlever les numeros d'episode (3x02, s03e01) : les titres d'episode ecrits
    # dans les sous-titres ("3x02 - La ballerine en verre") reliaient toutes les
    # series qui ont une saison 3
    texte = re.sub(r"\b(\d{1,2}x\d{1,2}|s\d{1,2}e\d{1,2})\b", " ", texte)

    # Enlever les adresses des teams de sous-titrage
    texte = re.sub(r"[a-z0-9._-]+\.(com|fr|net|org)", " ", texte)

    # Uniformiser les apostrophes
    texte = texte.replace("\u2019", "'").replace("`", "'")

    # Enlever les mots composes AVANT de couper sur l'apostrophe
    # sinon "quelqu'un" donnerait les faut mots "quelqu" et "un"
    for mot_compose in ["aujourd'hui", "quelqu'un", "quelqu'une",
                        "d'accord", "jusqu'a", "lorsqu'", "puisqu'", "quoiqu'"]:
        texte = texte.replace(mot_compose, " ")

    # Couper les elisions : l'attentat -> attentat
    texte = re.sub(r"\b[ldjnmtscqu]{1,2}'", " ", texte)
    # Elision passee par OCR : I'air (= l'air) -> air ; en anglais, I'm, I've
    # donnent "m", "ve", jetes ensuite car trop courts
    texte = re.sub(r"\bi'", " ", texte)

    # Apostrophes restantes, a l'interieur d'un mot 
    # On garde les morceaux 
    mot_colles = []
    for mot in re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)+", texte):
        mot_colles.append(mot.replace("'", ""))
    texte = texte + " " + " ".join(mot_colles)

    # Ne garder que les lettres et les chiffres
    texte = re.sub(r"[^a-z0-9]", " ", texte)

    # garder les mots utiles
    mots_utiles = []
    for mot in texte.split():

        if mot in STOP_WORDS:
            continue

        if mot.isdigit():
            if len(mot) >= 2:        # on garde 42, 815, 1976
                mots_utiles.append(mot)
        elif len(mot) > 2:
            mots_utiles.append(mot)

    return mots_utiles


# -------------------------------------------------------
# Reperer les noms propres (pour la recommandation)
# -------------------------------------------------------
def compter_majuscules(texte, majuscules, minuscules):
    """
    Pour chaque mot vu au MILIEU d'une phrase, compte combien de fois il a
    une majuscule et combien de fois il n'en a pas
    En debut de phrase, tous les mots ont une majuscule : on ne les compte pas
    Les deux dictionnaires {mot: nombre} se remplissent episode apres episode
    A faire sur le texte brut : nettoyer_texte met tout en minuscules
    """
    texte = re.sub(r"<[^>]*>", "", texte)
    texte = re.sub(r"\{[^}]*\}", " ", texte)
    texte = corriger_ocr(texte)       # sinon "EIIe" compterait comme un nom

    debut_de_phrase = True
    # on decoupe en mots ET en ponctuation de fin de phrase (. ! ? … : -)
    for morceau in re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ]+|[.!?…:-]", texte):
        if not morceau[0].isalpha():
            debut_de_phrase = True
            continue
        # isupper : on ignore les sigles tout en majuscules (FBI, CIA)
        if not debut_de_phrase and len(morceau) > 2 and not morceau.isupper():
            mot = supprimer_accents(morceau.lower())
            if morceau[0].isupper():
                majuscules[mot] = majuscules.get(mot, 0) + 1
            else:
                minuscules[mot] = minuscules.get(mot, 0) + 1
        debut_de_phrase = False


def choisir_noms_propres(majuscules, minuscules, seuil=0.9, nb_min=3):
    """
    Un mot est un nom propre s'il a une majuscule au milieu d'une phrase
    au moins 90 % du temps : Scofield (567 fois sur 567), mais pas Dieu
    (19 286 sur 23 306, soit 83 %) ni Paris (76 %)
    Un mot vu moins de nb_min fois est ignore : pas assez d'indices
    Renvoie la liste triee des noms propres
    """
    noms = []
    for mot, nb_majuscules in majuscules.items():
        total = nb_majuscules + minuscules.get(mot, 0)
        if total >= nb_min and nb_majuscules / total >= seuil:
            noms.append(mot)
    return sorted(noms)
