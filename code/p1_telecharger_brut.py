"""Projet 1 — Télécharger les données BRUTES du contrôle sanitaire (Hub'eau), sans aucune transformation.

Une ligne = une analyse de chlordécone faite sur l'eau du robinet en Guadeloupe
(Saint-Martin et Saint-Barthélemy compris, comme dans l'API).
Sortie, dans un dossier "data" à côté de ce script :
  - chlordecone_brut.csv  (le fichier tel que Hub'eau le fournit)
  - chlordecone_brut.xlsx (le même tableau, à ouvrir dans Excel)
"""
from pathlib import Path
import pandas as pd

DOSSIER = Path(__file__).resolve().parent / "data"
DOSSIER.mkdir(exist_ok=True)

URL = ("https://hubeau.eaufrance.fr/api/v1/qualite_eau_potable/resultats_dis.csv"
       "?code_departement=971&code_parametre=1866&size=5000")

# Hub'eau renvoie un CSV séparé par des points-virgules ; on garde tout en texte
# pour ne rien modifier (ex. « <0,03 » reste « <0,03 »).
brut = pd.read_csv(URL, sep=";", dtype=str)
print(f"{brut.shape[0]} lignes et {brut.shape[1]} colonnes téléchargées")
print("Première analyse :", brut["date_prelevement"].min()[:10],
      "| Dernière analyse :", brut["date_prelevement"].max()[:10])

brut.to_csv(DOSSIER / "chlordecone_brut.csv", sep=";", index=False, encoding="utf-8-sig")
try:
    brut.to_excel(DOSSIER / "chlordecone_brut.xlsx", index=False)
    print(f"Fichiers créés dans {DOSSIER} : chlordecone_brut.csv et chlordecone_brut.xlsx")
except ImportError:
    print(f"Fichier créé dans {DOSSIER} : chlordecone_brut.csv (pour l'Excel : pip install openpyxl)")
