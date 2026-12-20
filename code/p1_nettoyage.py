"""Projet 1 — Nettoyage des données brutes du chlordécone.

Entrée : data/chlordecone_brut.csv (créé par p1_telecharger_brut.py)
Sortie, dans le dossier "data" à côté de ce script :
  - chlordecone_resultats.xlsx : tableau nettoyé, lisible dans Excel (un onglet par vue)
  - chlordecone_agregats.json  : totaux par année et par commune, utilisés par l'analyse
"""
import json
from pathlib import Path
import pandas as pd

DOSSIER = Path(__file__).resolve().parent / "data"
LIMITE = 0.1  # limite de qualité réglementaire, en µg/L

# --- 1. Lire le fichier brut, en gardant tout en texte -----------------------
brut = pd.read_csv(DOSSIER / "chlordecone_brut.csv", sep=";", dtype=str)
print(f"Lignes du fichier brut : {len(brut)}")

# --- 2. Garder les 5 colonnes utiles ------------------------------------------
df = brut[["code_prelevement", "date_prelevement", "code_commune", "nom_commune",
           "resultat_alphanumerique"]].copy()

# --- 3. Retirer Saint-Barthélemy (977) et Saint-Martin (978) ------------------
avant = len(df)
df = df[df["code_commune"].str.startswith("971")]
print(f"Saint-Martin et Saint-Barthélemy retirés : {avant - len(df)}")


# --- 4. Lire le résultat du laboratoire --------------------------------------
def lire_resultat(texte: str):
    """'<0,03' -> non détecté, seuil 0.03 ; '0,12' -> détecté, 0.12 ; 'N.M.' -> None."""
    t = texte.replace(",", ".")
    if t.startswith("<"):
        return {"det": False, "valeur": 0.0, "lq": float(t[1:])}
    try:
        return {"det": True, "valeur": float(t), "lq": None}
    except ValueError:
        return None  # non mesurable


lu = df["resultat_alphanumerique"].map(lire_resultat)
print(f"Résultats non mesurables (N.M.) retirés : {lu.isna().sum()}")
df = df[lu.notna()].join(pd.DataFrame(lu.dropna().tolist(), index=lu.dropna().index))

# --- 5. Supprimer les doublons : on garde le résultat le plus précis ----------
avant = len(df)
df = (df.assign(precision=df["lq"].fillna(0))
        .sort_values("precision")
        .drop_duplicates("code_prelevement", keep="first"))
print(f"Doublons de prélèvement retirés : {avant - len(df)}")


# --- 6. Statut de chaque analyse ----------------------------------------------
def statut(r):
    if r["valeur"] > LIMITE:
        return "dépasse la limite"
    if not r["det"] and r["lq"] > LIMITE:
        return "non concluant"  # seuil du laboratoire au-dessus de la limite
    return "détecté sous la limite" if r["det"] else "non détecté"


df["statut"] = df.apply(statut, axis=1)
df["annee"] = df["date_prelevement"].str[:4]
print(f"Analyses conservées : {len(df)}")
print(df["statut"].value_counts().to_string())

# --- 7. Tables de synthèse -----------------------------------------------------
par_annee = df.groupby("annee").agg(
    n=("valeur", "size"), det=("det", "sum"),
    ge03=("valeur", lambda v: (v >= 0.03).sum()),
    over=("statut", lambda v: (v == "dépasse la limite").sum()),
    non_concluant=("statut", lambda v: (v == "non concluant").sum()),
    max=("valeur", "max"))
par_commune = df.groupby("nom_commune").agg(
    n=("valeur", "size"), det=("det", "sum"),
    ge03=("valeur", lambda v: (v >= 0.03).sum()),
    over=("statut", lambda v: (v == "dépasse la limite").sum()), max=("valeur", "max"))
depass = df[df["statut"] == "dépasse la limite"].sort_values("date_prelevement")

json.dump({
    "par_annee": par_annee.to_dict(orient="index"),
    "par_commune": par_commune.to_dict(orient="index"),
    "depassements": depass.assign(date=depass["date_prelevement"].str[:10])
                          [["date", "nom_commune", "valeur"]].values.tolist(),
}, open(DOSSIER / "chlordecone_agregats.json", "w", encoding="utf-8"),
    ensure_ascii=False, default=float)

# --- 8. Version lisible : un fichier Excel avec un onglet par tableau ---------
detail = (df.assign(date=df["date_prelevement"].str[:10])
            [["code_prelevement", "date", "code_commune", "nom_commune",
              "resultat_alphanumerique", "valeur", "statut"]]
            .rename(columns={"nom_commune": "commune", "resultat_alphanumerique": "resultat_labo",
                             "valeur": "valeur_ug_L"})
            .sort_values("date"))
tables = {
    "Analyses": detail,
    "Par année": par_annee.rename_axis("annee").reset_index(),
    "Par commune": par_commune.rename_axis("commune").reset_index().sort_values("over", ascending=False),
    "Dépassements": detail[detail["statut"] == "dépasse la limite"],
}
try:
    with pd.ExcelWriter(DOSSIER / "chlordecone_resultats.xlsx") as xl:
        for nom, t in tables.items():
            t.to_excel(xl, sheet_name=nom, index=False)
    print(f"Fichier Excel créé : {DOSSIER / 'chlordecone_resultats.xlsx'}")
except ImportError:  # openpyxl absent : on écrit des CSV lisibles par Excel
    for nom, t in tables.items():
        t.to_csv(DOSSIER / f"chlordecone_{nom.lower().replace(' ', '_')}.csv",
                 sep=";", decimal=",", index=False, encoding="utf-8-sig")
    print(f"Fichiers CSV créés dans {DOSSIER} (pour un fichier Excel : pip install openpyxl)")
