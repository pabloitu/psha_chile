"""Trial, not used: summed moment tensor against the Kagan-angle medoid as the representative mechanism of a type."""
import numpy as np
import pandas as pd

from psha9.stats import mech as M


def frames(s, d, r):
    p, t, _ = M.axes(np.asarray(s, float), np.asarray(d, float), np.asarray(r, float))
    return np.stack([t, p, np.cross(t, p)], 1)


def kag(A, B):
    c = np.max([sum(s[k] * A[:, k] @ B[:, k].T for k in range(3)) for s in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))], 0)
    return np.degrees(np.arccos(np.clip((c - 1) / 2, -1, 1)))


def medoid(e):
    F = frames(e.strike1, e.dip1, e.rake1)
    i = np.argmin(kag(F, F) @ e.w.to_numpy())
    m = tuple(float(x) for x in e.iloc[i][["strike1", "dip1", "rake1"]])
    return sorted([m, M.aux(m)], key=lambda q: q[1])


if __name__ == "__main__":
    ev = pd.read_csv("trials/stats03/run-a/mech_events.csv")
    rows = []
    for c, q in ev[ev.inside].groupby("cls", sort=False):
        q = q.copy()
        q["kind"] = M.kind(q[["pP", "pT", "pB"]].to_numpy(), False)[0]
        for k, e in q.groupby("kind"):
            if e.w.sum() / q.w.sum() < 0.1:
                continue
            F, w = frames(e.strike1, e.dip1, e.rake1), e.w.to_numpy()
            ko, md = M.representative(e)[0], medoid(e)[0]
            a, b = (kag(frames(*np.array([m]).T), F)[0] for m in (ko, md))
            rows.append(dict(cls=c, kind=k, n=len(e), w=round(w.sum(), 1), summed="/".join(f"{v:.0f}" for v in ko),
                             medoid="/".join(f"{v:.0f}" for v in md), kagan_summed=round((a * w).sum() / w.sum()),
                             kagan_medoid=round((b * w).sum() / w.sum()), summed_vs_medoid=round(M.kagan(ko, md))))
    t = pd.DataFrame(rows)
    print(t.to_string())
    t.to_csv("trials/stats03/figs/a_representative.csv", index=False)
