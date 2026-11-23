import numpy as np
import pandas as pd

from psha9.stats import extend as E


def test_declustered_zeroes_only_removed_events():
    d = pd.DataFrame(dict(event_id=["a", "b", "c", "d"], mw=[5.0, 6.0, 4.0, 7.0], W_x=[1.0, 0.5, 1.0, 0.3], W_y=[0.0, 0.5, 0.0, 0.7]))
    dec = {"m": pd.DataFrame(dict(event_id=["a", "b", "d"], mainshock=[True, False, True])).set_index("event_id")}
    k = E.keep(d, dec, "m")
    assert k.tolist() == [True, False, False, True]
    x = E.declustered(d, k)
    assert x.W_x.tolist() == [1.0, 0.0, 0.0, 0.3] and x.W_y.tolist() == [0.0, 0.0, 0.0, 0.7]
    assert np.all(E.keep(d, dec, "full")) and d.W_x.tolist() == [1.0, 0.5, 1.0, 0.3]
