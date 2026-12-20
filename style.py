"""Style commun des graphiques (matplotlib) — palette framboise, terracotta et corail."""
import matplotlib as mpl
FRAMBOISE, TERRE, CORAIL = "#c8406e", "#b5633a", "#e08a7a"
GRIS, ENCRE, ENCRE2 = "#ddd3ce", "#2a1a1e", "#6b5a5e"
def appliquer():
    mpl.rcParams.update({
        "font.family": "Inter", "font.size": 11, "svg.fonttype": "none",
        "axes.edgecolor": GRIS, "axes.labelcolor": ENCRE2, "axes.spines.top": False,
        "axes.spines.right": False, "axes.spines.left": False, "axes.grid": True,
        "grid.color": "#f3ebe8", "grid.linewidth": .8, "xtick.color": ENCRE2,
        "ytick.color": ENCRE2, "xtick.major.size": 0, "ytick.major.size": 0,
        "figure.facecolor": "white", "axes.facecolor": "white", "text.color": ENCRE,
    })

NOMS = {"TROIS-RIVIERES": "Trois-Rivières", "SAINT-FRANCOIS": "Saint-François",
        "LA DESIRADE": "La Désirade", "LE GOSIER": "Le Gosier", "LES ABYMES": "Les Abymes",
        "LE MOULE": "Le Moule", "ABYMES (LES)": "Les Abymes", "MOULE (LE)": "Le Moule",
        "DESIRADE (LA)": "La Désirade", "GOSIER (LE)": "Le Gosier", "MORNE-A-L'EAU": "Morne-à-l'Eau", "POINTE-A-PITRE": "Pointe-à-Pitre"}
def joli(nom):
    """Remet les accents et la casse sur les noms de communes."""
    return NOMS.get(nom, nom.title())
