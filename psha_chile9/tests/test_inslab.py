import numpy as np

from psha9.inslab import build as B
from psha9.inslab import common as C
from psha9.stats import gr as G
from psha9.stats.run import pairs


def test_list_holds_the_fit():
    R = C.runs()
    for c in C.CLASSES:
        for sh in ("taper", "trunc"):
            f = C.fit(R, c, sh)
            cc, n = C.mfd(f)
            assert np.isclose(cc[0], C.CFG["grid"]["mmin"]) and np.allclose(np.diff(cc), C.DM)
            assert np.isclose(n.sum(), G.n_ge(f, cc[0]), rtol=1e-9)
            assert np.isclose(cc[-1], f["mmax_bin"] + (C.FT["taper_end"] if sh == "taper" else 0))


def test_ab_branches_bracket_the_fit():
    f = C.fit(C.runs(), "intraslab_intermediate")
    r = f["row"].copy()
    for k, v in pairs(f, r.a, np.array([[r.var_a, r.cov_ab], [r.cov_ab, r.var_b]])).items():
        r[k] = v
    f["row"] = r
    lo, hi = C.ab_variant(f, "p05"), C.ab_variant(f, "p95")
    m = lo["mc"]
    n = lambda q: G.n_ge(q, m)
    assert n(lo) < n(f) < n(hi)


def test_catalogue_rows_have_their_runs():
    assert set(B.M["tornado"]["cat"]) == set(C.CFG["catalogues"])


def test_tree_and_rows_sum_to_one():
    sets, paths, rows = B.branches()
    assert np.isclose(sum(p["weight"] for p in paths), 1) and len(paths) == np.prod([len(s["options"]) for s in sets.values()])
    for r in rows:
        assert np.isclose(sum(w for _, w in r["branches"]), 1)


def test_crop_keeps_the_rate_below_the_cut():
    import pandas as pd
    D = pd.DataFrame(dict(h1=[20.0, 60.0, 30.0], h2=[55.0, 80.0, 40.0], h3=[90.0, 120.0, 45.0], w1=[0.5, 0.2, 0.3],
                          w2=[0.3, 0.3, 0.3], w3=[0.2, 0.5, 0.4], lsd=[150.0] * 3, top=[10.0] * 3, thk=[80.0] * 3))
    o = dict(B.REF, crop="from50")
    h, w, lsd, f = B.hypo(D, o)
    assert np.allclose(f, [0.5, 1.0, 0.0])
    assert np.allclose(w.sum(1), [1, 1, 0]) and (w[h < 50] == 0).all()
    assert np.allclose(w[0], [0, 0.6, 0.4])
    h0, w0, _, f0 = B.hypo(D, dict(B.REF))
    assert np.allclose(f0, 1) and np.allclose(w[1], w0[1])


OWN = dict(B.REF, aspect="own")


def test_aspect_own_is_length_over_width_of_the_relation():
    # strasser_etal_2010 p. 945, Table 2, intraslab: log10 L = -2.350 + 0.562 Mw, log10 W = -1.058 + 0.356 Mw
    m = np.array([5.5, 7.0, 8.0])
    L, W = 10 ** (-2.350 + 0.562 * m), 10 ** (-1.058 + 0.356 * m)
    a = B.aspect(OWN, m)
    assert np.allclose(a, L / W) and np.allclose(a, [0.693, 1.413, 2.270], atol=1e-3)
    assert np.allclose(B.aspect(dict(B.REF), m), 1.0) and B.REF["aspect"] == 1.0
    assert B.REF["msr"] in B.SRC["aspect_own"]


def test_aspect_row_is_in_the_tornado():
    rows = {r["id"]: r for r in B.branches()[2]}
    (o, w), = rows["aspect_own"]["branches"]
    assert o == OWN and w == 1.0 and rows["aspect_own"]["against"] == "reference" and B.bid(o) == "aspect-own"


def test_aspect_row_cuts_the_list_and_keeps_every_rate():
    f = C.fit(C.runs(), "intraslab_intermediate")
    cc, n = C.mfd(f)
    (m0, r, a), = B.bands(dict(B.REF), cc, n)
    assert m0 == cc[0] and r is n and a == 1.0
    bs = B.bands(OWN, cc, n)
    k = B.SRC["aspect_bins"]
    assert len(bs) == int(np.ceil(len(cc) / k)) and all(len(r) <= k for _, r, _ in bs)
    assert np.array_equal(np.concatenate([r for _, r, _ in bs]), n)
    assert np.allclose([m for m, _, _ in bs], cc[::k])
    asp = np.array([a for _, _, a in bs])
    assert (np.diff(asp) > 0).all() and np.allclose(asp, B.aspect(OWN, [cc[i:i + k].mean() for i in range(0, len(cc), k)]))
    # a part of the list without rate gives no source
    z = n.copy()
    z[-(len(cc) % k or k):] = 0
    assert len(B.bands(OWN, cc, z)) == len(bs) - 1


def test_aspect_row_reads_back_in_openquake(tmp_path):
    from openquake.hazardlib import nrml, sourceconverter
    cc, n = C.mfd(C.fit(C.runs(), "intraslab_intermediate"))
    npl = B.nps([(1.0, 350.0, 65.0, -90.0)])

    def read(o):
        bs = B.bands(o, cc, n)
        src = "".join(B.point(f"s{k}", -70.0, -30.0, 60.0, 95.0, [70.0, 80.0, 90.0], [0.3, 0.4, 0.3], m0, " ".join(f"{v:.5e}" for v in r),
                              npl, o["msr"], a) for k, (m0, r, a) in enumerate(bs))
        p = tmp_path / f"{B.bid(o)}.xml"
        p.write_text(B.HEAD + '<sourceModel name="t">\n' + src + "</sourceModel>\n</nrml>\n")
        conv = sourceconverter.SourceConverter(investigation_time=1.0, rupture_mesh_spacing=5.0, width_of_mfd_bin=0.1)
        ss = [s for grp in nrml.to_python(str(p), conv) for s in grp]
        mr = np.array(sorted(x for s in ss for x in s.get_annual_occurrence_rates()))
        return ss, mr

    s0, r0 = read(dict(B.REF))
    s1, r1 = read(OWN)
    assert len(s0) == 1 and s0[0].rupture_aspect_ratio == 1.0 and len(s1) == len(B.bands(OWN, cc, n))
    assert np.allclose(r0[:, 0], cc) and np.allclose(r1, r0, rtol=1e-12, atol=0)
    assert np.allclose([s.rupture_aspect_ratio for s in s1], [a for _, _, a in B.bands(OWN, cc, n)], atol=5e-4)
