"""Projet 2 — Quels business marchent en Guadeloupe ?

Entrée : data/entreprises_agregats.json (produit par p2_calcul_survie.py)
Sortie : chiffres clés + 2 graphiques SVG + tables CSV pour R, SQL et Tableau/Power BI
"""
import json
import pandas as pd
import matplotlib.pyplot as plt
from style import appliquer, FRAMBOISE, TERRE, CORAIL, GRIS, ENCRE2

appliquer()
d = json.load(open("data/entreprises_agregats.json", encoding="utf-8"))

# --- Créations par année et par statut ----------------------------------
cre = pd.DataFrame(d["creations"]).T
cre.index = cre.index.astype(int)
cre["total"] = cre["ei"] + cre["soc"]
print(f"Entreprises créées 2010-2025 : {cre['total'].sum():,}".replace(",", " "))
print(f"2010 : {cre.loc[2010, 'total']}  ->  2025 : {cre.loc[2025, 'total']} "
      f"({cre.loc[2025, 'total'] / cre.loc[2010, 'total'] - 1:+.0%})")
print(f"Part des entrepreneurs individuels en 2025 : {cre.loc[2025, 'ei'] / cre.loc[2025, 'total']:.0%}")

fig, ax = plt.subplots(figsize=(8, 3.8))
ax.bar(cre.index, cre["ei"], color=FRAMBOISE, width=0.66, label="Entrepreneurs individuels (dont micro)", zorder=3)
ax.bar(cre.index, cre["soc"], bottom=cre["ei"] + 25, color=CORAIL, width=0.66, label="Sociétés (SARL, SAS…)", zorder=3)
for x in (2010, 2014, 2025):
    ax.text(x, cre.loc[x, "total"] + 180, f"{cre.loc[x, 'total']:,}".replace(",", " "),
            ha="center", fontsize=10, color=ENCRE2)
ax.set_xticks(cre.index[::3])
ax.set_ylim(0, 9200)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}".replace(",", " "))
ax.legend(frameon=False, loc="upper left", fontsize=10)
ax.grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig("charts/p2_creations.svg")

# --- Survie à 5 ans par activité ----------------------------------------
act = pd.DataFrame(d["activites_survie5_cohortes_2014_2020"], columns=["activite", "n", "survie5"])
fr5 = d["courbe_survie_cohortes_2014_2020"]["guadeloupe"]["5"]["all"]
sel = pd.concat([act.head(7), act.tail(8)]).sort_values("survie5")
fig, ax = plt.subplots(figsize=(9.6, 5.6))
couleurs = [FRAMBOISE if v < 0.7 else (TERRE if v >= fr5 else GRIS) for v in sel["survie5"]]
ax.barh(sel["activite"], sel["survie5"] * 100, color=couleurs, height=0.64, zorder=3)
for i, (v, n) in enumerate(zip(sel["survie5"], sel["n"])):
    ax.text(v * 100 + 0.8, i, f"{v:.0%}".replace("%", " %") + f"   ({n:,} créées)".replace(",", " "),
            va="center", fontsize=9.5, color=ENCRE2, zorder=5,
            bbox=dict(fc="white", ec="none", pad=1.5))
ax.axvline(fr5 * 100, color=ENCRE2, lw=1, ls=(0, (3, 3)), zorder=2)
ax.text(fr5 * 100 + 0.6, -0.95, f"moyenne Guadeloupe {fr5:.0%}".replace("%", " %"),
        fontsize=9.5, color=ENCRE2, va="center")
ax.set_xlim(0, 135)
ax.set_ylim(-1.5, len(sel) - 0.4)
ax.set_xticks(range(0, 101, 20))
ax.set_xlabel("Entreprises encore actives 5 ans après leur création (%)")
ax.grid(axis="y", visible=False)
fig.tight_layout()
fig.savefig("charts/p2_activites.svg")

# --- Exports pour R, SQL et Tableau / Power BI --------------------------
STATUTS = {"all": "Ensemble", "ei": "Entrepreneurs individuels", "soc": "Sociétés"}
rows = []
for terr, courbe in d["courbe_survie_cohortes_2014_2020"].items():
    if isinstance(courbe, dict):
        for cle, statut in STATUTS.items():
            rows += [{"territoire": terr, "statut": statut, "annee": 0, "survie": 1.0}]
            rows += [{"territoire": terr, "statut": statut, "annee": int(k), "survie": v[cle]}
                     for k, v in courbe.items()]
pd.DataFrame(rows).to_csv("data/entreprises_survie.csv", index=False)
sec = pd.DataFrame(d["secteurs"]).T.rename_axis("secteur").reset_index()
sec.to_csv("data/entreprises_secteurs.csv", index=False)
cre.rename_axis("annee").to_csv("data/entreprises_creations.csv")
act.to_csv("data/entreprises_activites.csv", index=False)
