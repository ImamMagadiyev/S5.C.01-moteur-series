from moteur_series.traitement.texte import ( 
    supprimer_accents, normaliser_titre, corriger_mot_ocr, nettoyer_texte)

def test_supprimer_accents():
    assert supprimer_accents("éàç") == "eac"
    assert supprimer_accents("ÉÀÇ") == "EAC"
    assert supprimer_accents("abc") == "abc"
    assert supprimer_accents("Éléphant ça") == "Elephant ca"

def test_normaliser_titre_apostrophe_and_espace():
    assert normaliser_titre("Grey's Anatomy") == "greysanatomy"
    assert normaliser_titre("PRISON BREAK") =="prisonbreak"

def test_ocr_double_correction():
    assert corriger_mot_ocr("EIIe") == "Elle"
    assert corriger_mot_ocr("MRIs") == "MRIs"
    assert corriger_mot_ocr("pIus") == "plus"
    assert corriger_mot_ocr("IIs") =="Ils"

def test_nettoyer_texte():
    assert nettoyer_texte("Le vampire du lycée") == ["vampire", "lycee"]
    assert nettoyer_texte("") == []
    
    ##les nb de saisons ainsi que d'episodes sont supprimer dans le nettoyages
def test_nettoyage_saisonEpiso():
    assert nettoyer_texte("Episode 3x02") == ["episode"]
    assert "s03e01" not in nettoyer_texte("Episode s03e01")

