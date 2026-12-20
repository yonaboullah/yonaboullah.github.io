"""Projet 1 — Le chlordécone dans l'eau du robinet en Guadeloupe (2016-2026).

Entrée : data/chlordecone_agregats.json (produit par p1_nettoyage.py)
Sortie : chiffres clés dans la console + 2 graphiques SVG dans charts/
"""
import json
import pandas as pd
import matplotlib.pyplot as plt
from style import appliquer, joli, FRAMBOISE, CORAIL, ENCRE2

LIMITE = 0.1  # limite de qualité réglementaire, en µg/L

appliquer()
d = json.load(open("data/chlordecone_agregats.json", encoding="utf-8"))

# --- Tables -------------------------------------------------------------
annees = pd.DataFrame(d["par_annee"]).T.astype(float)
annees.index = annees.index.astype(int)
communes = pd.DataFrame(d["par_commune"]).T
depass = pd.DataFrame(d["depassements"], columns=["date", "commune", "valeur"])
depass["date"] = pd.to_datetime(depass["date"])

# --- Chiffres clés ------------------------------------------------------
n = int(annees["n"].sum())
n_over = len(depass)
print(f"Analyses de chlordécone : {n}")
print(f"Dépassements (> {LIMITE} µg/L) : {n_over} ({n_over / n:.1%})")
print(f"Communes concernées : {depass['commune'].nunique()} -> "
      f"{depass['commune'].value_counts().to_dict()}")
print(f"Valeur maximale : {depass['valeur'].max()} µg/L "
      f"({depass['valeur'].max() / LIMITE:.0f} fois la limite), "
      f"le {depass.loc[depass['valeur'].idxmax(), 'date']:%d/%m/%Y}")
print(f"Dernier dépassement : {depass['date'].max():%d/%m/%Y}")
print(f"Analyses avec chlordécone détecté (>= 0,03 µg/L) : {int(annees['ge03'].sum())}")

# --- Graphique 1 : dépassements par année -------------------------------
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.bar(annees.index, annees["over"], color=FRAMBOISE, width=0.62, zorder=3)
for x, y in annees["over"].items():
    ax.text(x, y + 0.12, f"{int(y)}", ha="center", va="bottom", fontsize=10, color=ENCRE2)
ax.set_xticks(annees.index)
ax.set_xticklabels([str(a) if a < 2026 else "2026*" for a in annees.index])
ax.set_ylim(0, 6)
ax.set_ylabel("Analyses au-dessus de 0,1 µg/L")
ax.grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig("charts/p1_depassements_annee.svg")

# --- Graphique 2 : part d'analyses où le chlordécone est détecté (>= 0,03 µg/L), par commune
c = communes[communes["n"] >= 20].copy()
c["taux"] = c["ge03"] / c["n"]  # seuil commun à toutes les années
c = c[c["ge03"] > 0].sort_values("taux")
couleurs = [FRAMBOISE if o > 0 else CORAIL for o in c["over"]]
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.barh([joli(x) for x in c.index], c["taux"] * 100, color=couleurs, height=0.62, zorder=3)
for i, (t, o) in enumerate(zip(c["taux"], c["over"])):
    lab = f"{t:.0%}" + (f"  ·  {int(o)} dépassement{'s' if o > 1 else ''}" if o else "")
    ax.text(t * 100 + 0.6, i, lab.replace("%", " %"), va="center", fontsize=10, color=ENCRE2)
ax.set_xlim(0, 40)
ax.set_xlabel("Part des analyses où le chlordécone est détecté, à partir de 0,03 µg/L (%)")
ax.grid(axis="y", visible=False)
fig.tight_layout()
fig.savefig("charts/p1_communes.svg")

# Export pour le script R et Tableau/Power BI
depass.to_csv("data/chlordecone_depassements.csv", index=False)
c.assign(commune=c.index).to_csv("data/chlordecone_communes.csv", index=False)
annees.rename_axis("annee").to_csv("data/chlordecone_annees.csv")
