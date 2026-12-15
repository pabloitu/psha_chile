"""Mechanisms map of the final catalog for the deck: the registry script psha_chile9/figures/catalog/mechanisms.py run
unchanged on the current catalog, saved here instead of psha_chile9/figures/out.

Run from the deck folder with the psha9 environment:
    PYTHONPATH=../../psha_chile9/src python figs/mech.py
"""
import runpy
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from psha9.common import plots as P

OUT = Path(__file__).resolve().parents[1] / "figures"


def save(fig, topic, name, **k):
    fig.savefig(OUT / "cat_mechanisms.png", dpi=P.CFG["dpi"], bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


P.CFG["runs"]["classes"] = "runs/catalog/cat-27"
print("catalog", P.run("classes"))
P.save = save
runpy.run_path(str(P.ROOT / "figures/catalog/mechanisms.py"))
