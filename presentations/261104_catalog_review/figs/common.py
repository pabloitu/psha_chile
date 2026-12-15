import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

ROOT = Path("/data/PyCharmProjects/psha_chile")
sys.path.insert(0, str(ROOT))
from cat_handler_2 import palette as PAL  # noqa: E402

FIG = ROOT / "presentations" / "261104_catalog_review" / "figures"
O6 = ROOT / "psha_chile6" / "outputs"
A2 = ROOT / "psha_chile7" / "outputs" / "a2"
BARS = O6 / "hazard" / "rock800_tornado" / "_tornado" / "bars.csv"
SUMMARY = O6 / "hazard" / "rock800_final" / "_report" / "fr_summary.csv"
# north to south
CITIES = ["iquique", "calama", "antofagasta", "copiapo", "la_serena", "valparaiso", "santiago_centro", "santiago_penalolen",
          "concepcion", "pucon", "puerto_montt", "hornopiren", "puerto_aysen", "puerto_williams"]
CITY = {"iquique": "Iquique", "calama": "Calama", "antofagasta": "Antofagasta", "copiapo": "Copiapó", "la_serena": "La Serena",
        "valparaiso": "Valparaíso", "santiago_centro": "Santiago Centro", "santiago_penalolen": "Santiago Peñalolén",
        "concepcion": "Concepción", "pucon": "Pucón", "puerto_montt": "Puerto Montt", "hornopiren": "Hornopirén",
        "puerto_aysen": "Puerto Aysén", "puerto_williams": "Puerto Williams"}
FAM = {"interface": "interface", "intraslab": "in-slab", "crustal": "crustal", "all": "excluded"}


def save(fig, name, dpi=200):
    fig.savefig(FIG / name, dpi=dpi, bbox_inches="tight")
    print("wrote", FIG / name)
