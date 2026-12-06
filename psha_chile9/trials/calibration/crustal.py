"""Trial, not used (CAT_04 task 4): crustal weight over the shallow slab with the settings of task 1, and the forearc
reverse weight from events at or below the slab top (STATS_03: 19.9 of 53.5, stats-04 mech_events.csv)."""
import numpy as np
import pandas as pd

import common as K
from psha9.stats import mech as M

C = K.C
c, g = K.load()
me = pd.read_csv(K.ROOT / "runs/stats/stats-04/mech_events.csv", usecols=["event_id", "cls", "inside"], low_memory=False)
ins = set(me.event_id[(me.cls == "forearc") & me.inside])
mech = c.strike1.notna().to_numpy()
kd = np.full(len(c), "", object)
kd[mech] = M.kind(M.plunges(c.strike1[mech].to_numpy(float), c.dip1[mech].to_numpy(float), c.rake1[mech].to_numpy(float)), False)[0]
sh = (g.mw >= 4.45).to_numpy() & (g.top <= C.SI["top"]).to_numpy() & ~g.sea.to_numpy() & ~g.an.to_numpy()
fa = g.zone.to_numpy() == "forearc"
rev = (kd == "reverse") & c.event_id.isin(ins).to_numpy()
d = g.d.to_numpy()
rows = []
for nm, s in K.SET.items():
    o = C.classify(g, w=s["w"], fade=s["fade"])[0]
    w = o[["w_interface", "w_inslab", "w_crustal"]].to_numpy()
    q = sh & fa
    r = rev & (o.w_crustal.to_numpy() > 0)
    rows.append({"setting": nm, "events_shallow_slab": int(sh.sum()), "crustal_share_shallow_slab": w[sh, 2].sum() / w[sh].sum(),
                 "forearc_events": int(q.sum()), "forearc_interface": w[q, 0].sum(), "forearc_inslab": w[q, 1].sum(),
                 "forearc_crustal": w[q, 2].sum(), "forearc_crustal_share": w[q, 2].sum() / w[q].sum(),
                 "forearc_crustal_measured_only": w[q & g.known.to_numpy(), 2].sum(),
                 "reverse_forearc_weight": o.w_crustal[r].sum(), "of_it_at_or_below_top": o.w_crustal[r & (d >= 0)].sum(),
                 "of_it_misfit_le_1.5": o.w_crustal[r & (g.em.to_numpy() <= 1.5)].sum()})
T = pd.DataFrame(rows)
T.round(3).to_csv(K.OUT / "crustal_fractions.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 20)
print(T.round(3).to_string(index=False))
