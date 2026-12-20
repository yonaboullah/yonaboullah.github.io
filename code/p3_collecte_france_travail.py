"""Projet 3 — Collecte : offres « data analyst » publiées sur France Travail.

Étape 1 : récupérer les numéros d'offres de la recherche (20 par page).
Étape 2 : lire le détail de chaque offre (JSON) : intitulé, contrat, expérience,
          salaire, lieu, description.
Étape 3 : détecter les outils cités avec des expressions régulières.
Pour un usage régulier, l'API officielle « Offres d'emploi » (francetravail.io,
compte gratuit) donne les mêmes champs.
"""
import re
import time
import json
import requests
import pandas as pd

BASE = "https://candidat.francetravail.fr"
s = requests.Session()
s.headers["User-Agent"] = "portfolio-data-analyst (projet personnel)"

# --- 1. Numéros d'offres ---------------------------------------------------
ids = []
html = s.get(f"{BASE}/offres/emploi/data-analyst/s28m18").text
ids += re.findall(r"detail/([0-9A-Z]{6,8})", html)
for debut in range(20, 440, 20):
    page = s.get(f"{BASE}/offres/emploi.rechercheoffre:afficherplusderesultats/"
                 f"{debut}-{debut + 19}/0?t:ac=data-analyst/s28m18",
                 headers={"X-Requested-With": "XMLHttpRequest"}).text
    ids += re.findall(r"detail/([0-9A-Z]{6,8})", page)
    time.sleep(0.3)
ids = list(dict.fromkeys(ids))
print(len(ids), "offres")

# --- 2. Détail de chaque offre --------------------------------------------
offres = []
for i in ids:
    offres.append(s.get(f"{BASE}/api-descriptifoffre/offre/{i}").json())
    time.sleep(0.2)
df = pd.json_normalize(offres)
df = df[df["intituleOffre"].str.contains(
    r"data|donn[ée]|analys|\bBI\b|décisionnel|business intelligence|reporting", case=False, regex=True)]

# --- 3. Variables d'analyse -------------------------------------------------
OUTILS = {
    "SQL": r"\bsql\b|postgre|mysql|t-sql|pl/sql|nosql", "Python": r"python|pandas",
    "Excel": r"\bexcel\b", "Power BI": r"power\s?bi|powerbi|\bdax\b",
    "Tableau": r"\bTableau\b(?! de| croisé)|tableau software",  # sensible à la casse
    "R": r"(?:^|[\s,/(])R(?=[\s,/).;]|$)(?!&)", "Statistiques": r"statisti",
    "Anglais": r"anglais|english", "ETL/ELT": r"\betl\b|\belt\b|talend|alteryx|ssis|airflow",
}
SENSIBLE = {"Tableau", "R"}
texte = df["intituleOffre"].fillna("") + " " + df["descriptif"].fillna("")
for outil, motif in OUTILS.items():
    df[outil] = texte.str.contains(motif, case=outil in SENSIBLE, regex=True)


def niveau(exp: str) -> str:
    if not isinstance(exp, str):
        return "Non précisé"
    if exp.startswith(("Débutant", "0 An")):
        return "Débutant accepté"
    m = re.match(r"(\d+) (An|Mois)", exp)
    if not m:
        return "Non précisé"
    annees = int(m[1]) / (12 if m[2] == "Mois" else 1)
    return "1-2 ans" if annees <= 2 else "3-4 ans" if annees < 5 else "5 ans et +"


def salaire_annuel(txt):
    m = re.search(r"(Annuel|Mensuel|Horaire) de ([\d.]+) Euros(?: à ([\d.]+) Euros)?", txt or "")
    if not m:
        return None
    bas, haut = float(m[2]), float(m[3] or m[2])
    v = (bas + haut) / 2 * {"Annuel": 1, "Mensuel": 12, "Horaire": 1607}[m[1]]
    return v if 15_000 <= v <= 200_000 else None


df["niveau"] = df["experienceProfil.experience"].map(niveau)
df["contrat"] = df["syntheseContrat"].str.split(" - ").str[0]
df["salaire"] = df["salaire"].map(salaire_annuel)
df.to_csv("data/offres_detail.csv", index=False)
print(df[list(OUTILS)].mean().sort_values(ascending=False).round(2))
