"""Projet 2, méthode 2 — Agréger les lignes brutes : créations par année et par statut, survie.

Entrée : data/entreprises_lignes_brut.csv (créé par p2_telecharger_lignes.py), une ligne par entreprise.
Les règles sont celles de la partie Méthode : la survie à 5 ans se calcule sur les cohortes
2014 à 2020, et les entreprises cessées sans date de fermeture sont exclues de ce calcul.
"""
from pathlib import Path
import pandas as pd

DOSSIER = Path(__file__).resolve().parent / "data"
lignes = pd.read_csv(DOSSIER / "entreprises_lignes_brut.csv", sep=";", dtype=str)

# 1. Types et colonnes calculées
lignes["creation"] = pd.to_datetime(lignes["datecreationunitelegale"])
lignes["fermeture"] = pd.to_datetime(lignes["datefermetureunitelegale"])
lignes["annee"] = lignes["creation"].dt.year
lignes["statut"] = lignes["categoriejuridiqueunitelegale"].eq("1000").map(
    {True: "Entrepreneur individuel", False: "Société"})

# 2. Contrôles de qualité
print("Entreprises :", len(lignes))
print("Doublons de SIREN :", lignes["siren"].duplicated().sum())
print("Valeurs manquantes (siren, création, catégorie, état) :",
      int(lignes[["siren", "datecreationunitelegale", "categoriejuridiqueunitelegale",
                  "etatadministratifunitelegale"]].isna().sum().sum()))
cessee_sans_date = lignes["etatadministratifunitelegale"].eq("Cessée") & lignes["fermeture"].isna()
print("Cessées sans date de fermeture :", int(cessee_sans_date.sum()),
      "dont créées de 2014 à 2020 :", int((cessee_sans_date & lignes["annee"].between(2014, 2020)).sum()))

# 3. Créations par année et par statut
creations = pd.crosstab(lignes["annee"], lignes["statut"], margins=True, margins_name="Total")
print("\nCréations par année et par statut :\n", creations)

# 4. Survie à 5 ans : encore active au 31/12 de l'année de création + 5
cohortes = lignes[lignes["annee"].between(2014, 2020) & ~cessee_sans_date].copy()
cohortes["vivante"] = cohortes["fermeture"].isna() | (cohortes["fermeture"].dt.year > cohortes["annee"] + 5)
survie = cohortes.groupby("annee")["vivante"].mean().round(3)
print("\nSurvie à 5 ans par année de création :\n", survie)
print("Survie à 5 ans, toutes cohortes :", round(cohortes["vivante"].mean(), 3))
