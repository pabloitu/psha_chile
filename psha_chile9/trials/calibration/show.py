import sys
import pandas as pd
E = pd.read_csv("mech_events_regional.csv").set_index("event_id")
o = pd.read_csv("../../runs/catalog/cat-07/classes.csv").set_index("event_id")
c = pd.read_csv("../../runs/catalog/cat-06/catalog.csv", low_memory=False, usecols=["event_id", "depth_src", "depth_sigma"]).set_index("event_id")
for i in sys.argv[1:]:
    e = E.loc[i]
    print(e[["time", "lat", "lon", "mw", "depth", "d", "top", "slab_strike", "slab_dip", "slab_strike_r100", "slab_dip_r100", "strike1", "dip1", "rake1",
             "strike2", "dip2", "rake2", "mech_src", "m", "swing", "twist", "m_r100", "P_to_convergence", "w_interface_without_mech"]].to_string())
    print(o.loc[i, ["w_interface", "w_inslab", "w_crustal", "sub_crustal", "sub_inslab", "rule"]].to_string(), c.loc[i].to_string())
