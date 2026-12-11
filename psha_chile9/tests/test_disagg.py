import json

import numpy as np
import pytest

from psha9.hazard import disagg as D
from psha9.hazard import jobs as J

EPS = np.linspace(-3, 3, 7)
POE = 0.002105


def ld(m0, nm, nd, v):
    """A load as disagg.load gives it: magnitude edges from m0 in steps of 0.25, distance from 0 in steps of 10 km,
    one IMT, the job's curve equal to its bins."""
    r = v * np.ones((nm, nd, len(EPS) - 1, 1))
    return dict(rate=r, mag=m0 + 0.25 * np.arange(nm + 1), dist=10.0 * np.arange(nd + 1), eps=EPS, imts=["PGA"],
                curve=np.array([r.sum()]))


def test_place_keeps_rates_on_the_common_bins():
    a, b = ld(6.0, 2, 3, 1e-4), ld(6.5, 4, 5, 2e-4)
    me, de, ee = D.grid([a, b])
    assert np.allclose(me, 6.0 + 0.25 * np.arange(7)) and np.allclose(de, 10.0 * np.arange(6))
    pa, pb = D.place(a, me, de, 0), D.place(b, me, de, 0)
    assert np.isclose(pa.sum(), a["rate"].sum()) and np.isclose(pb.sum(), b["rate"].sum())
    i, j, _ = np.nonzero(pb)
    mc, dc = (me[1:] + me[:-1]) / 2, (de[1:] + de[:-1]) / 2
    assert np.isclose(mc[i].min(), 6.625) and np.isclose(mc[i].max(), 7.375) and np.isclose(dc[j].max(), 45)
    i, j, _ = np.nonzero(pa)
    assert np.isclose(mc[i].max(), 6.375) and np.isclose(dc[j].max(), 25)


def test_place_refuses_edges_off_the_grid():
    a, b = ld(6.0, 2, 3, 1e-4), ld(6.1, 2, 3, 1e-4)
    me, de, _ = D.grid([a])
    with pytest.raises(ValueError):
        D.place(b, me, de, 0)


def test_stats_of_a_known_matrix():
    me, de, ee = np.array([6.0, 6.5, 7.0]), np.array([0.0, 100.0, 700.0]), np.array([0.0, 1.0, 2.0, 3.0])
    r = np.zeros((2, 2, 3))
    r[0, 0, 0], r[0, 0, 1], r[1, 1, 2] = 1.0, 2.0, 4.0
    s = D.stats(r, me, de, ee)
    assert np.isclose(s["mean_mw"], (3 * 6.25 + 4 * 6.75) / 7) and np.isclose(s["mean_r"], (3 * 50 + 4 * 400) / 7)
    assert np.isclose(s["mean_eps"], (0.5 + 2 * 1.5 + 4 * 2.5) / 7)
    assert (s["modal_mw"], s["modal_r"], s["modal_eps"]) == (6.75, 400.0, 2.5)
    assert np.isclose(s["eps_gt1"], 6 / 7) and np.isclose(s["eps_gt2"], 4 / 7) and np.isclose(s["r_gt300"], 4 / 7)
    assert D.stats(np.zeros((2, 2, 3)), me, de, ee) == {}


def test_collect_adds_families_in_rate_space(tmp_path, monkeypatch):
    """Crustal in two parts by their shares, an in-slab job with no source in range as zero, the total as the sum,
    and a site with a job not yet pulled left out."""
    loads = {"dis_if": ld(6.0, 4, 3, 1e-4), "dis_cr1": ld(5.0, 2, 2, 2e-5), "dis_cr2": ld(5.5, 3, 2, 4e-5)}
    base = dict(row=None, poe=POE, iml={"PGA": 0.5}, step=1)
    jobs = [dict(base, name="dis_if", site_names=["x"], family="interface", part=1.0, datastore="a.hdf5"),
            dict(base, name="dis_cr1", site_names=["x"], family="crustal", part=0.25, datastore="b.hdf5"),
            dict(base, name="dis_cr2", site_names=["x"], family="crustal", part=0.75, datastore="c.hdf5"),
            dict(base, name="dis_is", site_names=["x"], family="inslab", part=1.0, datastore=None, no_sources=True),
            dict(base, name="dis_if_y", site_names=["y"], family="interface", part=1.0, datastore=None)]
    for b in jobs:
        (tmp_path / "jobs" / b["name"]).mkdir(parents=True)
        (tmp_path / "jobs" / b["name"] / "build.json").write_text(json.dumps(b))
    monkeypatch.setattr(J, "run_dir", lambda run=None: tmp_path)
    monkeypatch.setattr(D, "load", lambda name, run=None: loads[name])
    rows, mats = D.collect("t")
    assert {r["site"] for r in rows} == {"x"} and set(mats) == {("", "x", "PGA", 475)}
    r = {x["family"]: x for x in rows}
    assert set(r) == set(J.FAM) | {"total"}
    cr = 0.25 * loads["dis_cr1"]["rate"].sum() + 0.75 * loads["dis_cr2"]["rate"].sum()
    assert np.isclose(r["crustal"]["rate"], cr) and r["inslab"]["rate"] == 0 and "mean_mw" not in r["inslab"]
    assert np.isclose(r["total"]["rate"], cr + loads["dis_if"]["rate"].sum())
    assert np.isclose(sum(r[f]["share"] for f in J.FAM), 1) and np.isclose(r["total"]["share"], 1)
    for f in ("interface", "crustal", "total"):
        assert abs(r[f]["bins_vs_curve"]) < 1e-12
    assert np.isclose(r["total"]["total_vs_target"], r["total"]["rate"] / -np.log1p(-POE) - 1)
    (me, de, ee), fam = mats["", "x", "PGA", 475]
    assert np.isclose(me[0], 5.0) and np.isclose(me[-1], 7.0)
    assert np.allclose(fam["total"], sum(fam[f] for f in J.FAM))
