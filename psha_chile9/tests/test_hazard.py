import json
import os
import re
import xml.etree.ElementTree as ET

import numpy as np
import pytest
import yaml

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
    assert all(re.match(r"master_full_own_taper_ml_seis__allenhayes$", s) for s in src)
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
def test_sets_read_out_of_a_larger_job(monkeypatch):
    """A set read out of a job that ran more models (post.gset, post.pick): the whole set gives the job's mean, two
    of its models the mean of the two alone at equal weights, the source weights kept. The sets are those of haz-02's
    run.yaml."""
    old = yaml.safe_load((J.run_dir("haz-02") / "run.yaml").read_text())["gmm"]["sets"]
    for k in ("1r", "csn"):
        monkeypatch.setitem(G.CFG["sets"], k, old[k])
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
        ss = J.CFG["gmm_union"]
        u = [g for g, _ in G.gmms(ss, [f])[G.TRT[f]]]
        assert len(u) == len(set(u))
        for s in ss:
            assert {g for g, _ in G.gmms(s, [f])[G.TRT[f]]} <= set(u)


def test_every_model_of_the_union_has_every_period_of_the_run():
    """A period outside a model's coefficient table stops a job on the server; here it stops before one is sent."""
    from openquake.hazardlib import valid
    from openquake.hazardlib.imt import from_string
    import psha9.gmm.gsims  # noqa: F401
    for f in J.FAM:
        for g, _ in G.gmms(J.CFG["gmm_union"], [f])[G.TRT[f]]:
            o = valid.gsim(g)
            ts = [t for t in (getattr(o, a, None) for a in dir(o)) if type(t).__name__ == "CoeffsTable" and t.sa_coeffs]
            assert ts, g
            for t in ts:
                for m in J.CFG["imts"]:
                    t[from_string(m)]


def test_csn_table_holds_the_periods_both_models_have(tmp_path, monkeypatch):
    import pandas as pd
    from psha9.hazard import tables as T
    (tmp_path / "tables").mkdir()
    monkeypatch.setattr(T.J, "run_dir", lambda run=None: tmp_path)
    o = T.csn(pd.DataFrame(columns=["gmm", "site", "imt", "model", "poe", "mean"]))
    assert list(o.imt.unique()) == ["PGA", "SA(0.3)", "SA(1.0)"] and (o.csn_g > 0).all()
    assert len(o) == len(J.sites()) * 3 * len(J.CFG["poes"])


def test_jobs_dealt_once_each_and_a_host_named_twice_takes_two_shares():
    from psha9.hazard import remote as R
    js = [f"j{i}" for i in range(11)]
    d = R.deal(js, ["a", "a", "b", "c"])
    assert sorted(sum(d.values(), [])) == sorted(js)
    assert [len(d[h]) for h in "abc"] == [6, 3, 2]


def test_return_periods_of_the_config_poes():
    assert [J.rp(p) for p in (0.002105, 0.000404)] == [475, 2475]
    assert np.allclose([1 - 0.9 ** (1 / 50), 1 - 0.98 ** (1 / 50)], [0.002105, 0.000404], atol=5e-7)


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


def test_quantiles_are_openquakes():
    """DECISIONS item 29: exact() and wquant() give OpenQuake's quantile_curve, also where curves are equal and their
    weights are not (OpenQuake sorts curve, then weight)."""
    from openquake.hazardlib.stats import quantile_curve
    rng = np.random.default_rng(3)
    c = np.sort(rng.uniform(1e-4, 0.3, (3, 9, 2, 7)), axis=-1)[..., ::-1]
    c[:, 5:] = c[:, :4]
    w = rng.uniform(0.05, 1, 9)
    w /= w.sum()
    q = K.exact([(c, w)])
    for i, x in enumerate(K.QUANTILES):
        for s in range(3):
            assert np.allclose(q[i, s], quantile_curve(x, c[s], w), rtol=1e-10)
            assert np.allclose(P.wquant(c[s, :, 0], w, [x])[0], quantile_curve(x, c[s, :, 0], w), rtol=1e-12)
    # two equal curves of weights 0.2 and 0.6 under a higher one: the median lies on the equal pair
    e = np.array([[0.1], [0.1], [0.3]])
    assert np.allclose(P.wquant(e, np.array([0.6, 0.2, 0.2]), [0.1, 0.5, 0.9]), [[0.1], [0.1], [0.2]])


def test_family_quantiles_against_openquake():
    """One family of the run, its realizations as the tables read them: exact() against OpenQuake's function. Curves
    are stored in single precision; realizations equal to that precision may sort differently (1e-7)."""
    from openquake.hazardlib.stats import quantile_curve
    if not (J.run_dir() / "jobs" / "tree_is" / "build.json").exists():
        pytest.skip("no run")
    b = json.loads((J.run_dir() / "jobs" / "tree_is" / "build.json").read_text())
    if b.get("datastore") is None:
        pytest.skip("not pulled")
    r = P.gset(P.family("inslab"), G.CFG["model"])
    c, w = r["curves"], r["w"] / r["w"].sum()
    q = K.exact([(c, w)])
    for i, x in enumerate(K.QUANTILES):
        o = np.array([quantile_curve(x, c[s], w) for s in range(c.shape[0])])
        ok = o > 1e-6
        assert np.abs(q[i][ok] / o[ok] - 1).max() < 1e-6


MMIN = {"interface": 5.5, "inslab": 5.5, "crustal": 5.0}


def test_every_job_of_a_family_starts_at_its_magnitude(tmp_path, monkeypatch):
    """Trees, rows, checks and the measurement job alike (DECISIONS, One final run, item 9), and as OpenQuake reads
    the job.ini of a tree."""
    os.environ.setdefault("OQ_DISTRIBUTE", "no")
    from openquake.commonlib import readinput
    assert J.CFG["mmin"] == MMIN
    monkeypatch.setitem(J.CFG, "jobs", dict(J.CFG["jobs"], checks={"crustal": ["no_faults"]}))
    sp = J.specs()
    assert {j["kind"] for j in sp.values()} == {"tree", "row", "check", "mmax"}
    assert all(j["mmin"] == MMIN[j["fam"]] for j in sp.values())
    for n in ("tree_if", "tree_is", "check_cr_no_faults"):
        J.build(n, sp[n], tmp_path / n)
        oq = readinput.get_oqparam(str(tmp_path / n / "job.ini"))
        trt = J.FAM[sp[n]["fam"]]["trt"]
        assert oq.minimum_magnitude[trt] == MMIN[sp[n]["fam"]]


@pytest.mark.skipif(not (J.run_dir(J.CFG["disagg"]["run"]) / "row_targets.csv").exists(), reason="no disaggregation run")
def test_disaggregation_jobs_start_at_the_family_magnitude(monkeypatch):
    monkeypatch.setitem(J.CFG, "run", J.CFG["disagg"]["run"])
    sp = J.disagg_specs()
    assert sp and all(j["kind"] == "disagg" and j["mmin"] == MMIN[j["fam"]] for j in sp.values())
    assert any(j["row"] for j in sp.values()) and any(j["row"] is None for j in sp.values())


def lists(f):
    return [(float(a), float(b), r.split()) for _, a, b, r, _ in J.MFD.findall(f.read_text())]


def test_lists_end_at_the_bin_of_mmax(tmp_path):
    """Bins above Mw 9.5 dropped, every rate below and everything else in the file as it was; a file that is not
    read whole is refused."""
    f = J.paths("interface")[0][1][0]
    g = J.capped(f, 9.5, tmp_path)
    old, new = lists(f), lists(g)
    assert len(old) == len(new) == f.read_text().count("<incrementalMFD") > 0
    assert max(m + d * (len(r) - 1) for m, d, r in old) > 9.55
    for (m, d, r), (m1, d1, r1) in zip(old, new):
        assert (m, d) == (m1, d1) and r1 == r[:len(r1)]
        assert len(r1) == min(len(r), round((9.5 - m) / d) + 1)
        assert m + d * (len(r1) - 1) <= 9.5 + 1e-9
    assert J.MFD.sub("", g.read_text()) == J.MFD.sub("", f.read_text())
    ET.parse(g)
    for k, (a, b) in enumerate([('<incrementalMFD minMag="5.00" binWidth="0.10">', '<incrementalMFD binWidth="0.10" minMag="5.00">'),
                                ("</sourceModel>", '<truncGutenbergRichterMFD aValue="1" bValue="1" minMag="5" maxMag="9"/></sourceModel>')]):
        bad = tmp_path / f"bad{k}.xml"
        bad.write_text(f.read_text().replace(a, b, 1))
        with pytest.raises(ValueError):
            J.capped(bad, 9.5, tmp_path / "out")


def test_the_measurement_job_is_the_tree_on_capped_lists(tmp_path):
    """The interface tree's branches and weights, the model's set, every file a copy in the job's folder ending at
    Mw 9.5; the magnitude is in the job's hash."""
    os.environ.setdefault("OQ_DISTRIBUTE", "no")
    from openquake.commonlib import readinput
    j = J.specs()["mmax_if"]
    assert (j["kind"], j["mmax"], j["mmin"], j["gmm"], j["part"]) == ("mmax", 9.5, 5.5, None, 1.0)
    assert [(k, w) for k, _, w in j["paths"]] == [(k, w) for k, _, w in J.paths("interface")]
    hd = tmp_path / "mmax_if"
    info = J.build("mmax_if", j, hd)
    assert info["mmax"] == 9.5 and info["gmm_set"] == G.CFG["model"] and info["n_source_paths"] == len(j["paths"])
    fs = [x.text for x in ET.parse(hd / "source_lt.xml").iter(NS + "uncertaintyModel")]
    assert len(fs) == len(j["paths"]) and all(f.startswith("src/") for f in fs)
    for f in fs:
        assert all(m + d * (len(r) - 1) <= 9.5 + 1e-9 for m, d, r in lists(hd / f))
    oq = readinput.get_oqparam(str(hd / "job.ini"))
    src, _, w = P.labels(readinput.get_full_lt(oq).get_realizations(), info)
    assert sorted(set(src)) == sorted(k for k, _, _ in J.paths("interface")) and abs(w.sum() - 1) < 1e-9
    other = J.build("mmax_if", dict(j, mmax=9.4), tmp_path / "other" / "mmax_if")
    assert other["description"].split()[-1] != info["description"].split()[-1]


def test_capped_job_against_the_tree(tmp_path, monkeypatch):
    """tables.mmax on power-law curves: the family's rate times 0.9 moves its ground motion by sqrt(0.9), the total
    by the square root of the summed rates' ratio."""
    from psha9.hazard import tables as T
    lv = np.geomspace(0.001, 10, 45)
    mk = lambda a: dict(curves=(1 - np.exp(-a * lv ** -2.0))[None, None, None, :], w=np.array([1.0]), src=["p"],
                        gmm=["g"], imtls={"PGA": lv}, names=["x"], calc_id=1, host="h")
    a = {"interface": 4e-5, "inslab": 2e-5, "crustal": 1e-5}
    monkeypatch.setattr(J, "specs", lambda: {"mmax_if": dict(kind="mmax", fam="interface", mmax=9.5),
                                             "tree_if": dict(kind="tree", fam="interface")})
    monkeypatch.setattr(P, "load", lambda n, run=None: mk(0.9 * a["interface"]))
    monkeypatch.setattr(J, "run_dir", lambda run=None: tmp_path)
    (tmp_path / "tables").mkdir()
    d = T.mmax({G.CFG["model"]: {f: mk(v) for f, v in a.items()}})
    assert len(d) == len(J.CFG["poes"]) and (d.family == "interface").all()
    assert np.allclose(d.family_pct, 100 * (0.9 ** 0.5 - 1), atol=0.02)
    assert np.allclose(d.total_pct, 100 * (((0.9 * 4 + 3) / 7) ** 0.5 - 1), atol=0.02)
    assert np.allclose(d.tree_g, (a["interface"] / -np.log(1 - np.array(J.CFG["poes"]))) ** 0.5, rtol=1e-3)


def test_a_row_of_three_depths_is_three_branches_of_a_third(tmp_path, monkeypatch):
    """The crustal row depth3 (item 13) in the form of three branches: against the reference, from Mw 5.0, each
    branch read back by its label at a third; its labels in the tornado figure."""
    os.environ.setdefault("OQ_DISTRIBUTE", "no")
    from openquake.commonlib import readinput
    from psha9.hazard import figs as F
    orig = J.manifests
    d, t, r = orig("crustal")
    ref = next(x for x in r["rows"] if x["id"] == J.reference("crustal"))
    three = [next(x for x in r["rows"] if x["id"] == k)["branches"][0] for k in (ref["id"], "pattern_gk", "fit_cut")]
    row = dict(id="depth3", level="hypocentre depth", value="three depths, 1/3 each", against=ref["id"],
               branches=[dict(x, id=f"depth_{i}", weight=1 / 3) for i, x in enumerate(three)])
    r2 = dict(r, rows=[x for x in r["rows"] if x["id"] != "depth3"] + [row])
    monkeypatch.setattr(J, "manifests", lambda fam: (d, t, r2) if fam == "crustal" else orig(fam))
    j = J.rows("crustal", "all")["row_cr_depth3"]
    assert (j["against"], j["mmin"], j["gmm"], j["kind"]) == (f"row_cr_{ref['id']}", 5.0, None, "row")
    info = J.build("row_cr_depth3", j, tmp_path / "row_cr_depth3")
    assert written(tmp_path / "row_cr_depth3" / "source_lt.xml") == pytest.approx([1 / 3] * 3, abs=1e-11)
    oq = readinput.get_oqparam(str(tmp_path / "row_cr_depth3" / "job.ini"))
    src, _, w = P.labels(readinput.get_full_lt(oq).get_realizations(), info)
    for k in ("depth_0", "depth_1", "depth_2"):
        assert abs(w[[s == k for s in src]].sum() - 1 / 3) < 1e-9
    assert F.SHORT["depth3"] == "three depths" and F.REF[("crustal", row["level"])] == "one depth"


def test_interface_scaling_is_allen_hayes_alone_and_the_others_are_rows():
    """DECISIONS, One final run, item 26: the tree and every row run Allen-Hayes; Strasser and Thingbaijam are rows of
    their own against the reference, each relation alone on the reference branch."""
    d, t, r = J.manifests("interface")
    assert [(m["id"], m["weight"]) for m in t["msr"]] == [("msr_allenhayes", 1.0)]
    assert "rupture scaling" not in [s["level"] for s in t["sets"]] and t["fixed"]["rupture scaling"] == "allenhayes"
    ps = J.paths("interface")
    assert all(k.endswith("__allenhayes") and len(fs) == 1 and fs[0].name.endswith("_allenhayes.xml") for k, fs, _ in ps)
    assert abs(sum(w for *_, w in ps) - sum(b["weight"] for b in t["branches"])) < 1e-12
    rows = {x["id"]: x for x in r["rows"]}
    ref = J.reference("interface")
    assert [k for k in rows if k.startswith("msr_")] == ["msr_strasser", "msr_thingbaijam"]
    for k in ("strasser", "thingbaijam"):
        x = rows[f"msr_{k}"]
        assert x["against"] == ref and x["msr"] == {f"msr_{k}": 1.0} and x["branches"] == rows[ref]["branches"]
        assert [(p, w) for p, _, w in J.paths("interface", f"msr_{k}")] == [(f"{next(iter(x['branches']))}__{k}", 1.0)]
    assert all(x["msr"] == {"msr_allenhayes": 1.0} for k, x in rows.items() if not k.startswith("msr_"))
