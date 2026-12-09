# SAE S5.C.01
# Extrait les archives .zip du corpus dans data/sous-titres.
# Certaines archives en contiennent d'autres, on recommence donc tant qu'il reste à extraire.
# Lancement avec uv run scripts/preparation/extraction.py

import os
import zipfile

from moteur_series.config import CORPUS

print("Corpus :", CORPUS)

total = 0
erreurs = []

for passe in range(1, 6):

    archives = []
    for chemin, dossiers, fichiers in os.walk(CORPUS):
        for fichier in fichiers:
            if fichier.lower().endswith(".zip"):
                archives.append(os.path.join(chemin, fichier))

    extraites = 0
    for archive in archives:

        # Chaque archive est extraite dans un dossier du même nom
        destination = archive[:-4]

        # Une archive déjà extraite est ignorée, le script peut donc être relancé
        if os.path.exists(destination):
            continue

        try:
            zipfile.ZipFile(archive).extractall(destination)
            extraites = extraites + 1
        except Exception:
            if archive not in erreurs:
                erreurs.append(archive)

    print("Passe", passe, ":", extraites, "archives extraites")
    total = total + extraites

    if extraites == 0:
        break

print()
print("Total :", total, "archives extraites")
print("Archives illisibles :", len(erreurs))
for archive in erreurs:
    print("   ", archive)
