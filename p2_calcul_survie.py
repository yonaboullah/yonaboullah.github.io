"""Projet 2 — Méthode 3 · Calcul de la survie à partir des fichiers bruts.

Entrée : data/entreprises_brut_*.csv (produits par p2_telecharger_brut.py)
Sortie : data/entreprises_agregats.json (utilisé par p2_analyse_entreprises.py)

Une ligne des fichiers bruts = un groupe d'entreprises (année de création yc, année de
fermeture yf, secteur / activité / statut dim, état e) et son nombre n.
Règles : une entreprise créée l'année N « survit à k ans » si elle est encore active au
31/12 de l'année N+k ; les entreprises cessées sans date de fermeture sont exclues.
"""
import json
import pandas as pd

COHORTES = (2014, 2020)   # les seules cohortes qui ont eu 5 ans au 31/12/2025

# Noms courts pour les secteurs (sections NAF) et les activités (groupes NAF) présentés
SECTEURS = {
    "Activités de services administratifs et de soutien": "Services administratifs et de soutien",
    "Activités financières et d'assurance": "Finance et assurance",
    "Activités immobilières": "Immobilier",
    "Activités spécialisées, scientifiques et techniques": "Activités spécialisées, scientifiques et techniques",
    "Agriculture, sylviculture et pêche": "Agriculture, sylviculture et pêche",
    "Arts, spectacles et activités récréatives": "Arts, spectacles et loisirs",
    "Autres activités de services": "Autres services (coiffure, beauté…)",
    "Commerce ; réparation d'automobiles et de motocycles": "Commerce et réparation auto",
    "Construction": "Construction",
    "Enseignement": "Enseignement",
    "Hébergement et restauration": "Hébergement et restauration",
    "Industrie manufacturière": "Industrie manufacturière",
    "Information et communication": "Information et communication",
    "Santé humaine et action sociale": "Santé humaine et action sociale",
    "Transports et entreposage": "Transports et entreposage",
}
ACTIVITES = {
    "Location et location-bail d'autres machines, équipements et biens": "Location de machines et équipements",
    "Culture et élevage associés": "Culture et élevage associés",
    "Location et exploitation de biens immobiliers propres ou loués": "Location de biens immobiliers",
    "Cultures non permanentes": "Cultures non permanentes",
    "Activité des médecins et des dentistes": "Médecins et dentistes",
    "Construction de bâtiments résidentiels et non résidentiels": "Construction de bâtiments",
    "Hébergement touristique et autre hébergement de courte durée": "Hébergement touristique (gîtes, locations courte durée)",
    "Autres travaux de construction spécialisés": "Autres travaux de construction spécialisés",
    "Location et location-bail de véhicules automobiles": "Location de véhicules",
    "Travaux d'installation électrique, plomberie et autres travaux d'installation": "Électricité, plomberie, installation",
    "Autres activités pour la santé humaine": "Autres activités de santé (infirmiers, kinés…)",
    "Commerce de détail en magasin non spécialisé": "Commerce de détail non spécialisé (supérettes…)",
    "Travaux de finition": "Travaux de finition",
    "Entretien et réparation de véhicules automobiles": "Garages auto",
    "Programmation, conseil et autres activités informatiques": "Informatique et programmation",
    "Autres commerces de détail en magasin spécialisé": "Commerce de détail spécialisé",
    "Autres services personnels": "Services personnels (coiffure, esthétique…)",
    "Activités de nettoyage": "Nettoyage",
    "Activités d'architecture et d'ingénierie": "Architecture et ingénierie",
    "Restaurants et services de restauration mobile": "Restaurants et food trucks",
    "Conseil de gestion": "Conseil de gestion",
    "Activités récréatives et de loisirs": "Activités récréatives et de loisirs",
    "Commerce de détail hors magasin, éventaires ou marchés": "Vente hors magasin (en ligne, à distance…)",
    "Activités administratives": "Services de bureau (secrétariat, photocopie…)",
    "Autres activités d'enseignement": "Autres enseignements (cours, coaching…)",
    "Activités immobilières pour compte de tiers": "Agences immobilières",
    "Intermédiaires du commerce de gros": "Intermédiaires du commerce de gros",
    "Commerce de détail sur éventaires et marchés": "Vente sur les marchés",
    "Services auxiliaires des transports": "Services auxiliaires des transports",
}


def lire(nom):
    return pd.read_csv(f"data/entreprises_brut_{nom}.csv", sep=";", encoding="utf-8-sig",
                       dtype={"dim": str})


def survie(df, k, debut=COHORTES[0], fin=COHORTES[1], par="dim"):
    """Part des entreprises encore actives k ans après leur création, par groupe."""
    d = df[df["yc"].between(debut, fin)].copy()
    cessee_sans_date = d["yf"].isna() & d["e"].eq("Cessée")
    d = d[~cessee_sans_date]
    d["vivante"] = d["yf"].isna() | (d["yf"] > d["yc"] + k)
    g = d.assign(v=d["vivante"] * d["n"]).groupby(par)[["n", "v"]].sum()
    return (g["v"] / g["n"]).round(3), g["n"]


# 1. Statuts : créations par an, survie par cohorte, courbes par territoire
statut = lire("statut")
statut["st"] = statut["dim"].eq("1000").map({True: "ei", False: "soc"})
creations = statut.pivot_table(index="yc", columns="st", values="n", aggfunc="sum")

par_cohorte = {}
for annee in range(2010, 2023):
    s3 = survie(statut.assign(c="x"), 3, annee, annee, par="c")[0]
    s5 = survie(statut.assign(c="x"), 5, annee, annee, par="c")[0] if annee <= 2020 else None
    par_cohorte[str(annee)] = {"n": int(creations.loc[annee].sum()), "s3": float(s3["x"]),
                               "s5": None if s5 is None else float(s5["x"])}

courbes, effectifs = {}, {}
for terr, fichier in [("guadeloupe", "statut"), ("martinique", "martinique"),
                      ("france_hexagonale", "hexagone")]:
    df = lire(fichier)
    df["st"] = df["dim"].eq("1000").map({True: "ei", False: "soc"})
    df["tout"] = "all"
    courbes[terr] = {str(k): {"ei": float(survie(df, k, par="st")[0]["ei"]),
                              "soc": float(survie(df, k, par="st")[0]["soc"]),
                              "all": float(survie(df, k, par="tout")[0]["all"])}
                     for k in range(1, 6)}
    effectifs[terr] = int(df[df["yc"].between(*COHORTES)]["n"].sum())
    print(terr, effectifs[terr], "entreprises créées 2014-2020 ; survie à 5 ans :",
          courbes[terr]["5"])

# 2. Secteurs : créations 2015 et 2025, survie à 3 et 5 ans
sec = lire("secteurs")
secteurs = {}
for officiel, court in SECTEURS.items():
    d = sec[sec["dim"] == officiel]
    secteurs[court] = {"tot": int(d["n"].sum()),
                       "y2015": int(d.loc[d["yc"] == 2015, "n"].sum()),
                       "y2025": int(d.loc[d["yc"] == 2025, "n"].sum()),
                       "s3": float(survie(d, 3)[0][officiel]),
                       "s5": float(survie(d, 5)[0][officiel])}

# 3. Activités : survie à 5 ans, activités d'au moins 300 entreprises
taux, n = survie(lire("activites"), 5)
act = pd.DataFrame({"n": n, "survie5": taux}).query("n >= 300")
act = act.sort_values("survie5", ascending=False)
activites = [[ACTIVITES[a], int(r.n), float(r.survie5)] for a, r in act.iterrows()]
print(len(activites), "activités d'au moins 300 entreprises")

json.dump({
    "source": "Base Sirene (INSEE) via l'API Huwise (anciennement Opendatasoft), "
              "jeu economicref-france-sirene-v3",
    "perimetre": "Unités légales dont le siège est en Guadeloupe (971), créées 2010-2025 : "
                 "entrepreneurs individuels (1000), sociétés commerciales (5xxx) et SCEA (6597). "
                 "Entreprises cessées sans date de fermeture exclues des calculs de survie.",
    "definition_survie": "Une entreprise créée l'année N 'survit à k ans' si elle est encore active "
                         "au 31/12 de l'année N+k (date de fermeture > N+k ou absente).",
    "creations": {str(a): {"ei": int(r.ei), "soc": int(r.soc)} for a, r in creations.iterrows()},
    "courbe_survie_cohortes_2014_2020": {**courbes,
                                         "n_martinique": effectifs["martinique"],
                                         "n_france_hexagonale": effectifs["france_hexagonale"]},
    "survie_par_cohorte": par_cohorte,
    "secteurs": secteurs,
    "activites_survie5_cohortes_2014_2020": activites,
}, open("data/entreprises_agregats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
