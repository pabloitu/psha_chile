"""GMM residuals (G1): the event match, the class column, the GM1 rank rule and its bootstrap, scores and the event
split (ported from psha_chile8 gmm/tests)."""
import numpy as np
import pandas as pd
import pytest

from psha9.gmm import records as B
from psha9.gmm import residuals as R
from psha9.gmm import scores as S


def test_match_takes_the_right_event():
    c = pd.DataFrame(dict(t=[0.0, 50.0, 100.0, 400.0], lon=[-71.0, -71.0, -75.0, -71.0], lat=[-33.0, -33.0, -40.0, -33.0],
                          mw=[5.0, 6.0, 6.0, 7.0]))
    # 1: nearest in time inside 150 km (index 1, not the closer-in-time event 1000 km away); 2: no event inside
    # 90 s, the second pass needs |ΔMw| <= 0.3 (index 3 at 300 s, not index 1 of Mw 6.0)
    e = pd.DataFrame(dict(t=[95.0, 700.0], Longitude_deg=[-71.1, -71.0], Latitude_deg=[-33.1, -33.0], Mw=[6.1, 7.1]))
    i, dt, how = B.match(e, c, [{"dt": 90.0, "km": 150.0, "dmw": None}, {"dt": 330.0, "km": 50.0, "dmw": 0.3}])
    assert list(i) == [1, 3] and list(how) == [1, 2] and list(dt) == [45.0, 300.0]


def test_class_from_the_weights_not_the_label():
    c = pd.DataFrame(dict(cls=["split", "split", "in-slab", "interface", "split"],
                          w_interface=[0.6, 0.2, 0.0, 1.0, 0.1], w_inslab=[0.4, 0.3, 1.0, 0.0, 0.1],
                          w_crustal=[0.0, 0.5, 0.0, 0.0, 0.0], w_outer_rise=[0.0, 0.0, 0.0, 0.0, 0.8],
                          w_nonquake=[0.0, 0.0, 0.0, 0.0, np.nan]))
    cls, split = B.class_of(c)
    # crustal is scored from GMM_02 (config classes); outer rise and non-earthquake are not
    assert list(cls) == ["interface", "crustal", "inslab", "interface", None]
    assert list(split) == [True, True, False, False, True]


def test_top_one_version_per_group_and_tie():
    m = pd.DataFrame(dict(gmm=["AG_SAM", "AG_GLO", "M17", "Z16", "Y97", "P_SA"],
                          mean_rank=[1.0, 2.0, 3.0, 4.0, 5.0, 5.0], llh_rank=[1, 2, 3, 4, 5, 5]))
    g = {"AG_SAM": "AG", "AG_GLO": "AG"}
    keys, tie = S.top(m, g, 4)
    assert keys == ["AG_SAM", "M17", "Z16", "Y97"] and tie
    m.loc[5, "llh_rank"] = 6
    assert S.top(m, g, 4) == (["AG_SAM", "M17", "Z16", "Y97"], False)


def test_ranks_mean_of_llh_and_edr():
    sc = pd.DataFrame(dict(imt=["PGA"] * 3, gmm=["a", "b", "c"], llh=[2.0, 2.2, 2.1], edr=[1.3, 1.0, 1.1]))
    r, m = S.ranks(sc)
    assert m.set_index("gmm").mean_rank.to_dict() == {"a": 2.0, "b": 2.0, "c": 2.0}
    assert m.set_index("gmm").llh_rank["a"] == 1


def test_boot_ranks_resamples_events():
    rng = np.random.default_rng(3)
    n_ev, n_rec = 40, 10
    ev = np.repeat(np.arange(n_ev), n_rec)
    mu = rng.uniform(-5, -1, len(ev))
    obs = mu + 0.3 * rng.standard_normal(n_ev)[ev] + 0.5 * rng.standard_normal(len(ev))
    rows = []
    for k, off in [("good", 0.0), ("bad", 1.0), ("worse", 2.0)]:
        m = mu - off
        rows.append(pd.DataFrame(dict(record_id=np.arange(len(ev)), event_id=ev, gmm=k, imt="PGA", obs=obs, mu=m,
                                      sig=0.6, mde=S.mde(obs, m, np.full(len(ev), 0.6)))))
    b = S.boot_ranks(pd.concat(rows), {}, nboot=100, n=1).set_index("gmm")
    assert b.share_top["good"] == 1.0 and b.share_top["worse"] == 0.0
    assert b.place_95["good"] == 1 and b.place_5["worse"] == 3
    # one resample per event set: the weighted EDR equals the plain EDR when every event is drawn once
    f = rows[1]
    W = np.ones(len(f))
    e = S.edr(f.obs.to_numpy(), f.mu.to_numpy(), f.sig.to_numpy(), f.mde.to_numpy())[2]
    sxy = np.cov(f.mu, f.obs, bias=True)[0, 1]
    kap = np.sqrt(np.mean((f.obs - f.mu) ** 2) / (np.var(f.obs) - sxy ** 2 / np.var(f.mu)))
    assert np.sqrt(kap * np.mean(f.mde ** 2 * W)) == pytest.approx(e, rel=1e-9)


def test_llh_standard_normal():
    x = np.random.default_rng(0).standard_normal(200_000)
    assert S.llh(x, 0.0, 1.0) == pytest.approx(0.5 * np.log2(2 * np.pi * np.e), abs=0.01)


def test_event_split_recovers_tau_phi():
    rng = np.random.default_rng(2)
    n_ev, n_rec, tau, phi = 400, 12, 0.45, 0.6
    ev = np.repeat(np.arange(n_ev), n_rec)
    r = 0.2 + tau * rng.standard_normal(n_ev)[ev] + phi * rng.standard_normal(len(ev))
    c, t, p = R.mixed(r, ev)
    assert c == pytest.approx(0.2, abs=0.06)
    assert t == pytest.approx(tau, abs=0.04) and p == pytest.approx(phi, abs=0.02)


def test_gmm_against_hazardlib():
    from openquake.hazardlib.imt import PGA, SA
    s = '[ParkerEtAl2020SInter]\nregion = "SA"\nsaturation_region = "SA_S"'
    d = pd.DataFrame(dict(record_id=["a", "b", "c"], event_id=["e1", "e1", "e2"], mw=[6.0, 6.0, 8.0],
                          rrup=[40.0, 120.0, 90.0], vs30=[350.0, 760.0, 500.0], PGA=[0.1, 0.02, 0.3],
                          **{"SA(1.0)": [0.05, 0.01, 0.2]}))
    mu, sig, tau, phi = R.evaluate(R.gsim(s), d, ["PGA", "SA(1.0)"])
    g = R.gsim(s)
    ctx = np.recarray(3, dtype=[("mag", float), ("rrup", float), ("vs30", float)])
    ctx.mag, ctx.rrup, ctx.vs30 = d.mw, d.rrup, d.vs30
    m, sg, t, p = (np.zeros((2, 3)) for _ in range(4))
    g.compute(ctx, [PGA(), SA(1.0)], m, sg, t, p)
    assert np.allclose(mu, m) and np.allclose(sig, sg)


def test_candidate_text_matches_gm1():
    k = dict((a, c) for a, _, c in R.cands("interface"))
    assert k["P20_SA"] == '[ParkerEtAl2020SInter]\nregion = "SA"\nsaturation_region = "SA_S"'
    assert k["AG20_SAM"] == '[AbrahamsonGulerce2020SInter]\nregion = "SAM"'


def test_bias_standard_error():
    rng = np.random.default_rng(4)
    n_ev, n_rec, tau, phi = 300, 8, 0.5, 0.6
    ev = np.repeat(np.arange(n_ev), n_rec)
    r = 0.1 + tau * rng.standard_normal(n_ev)[ev] + phi * rng.standard_normal(len(ev))
    c, se, t, p = R.bias(r, ev)
    assert c == pytest.approx(0.1, abs=3 * se)
    assert se == pytest.approx(np.sqrt((tau ** 2 + phi ** 2 / n_rec) / n_ev), rel=0.1)


def test_crossed_recovers_event_and_station_terms():
    from psha9.gmm import decomp as D
    rng = np.random.default_rng(5)
    n_ev, n_st, c, tau, s2s, ss = 300, 120, -0.2, 0.45, 0.35, 0.5
    ev = rng.integers(0, n_ev, 6000)
    st = rng.integers(0, n_st, 6000)
    b, a = tau * rng.standard_normal(n_ev), s2s * rng.standard_normal(n_st)
    r = c + b[ev] + a[st] + ss * rng.standard_normal(len(ev))
    x = D.crossed(r, ev, st)
    assert x["c"] == pytest.approx(c, abs=3 * x["se"])
    assert x["tau"] == pytest.approx(tau, rel=0.1) and x["phi_s2s"] == pytest.approx(s2s, rel=0.12)
    assert x["phi_ss"] == pytest.approx(ss, rel=0.05)
    assert np.corrcoef(x["b"].to_numpy(), b[x["b"].index])[0, 1] > 0.9
    assert np.allclose(x["c"] + x["b"].loc[ev].to_numpy() + x["a"].loc[st].to_numpy() + x["w"], r)


def test_boot_abs_bias_ranks_the_unbiased_first():
    from psha9.gmm import decomp as D
    rng = np.random.default_rng(6)
    ev = np.repeat(np.arange(60), 8)
    st = np.tile(np.arange(8), 60)
    mu = rng.uniform(-5, -1, len(ev))
    obs = mu + 0.4 * rng.standard_normal(60)[ev] + 0.5 * rng.standard_normal(len(ev))
    rows, stats = [], []
    for k, off in [("good", 0.0), ("bad", 0.8)]:
        m = mu - off
        rows.append(pd.DataFrame(dict(record_id=np.arange(len(ev)), event_id=ev, station=st, gmm=k, imt="PGA",
                                      obs=obs, mu=m, sig=0.65, r=obs - m, mde=S.mde(obs, m, np.full(len(ev), 0.65)))))
        stats.append(dict(gmm=k, imt="PGA", tau=0.4, phi=0.5))
    b = D.boot(pd.concat(rows), pd.DataFrame(stats), ["PGA"], nboot=200).set_index("gmm")
    assert b.place["good"] == 1 and b.first["good"] > 0.95 and b.p_best["bad"] < 0.05


def test_set_weights_follow_the_set_or_are_equal(monkeypatch):
    from psha9.gmm import sets as G
    w = G.gmms("csn_exact", ["inslab"])[G.TRT["inslab"]]
    assert [x for _, x in w] == [0.34, 0.34, 0.32]
    assert w[0][0] == "[ContrerasBoroschek2015SSlab]"
    assert [x for _, x in G.gmms("proposed", ["interface"])[G.TRT["interface"]]] == [1 / 3] * 3
    u = G.gmms(["fit", "csn_exact"], ["inslab"])[G.TRT["inslab"]]
    assert all(abs(x - 1 / len(u)) < 1e-12 for _, x in u)
    bad = {**G.CFG["sets"]["csn_exact"], "weights": {"inslab": [0.5, 0.5]}}
    monkeypatch.setitem(G.CFG["sets"], "csn_exact", bad)
    with pytest.raises(ValueError):
        G.weights("csn_exact", "inslab")


def _synth(offsets, n_ev=60, n_st=8, seed=7, mw=None):
    rng = np.random.default_rng(seed)
    ev = np.repeat(np.arange(n_ev), n_st)
    st = np.tile(np.arange(n_st), n_ev)
    mu = rng.uniform(-5, -1, len(ev))
    e, w = 0.4 * rng.standard_normal(n_ev), 0.5 * rng.standard_normal(len(ev))
    obs = mu + (e - e.mean())[ev] + w - w.mean()
    rows = [pd.DataFrame(dict(record_id=np.arange(len(ev)), event_id=ev, station=st, gmm=k, imt="PGA", obs=obs,
                              mu=mu - o, sig=0.65, r=obs - mu + o, mde=S.mde(obs, mu - o, np.full(len(ev), 0.65))))
            for k, o in offsets.items()]
    d = pd.DataFrame(dict(record_id=np.arange(len(ev)), mw=(mw if mw is not None else 7.0) + 0 * ev))
    stats = pd.DataFrame([dict(gmm=k, imt="PGA", tau=0.4, phi=0.5, subset="m65") for k in offsets])
    return pd.concat(rows, ignore_index=True), d, stats


def test_set_bias_holds_zero_for_an_unbiased_pair_not_for_a_biased_one():
    from psha9.gmm import select as C
    res, d, _ = _synth({"a": 0.05, "b": -0.05, "c": 0.9})
    ok = C.set_bias(res, d, ["a", "b"], [[6.5, 99.0]], ["PGA"])
    bad = C.set_bias(res, d, ["a", "c"], [[6.5, 99.0]], ["PGA"])
    assert ok.holds_zero.all() and not bad.holds_zero.any()
    assert abs(bad.bias.iloc[0] - 0.475) < 0.05


def test_choose_drops_the_lowest_p_best_until_the_set_holds_zero():
    from psha9.gmm import select as C
    res, d, stats = _synth({"a": 0.0, "b": 0.02, "c": 0.45})
    cfg = {"select": {"p_best": 0.0, "interface": {"m65": {"role": "choice", "bands": []}}},
           "rank": {"nboot": 100, "boot_seed": 2, "scores": ["llh", "abs_bias"]}, "map_imts": ["PGA"],
           "subsets": {"m65": {"mw_min": 6.5}}}
    b, steps, fin = C.choose(res, d, stats, "interface", cfg)
    assert set(fin.models.iloc[0].split()) == {"a", "b"} and fin.steps.iloc[0] == 1
    assert steps[steps.step == 0].models.iloc[0].split()[-1] == "c"


def test_boot_with_two_scores_ranks_over_llh_and_bias_only():
    from psha9.gmm import decomp as D
    res, _, stats = _synth({"good": 0.0, "bad": 0.8})
    b2 = D.boot(res, stats, ["PGA"], nboot=50, scores=("llh", "abs_bias")).set_index("gmm")
    b1 = D.boot(res, stats, ["PGA"], nboot=50, scores=("abs_bias",)).set_index("gmm")
    assert b2.mean_rank["good"] == 1 and b1.mean_rank["good"] == 1 and b2.mean_rank["bad"] == 2


def test_screen_drops_successors_congress_and_global_twins():
    from psha9.gmm import select as C
    cfg = {"x": {"gmms": {"A_GLO": {"group": "A"}, "A_SAM": {"group": "A"}, "B_GLO": {"group": "B"},
                          "M16": {"successor": "M17"}, "M17": {}, "CB": {"congress": True}}}}
    assert C.screen("x", cfg) == ["A_SAM", "B_GLO", "M17"]
