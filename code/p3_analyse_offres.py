"""Projet 3 — Ce que les recruteurs demandent vraiment aux data analysts.

Entrée : data/offres_agregats.json (produit par p3_collecte_france_travail.py)
Sortie : chiffres clés + graphique des outils + tables CSV pour R et SQL
"""
import json
import pandas as pd
import matplotlib.pyplot as plt
from style import appliquer, FRAMBOISE, GRIS, ENCRE2

appliquer()
d = json.load(open("data/offres_agregats.json", encoding="utf-8"))
N = d["n"]

outils = pd.Series(d["outils"]).sort_values(ascending=False)
part = (outils / N * 100).round(1)
print(f"Offres analysées : {N}")
print(part.head(8).to_string())
print(f"Débutants acceptés : {d['experience']['Débutant accepté']} offres "
      f"({d['experience']['Débutant accepté'] / N:.0%}), dont {d['debutant_en_cdi']} en CDI")
print(f"Salaire médian affiché : {d['salaires_annuels_bruts']['tous']['med']:,} € brut/an".replace(",", " "))
print(f"Télétravail mentionné : {d['teletravail_mentionne'] / N:.0%} des offres")

# --- Graphique : part des offres qui citent chaque outil -----------------
MES_OUTILS = {"SQL", "Python", "Excel", "Power BI", "Tableau", "R"}
top = part.head(16).sort_values()
couleurs = [FRAMBOISE if o in MES_OUTILS else GRIS for o in top.index]
fig, ax = plt.subplots(figsize=(8, 5.2))
ax.barh(top.index, top.values, color=couleurs, height=0.64, zorder=3)
for i, v in enumerate(top.values):
    ax.text(v + 0.8, i, f"{v:.0f} %", va="center", fontsize=10, color=ENCRE2)
ax.set_xlim(0, 75)
ax.set_xlabel(f"Part des {N} offres qui citent l'outil (%)")
ax.grid(axis="y", visible=False)
fig.tight_layout()
fig.savefig("charts/p3_outils.svg")

# --- Exports -------------------------------------------------------------
rows = []
for niveau, v in d["outils_par_experience"].items():
    for outil, nb in v.items():
        if outil != "n":
            rows.append({"niveau": niveau, "outil": outil, "nb": nb, "n_offres": v["n"]})
pd.DataFrame(rows).to_csv("data/offres_outils_par_niveau.csv", index=False)
sal = pd.DataFrame({k: v for k, v in d["salaires_annuels_bruts"].items() if k != "note"}).T
sal.rename_axis("niveau").to_csv("data/offres_salaires.csv")
pd.Series(d["experience"], name="nb").rename_axis("niveau").to_csv("data/offres_experience.csv")
part.rename("part_pct").rename_axis("outil").to_csv("data/offres_outils.csv")
