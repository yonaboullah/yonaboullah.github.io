"""Projet 2 — Télécharger les données BRUTES de la base Sirene (INSEE), sans aucune transformation.

Source : API Huwise (anciennement Opendatasoft), jeu de données « economicref-france-sirene-v3 ».
Le serveur compte lui-même les entreprises : une ligne = un groupe d'entreprises qui ont
la même année de création (yc), la même année de fermeture (yf), le même secteur,
la même activité ou le même statut juridique (dim) et le même état (e), avec leur nombre (n).

Périmètre : siège de l'entreprise, créée du 01/01/2010 au 31/12/2025, entrepreneurs
individuels (1000), sociétés commerciales (5xxx) et SCEA (6597).

Sortie, dans un dossier "data" à côté de ce script, pour chaque requête :
  - entreprises_brut_<nom>.json : la réponse de l'API telle quelle
  - entreprises_brut_<nom>.csv  : le même tableau, lisible dans Excel
  - entreprises_brut.xlsx       : tous les tableaux, un onglet par requête
"""
import json
import time
from pathlib import Path
import requests
import pandas as pd

DOSSIER = Path(__file__).resolve().parent / "data"
DOSSIER.mkdir(exist_ok=True)

API = ("https://public.opendatasoft.com/api/explore/v2.1/catalog/datasets/"
       "economicref-france-sirene-v3/exports/json")
STATUTS = ('(categoriejuridiqueunitelegale="1000" or startswith(categoriejuridiqueunitelegale,"5") '
           'or categoriejuridiqueunitelegale="6597")')


def requete(dimension: str, territoire: str = "971", debut: int = 2010, fin: int = 2026):
    """Interroge l'API et renvoie la réponse brute (liste de lignes), sans la modifier."""
    if territoire == "hexagone":  # France hors Outre-mer : départements 97x exclus
        lieu = 'not startswith(codedepartementetablissement,"97")'
    else:
        lieu = f'codedepartementetablissement="{territoire}"'
    params = {
        "select": "count(*) as n",
        "where": (f"{lieu} and etablissementsiege=\"oui\" "
                  f"and datecreationunitelegale>=date'{debut}-01-01' "
                  f"and datecreationunitelegale<date'{fin}-01-01' and {STATUTS}"),
        "group_by": (f"year(datecreationunitelegale) as yc, year(datefermetureunitelegale) as yf, "
                     f"{dimension} as dim, etatadministratifunitelegale as e"),
    }
    reponse = requests.get(API, params=params, timeout=600)
    reponse.raise_for_status()  # arrête le script si l'API renvoie une erreur
    return reponse.text


# nom du fichier : (champ Sirene regroupé, territoire, première année, année de fin exclue)
REQUETES = {
    "secteurs":   ("sectionunitelegale", "971", 2010, 2026),            # 21 grands secteurs NAF
    "activites":  ("divisionunitelegale", "971", 2010, 2026),           # activités : groupes NAF (3e niveau)
    "statut":     ("categoriejuridiqueunitelegale", "971", 2010, 2026),
    "martinique": ("categoriejuridiqueunitelegale", "972", 2014, 2021),  # comparaison, cohortes 2014-2020
    "hexagone":   ("categoriejuridiqueunitelegale", "hexagone", 2014, 2021),
}

tables = {}
t0 = time.time()
for nom, (dimension, territoire, debut, fin) in REQUETES.items():
    print(f"Requête « {nom} » en cours…")
    texte = requete(dimension, territoire, debut, fin)
    (DOSSIER / f"entreprises_brut_{nom}.json").write_text(texte, encoding="utf-8")
    df = pd.DataFrame(json.loads(texte), dtype=object)  # valeurs gardées telles quelles (2014 reste 2014)
    df.to_csv(DOSSIER / f"entreprises_brut_{nom}.csv", sep=";", index=False, encoding="utf-8-sig")
    tables[nom] = df
    total = f"{int(df['n'].sum()):,}".replace(",", " ")
    print(f"  {len(df)} lignes, {df.shape[1]} colonnes, {total} entreprises au total")

duree = time.time() - t0
print(f"\nDurée des 5 téléchargements : {duree:.0f} secondes")

# --- Contrôles, sans rien modifier -------------------------------------------
act = tables["activites"]
print("\nAperçu du fichier des activités (5 premières lignes) :")
print(act.head().to_string(index=False))
sans_date = act[act["yf"].isna() & (act["e"] != "Active")]
print(f"\nValeurs possibles de l'état (e) : {sorted(act['e'].dropna().unique())}")
print(f"Entreprises cessées sans date de fermeture : {int(sans_date['n'].sum())}")
print(f"  dont créées de 2014 à 2020 : "
      f"{int(sans_date.loc[sans_date['yc'].between(2014, 2020), 'n'].sum())}")

try:
    with pd.ExcelWriter(DOSSIER / "entreprises_brut.xlsx") as xl:
        for nom, df in tables.items():
            df.to_excel(xl, sheet_name=nom, index=False)
    print(f"\nFichiers créés dans {DOSSIER} : JSON, CSV et entreprises_brut.xlsx")
except ImportError:
    print(f"\nFichiers JSON et CSV créés dans {DOSSIER} (pour l'Excel : pip install openpyxl)")
