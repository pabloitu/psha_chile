import json
import os
import re
import xml.etree.ElementTree as ET

import numpy as np
import pytest

from psha9.gmm import sets as G
from psha9.hazard import combine as K
from psha9.hazard import jobs as J
from psha9.hazard import post as P

NS = "{http://openquake.org/xmlns/nrml/0.4}"


def written(f):
    return [float(x.text) for x in ET.parse(f).iter(NS + "uncertaintyWeight")]


@pytest.mark.parametrize("fam", list(J.FAM))
def test_tree_and_row_weights_sum_to_one(fam, tmp_path):
    ps = [J.paths(fam)] + [J.paths(fam, x["id"]) for x in J.manifests(fam)[2]["rows"]]
    for p in ps:
        assert abs(sum(w for *_, w in p) - 1) < 1e-9
    J.source_tree(tmp_path / "s.xml", [(k, [str(f) for f in fs], w) for k, fs, w in ps[0]])
    assert abs(sum(written(tmp_path / "s.xml")) - 1) < 1e-12
    for s in G.CFG["sets"]:
        if fam in G.CFG["sets"][s]:
            J.gmm_tree(tmp_path / "g.xml", G.gmms(s, [fam]), G.labels(s, [fam]))
            assert abs(sum(written(tmp_path / "g.xml")) - 1) < 1e-12


def test_parts_rebuild_the_tree():
    """Jobs split by sections file: shares sum to 1 and share times part weight gives back every tree weight."""
    for fam in J.FAM:
        ps = J.paths(fam)
        g = J.parts(ps)
        assert abs(sum(w for _, w in g.values()) - 1) < 1e-12
        back = {k: w * s for q, s in g.values() for k, _, w in q}
        assert back.keys() == {k for k, _, _ in ps}
        assert all(abs(back[k] - w) < 1e-12 for k, _, w in ps)
        for q, _ in g.values():
            assert abs(sum(w for *_, w in q) - 1) < 1e-12
            assert len({tuple(f.name for f in fs if "_sections_" in f.name) for _, fs, _ in q}) == 1
    assert len(J.parts(J.paths("crustal"))) == 2


def test_labels_read_back(tmp_path):
    """Source and GMM branches as OpenQuake reads the job's trees, against build.json."""
    os.environ.setdefault("OQ_DISTRIBUTE", "no")
    from openquake.commonlib import readinput
    job = J.rows("interface", ["master_own"])["row_if_master_own"]
    info = J.build("row_if_master_own", job, tmp_path / "row_if_master_own")
    oq = readinput.get_oqparam(str(tmp_path / "row_if_master_own" / "job.ini"))
    rl = readinput.get_full_lt(oq).get_realizations()
    src, gm, w = P.labels(rl, info)
    assert len(rl) == len(info["paths"]) * len(info["gmm_ids"][info["trt"]]) and abs(w.sum() - 1) < 1e-9
    assert sorted(set(src)) == sorted(k for k, _ in info["paths"])
    assert all(re.match(r"master_full_own_taper_ml_seis__(strasser|allenhayes)$", s) for s in src)
    assert sorted(set(gm)) == sorted(info["gmm_ids"][info["trt"]])
    bad = dict(info, paths=[(k + "x", w) for k, w in info["paths"]])
    with pytest.raises(RuntimeError):
        P.labels(rl, bad)


@pytest.mark.skipif(not (J.run_dir("haz-02") / "calcs").exists(), reason="haz-02 not pulled")
def test_gmm_models_rebuild_the_set():
    """Each model's curve read by its label, weighted by its GMM weight, gives back the set job's mean."""
    r = P.load("row_if_gmm_1r", "haz-02")
    trt = r["info"]["trt"]
    wg = dict(zip(r["info"]["gmm_ids"][trt], r["info"]["gmm_weights"][trt]))
    m = 0
    for g in dict.fromkeys(r["gmm"]):
        i = np.array([x == g for x in r["gmm"]])
        m = m + wg[g] * np.einsum("r,srml->sml", r["w"][i] / r["w"][i].sum(), r["curves"][:, i])
    assert len(wg) == 4 and np.allclose(m, P.mean(r), rtol=1e-10)


@pytest.mark.skipif(not (J.run_dir("haz-02") / "calcs").exists(), reason="haz-02 not pulled")
def test_sets_read_out_of_a_larger_job():
    """A set read out of a job that ran more models (post.gset, post.pick): the whole set gives the job's mean, two
    of its models the mean of the two alone at equal weights, the source weights kept."""
    r = P.load("row_if_gmm_1r", "haz-02")
    assert np.allclose(P.mean(P.gset(r, "1r")), P.mean(r), rtol=1e-10)
    ids = list(dict.fromkeys(r["gmm"]))
    one = [P.mean(P.pick(r, [g])) for g in ids[:2]]
    two = P.pick(r, ids[:2])
    assert np.allclose(P.mean(two), (one[0] + one[1]) / 2, rtol=1e-10)
    ws = dict(r["info"]["paths"])
    assert all(abs(sum(w for s, w in zip(two["src"], two["w"]) if s == k) - v) < 1e-9 for k, v in ws.items())
    with pytest.raises(RuntimeError):
        P.gset(r, "csn")
    x = [0.4, 0.3, 0.2, 0.1]
    un = P.pick(r, ids, x)
    assert np.allclose(P.mean(un), sum(a * P.mean(P.pick(r, [g])) for a, g in zip(x, ids)), rtol=1e-10)
    assert all(abs(sum(w for s, w in zip(un["src"], un["w"]) if s == k) - v) < 1e-9 for k, v in ws.items())


def test_no_sources_is_zero_hazard(tmp_path, monkeypatch):
    """A job with no source within the integration distance reads as zero curves on the tree's labels and weights."""
    info = dict(name="tree_is_c12", trt="Subduction IntraSlab", paths=[["a", 0.185], ["b", 0.63], ["c", 0.185]],
                gmm_ids={"Subduction IntraSlab": ["g0", "g1"]}, gmm_weights={"Subduction IntraSlab": [0.5, 0.5]},
                site_names=["x", "y"], host="rs28", no_sources=True, imtls={"PGA": [0.01, 0.1, 1.0]})
    (tmp_path / "jobs" / "tree_is_c12").mkdir(parents=True)
    (tmp_path / "jobs" / "tree_is_c12" / "build.json").write_text(json.dumps(info))
    monkeypatch.setattr(P, "run_dir", lambda run=None: tmp_path)
    r = P.load("tree_is_c12")
    assert r["curves"].shape == (2, 6, 1, 3) and not r["curves"].any()
    for k, v in info["paths"]:
        assert abs(r["w"][[s == k for s in r["src"]]].sum() - v) < 1e-12
    assert np.allclose(P.mean(r), 0)


def test_union_holds_every_model_once():
    for f in J.FAM:
        u = [g for g, _ in G.gmms(["fit", "fit65", "csn"], [f])[G.TRT[f]]]
        assert len(u) == len(set(u))
        for s in ("fit", "fit65", "csn"):
            assert {g for g, _ in G.gmms(s, [f])[G.TRT[f]]} <= set(u)


def test_light_rebin_keeps_the_rates(tmp_path):
    """The lighter interface files (D-HAZ-07): from the bin centred at 6.0, 0.2 bins centred between the two 0.1
    bins they hold; the rate above every 0.2 edge as in the source file, on a file of the newest interface run."""
    f = J.ROOT / J.CFG["sources"]["interface"] / "nrml" / J.paths("interface")[0][1][0].name
    g = J.light(f, tmp_path / f.name, 6.0, 0.2)
    a, b = J.MFD.findall(f.read_text()), J.MFD.findall(g.read_text())
    assert len(a) == len(b) > 0
    for x, y in zip(a, b):
        r0, r1 = np.array(x[3].split(), float), np.array(y[3].split(), float)
        c0 = float(x[0]) + float(x[1]) * np.arange(len(r0))
        c1 = float(y[0]) + 0.2 * np.arange(len(r1))
        assert float(y[1]) == 0.2 and abs(c1[0] - 6.05) < 1e-9
        for e in c1 - 0.1:
            assert np.isclose(r0[c0 > e - 1e-6].sum(), r1[c1 > e - 1e-6].sum(), rtol=1e-7)
    assert g.read_text().replace(" ", "").count("complexFaultSource") == f.read_text().replace(" ", "").count(
        "complexFaultSource")


def joint(parts):
    """Every combination of one realization per part: PoE curves and weights, by brute force."""
    c, w = parts[0][0], parts[0][1] / parts[0][1].sum()
    r = K.rate(c)
    for c2, w2 in parts[1:]:
        r = (r[:, :, None] + K.rate(c2)[:, None, :]).reshape(r.shape[0], -1, *r.shape[2:])
        w = (w[:, None] * (w2 / w2.sum())[None, :]).ravel()
    return 1 - np.exp(-r), w


def test_combination_against_joint_realizations():
    rng = np.random.default_rng(1)
    lv = 12
    parts = []
    for n in (4, 3, 5):
        c = np.sort(rng.uniform(1e-5, 0.2, (2, n, 1, lv)), axis=-1)[..., ::-1]
        parts.append((c, rng.uniform(0.1, 1, n)))
    cj, wj = joint(parts)
    m = np.einsum("r,srml->sml", wj, cj)
    assert np.allclose(K.mean(parts), m, rtol=1e-10)
    q = K.exact(parts)
    for s in range(2):
        assert np.allclose(q[:, s, 0], P.wquant(cj[s, :, 0], wj, K.QUANTILES), rtol=1e-10)
    one = [parts[0]]
    assert np.allclose(K.mean(one), np.einsum("r,srml->sml", one[0][1] / one[0][1].sum(), one[0][0]))
