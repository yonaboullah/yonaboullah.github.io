"""Projet 2, méthode 2 — Télécharger les lignes BRUTES (une ligne par entreprise) via l'API Huwise.

Source : API Huwise (anciennement Opendatasoft), jeu de données « economicref-france-sirene-v3 ».
Contrairement à la méthode 3 (où le serveur compte les entreprises), ici on récupère chaque
entreprise : une ligne = une entreprise, avec seulement les colonnes utiles.
L'agrégation (comptages, survie) se fait ensuite sur mon poste, avec p2_agreger_lignes.py.

Périmètre : Guadeloupe (département 971), siège de l'entreprise, créée du 01/01/2010 au
31/12/2025, entrepreneurs individuels (1000), sociétés commerciales (5xxx) et SCEA (6597).

Sortie : data/entreprises_lignes_brut.csv (séparateur « ; »), tel que renvoyé par l'API.
"""
import time
from pathlib import Path
import requests

DOSSIER = Path(__file__).resolve().parent / "data"
DOSSIER.mkdir(exist_ok=True)
SORTIE = DOSSIER / "entreprises_lignes_brut.csv"

API = ("https://public.opendatasoft.com/api/explore/v2.1/catalog/datasets/"
       "economicref-france-sirene-v3/exports/csv")

# Les 7 colonnes utiles, côté entreprise (unité légale)
CHAMPS = [
    "siren",
    "datecreationunitelegale",
    "datefermetureunitelegale",
    "etatadministratifunitelegale",
    "categoriejuridiqueunitelegale",
    "sectionunitelegale",
    "divisionunitelegale",
]
STATUTS = ('(categoriejuridiqueunitelegale="1000" or startswith(categoriejuridiqueunitelegale,"5") '
           'or categoriejuridiqueunitelegale="6597")')
FILTRES = ('codedepartementetablissement="971" and etablissementsiege="oui" '
           "and datecreationunitelegale>=date'2010-01-01' "
           f"and datecreationunitelegale<date'2026-01-01' and {STATUTS}")

params = {"select": ", ".join(CHAMPS), "where": FILTRES}

debut = time.time()
print("Téléchargement en cours…")
with requests.get(API, params=params, stream=True, timeout=600) as reponse:
    reponse.raise_for_status()  # arrête le script si l'API renvoie une erreur
    with open(SORTIE, "wb") as fichier:
        for morceau in reponse.iter_content(chunk_size=1 << 20):
            fichier.write(morceau)
duree = time.time() - debut

with open(SORTIE, encoding="utf-8-sig") as fichier:
    nb_lignes = sum(1 for _ in fichier) - 1  # moins la ligne d'en-têtes
print(f"{nb_lignes:,} entreprises téléchargées en {duree:.0f} secondes -> {SORTIE}".replace(",", " "))
