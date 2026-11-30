"""Class shares given to the events without a usable depth (D-CLS-06), per slab-top range, latitude band and
magnitude range, with the number of classified events behind each share. cat-17 (psha9 catalog/class_figs.py,
fig_shares)."""
import pandas as pd

from class_common import CF, RUN, catalog

CF.fig_shares(RUN, catalog(), pd.read_csv(RUN / "class_shares.csv").fillna({"borrowed": ""}))
