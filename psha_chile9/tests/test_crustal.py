# Fault MFD shapes, the background lists, the join, the nodal planes and the manifests of src/psha9/crustal.
import json
import math

import numpy as np
import pandas as pd
import pytest

from psha9.crustal import background as BG
from psha9.crustal import build as B
from psha9.crustal import common as C
from psha9.crustal import faults as F
from psha9.crustal import join as J
from psha9.crustal import smooth as S
from psha9.stats import gr as G

RUN = C.out_dir()


def test_source_grid_sits_on_the_stats_bins():
    assert abs(C.CENTRES[0] - 5.0) < 1e-9
    assert np.allclose(G.centres()[G.kbin(C.CENTRES)], C.CENTRES)
    assert abs(C.FC[0] - F.MMIN) < 1e-9 and abs(J.CENTRES[J.K0] - F.MMIN) < 1e-9


@pytest.mark.parametrize("kind", F.SHAPES)
def test_every_shape_returns_its_target_moment_and_mmax_on_the_grid(kind):
    for mx in (6.0, 6.3, 7.14, 7.8):
        c, r = F.mfd(kind, 1.0, F.on_grid(mx), 1e17)
        assert abs((r * F.m0(c)).sum() / 1e17 - 1) < 1e-9
        assert abs(F.on_grid(mx) - round(F.on_grid(mx), 1)) < 1e-9 and F.on_grid(mx) >= F.MMIN
    assert F.on_grid(5.3) == F.MMIN and F.on_grid(7.14) == 7.1 and F.on_grid(7.15) == 7.2


def test_branch_moment_is_psi_mu_L_W_s():
    r, mx, mo = F.branch(100.0, 60.0, 180.0, 2.0, 1.0, 20.0, 0.8, "al2")
    W = 20.0 / math.sin(math.radians(60.0))
    assert abs(mo - 0.8 * F.MU * 1e5 * W * 1e3 * 2e-3) < 1e-3
    assert abs((r * F.m0(C.FC)).sum() / mo - 1) < 1e-9


@pytest.mark.parametrize("shape", ["taper", "trunc"])
def test_background_lists_give_the_fit(shape):
    for c in C.CLASSES:
        f = C.fit(c, shape)
        r = C.mfd(f)
        for M, key in ((5.0, "N5"), (6.0, "N6"), (7.0, "N7")):
            n = r[C.CENTRES >= M - 1e-6].sum()
            assert abs(n - f["row"][key]) <= 0.002 * f["row"][key] + 2e-5, (c, shape, key, n, f["row"][key])
        assert C.CENTRES[r > 0].max() == pytest.approx(f["mmax_bin"] + (C.FT["taper_end"] if shape == "taper" else 0.0))


def test_arc_mmax_is_fixed_and_the_declustered_corner_follows_kagan():
    f, g = C.fit("arc"), C.fit("arc", rates="declustered")
    assert f["mmax_bin"] == 7.7 and g["mmax_bin"] == 7.7
    assert abs(f["corner"] - G.kagan_corner(f["mmax"], f["b"])) < 0.003
    assert abs(g["corner"] - G.kagan_corner(g["mmax"], g["b"])) < 0.003


def test_join_keeps_the_fit_below_6_and_never_goes_negative():
    fit = C.mfd(C.fit("forearc"))
    fault = np.zeros(J.CENTRES.size)
    fault[J.CENTRES >= 5.95] = 0.4 * fit[J.CENTRES >= 5.95]
    bg = J.background(fit, fault)
    assert np.allclose(bg[J.CENTRES < 5.95], fit[J.CENTRES < 5.95])
    assert (bg >= 0).all() and np.allclose((bg + fault)[fit > 0], fit[fit > 0])


def test_background_stays_zero_above_the_first_bin_the_faults_fill():
    fit = C.mfd(C.fit("arc"))
    fault = np.zeros(J.CENTRES.size)
    fault[(J.CENTRES >= 5.95) & (J.CENTRES <= 7.05)] = 10.0
    bg = J.background(fit, fault)
    assert (bg[J.CENTRES >= 5.95] == 0).all() and np.allclose(bg[J.CENTRES < 5.95], fit[J.CENTRES < 5.95])


def test_nodal_plane_rows_sum_to_one():
    for k in list(C.CLASSES) + ["arc_north"]:
        rows = BG.npd_rows(k)
        assert abs(sum(float(p) for p, *_ in rows) - 1) < 1e-9 and all(float(p) > 0 for p, *_ in rows)


def test_field_keeps_the_weight_of_every_event():
    x, y = np.meshgrid(np.arange(-72, -68, 0.1), np.arange(-35, -31, 0.1))
    gl, ga = x.ravel(), y.ravel()
    rng = np.random.default_rng(0)
    el, ea, w = rng.uniform(-71, -69, 15), rng.uniform(-34, -32, 15), rng.uniform(0.2, 1, 15)
    f = S.field(S.dist(el, ea, gl, ga), w, S.radii(el, ea, 3))
    assert abs(f.sum() / w.sum() - 1) < 1e-12
    assert (S.cells(gl, ga, np.array([-70.0, -60.0]), np.array([-33.0, -33.0])) >= 0).tolist() == [True, False]


@pytest.mark.skipif(not (RUN / "run.yaml").exists(), reason="no run")
def test_run_fagnano_is_one_system_source_and_every_source_lies_in_the_grid():
    s = pd.read_csv(RUN / "tables" / "fault_sources.csv")
    a = s[(s.db == "A") & (s.fault_pad == 0.0)]
    assert (a.fid.str.contains(r"\+")).sum() == 1 and not a.fid.isin(["CL-056b", "AR-0056a"]).any()
    g = C.grid()
    srcs, _ = F.load("A")
    assert all((S.cells(g.lon.to_numpy(), g.lat.to_numpy(), *np.asarray(t).T) >= 0).any() for t in srcs.trace)


@pytest.mark.skipif(not (RUN / "run.yaml").exists(), reason="no run")
def test_run_manifests_add_up_and_rates_read_back():
    B.check(RUN / "nrml")
    tj = json.loads((RUN / "nrml" / "tree.json").read_text())
    rt = pd.read_csv(RUN / "tables" / "rates.csv")
    bgN = rt[rt.file == tj["paths"][0]["files"][0]].N.sum()
    assert bgN > 0 and (RUN / "nrml" / tj["paths"][0]["files"][1]).exists()
    if (RUN / "tables" / "oqcheck.csv").exists():
        q = pd.read_csv(RUN / "tables" / "oqcheck.csv")
        # the rates of a multi-fault source are written to 10 decimals per rupture: 6e-5 over the 39 000 of the inversion
        assert (np.abs(q.N - q.N_oq) / q.N).max() < 1e-4 and np.allclose(q.m_top, q.m_top_oq)


@pytest.mark.skipif(not (RUN / "run.yaml").exists(), reason="no run")
def test_run_tree_holds_the_two_fault_systems_at_a_half_each():
    """Item 34, on the run: the single-fault paths take a half, a 36th each, with the background of the single faults;
    the multi-fault paths the other half. A run built before 15 Dec has the multi-fault system alone."""
    import yaml
    if "seg" not in yaml.safe_load((RUN / "run.yaml").read_text())["model"]["tree"]["system"]["options"]:
        pytest.skip("a run of before 15 Dec: the multi-fault system alone")
    tj = json.loads((RUN / "nrml" / "tree.json").read_text())
    w = {k: sum(p["weight"] for p in tj["paths"] if p["branches"]["system"] == k) for k in ("mf", "seg")}
    assert abs(w["mf"] - 0.5) < 1e-12 and abs(w["seg"] - 0.5) < 1e-12
    sp = [p for p in tj["paths"] if p["branches"]["system"] == "seg"]
    assert len(sp) == 18 and all(abs(p["weight"] - 1 / 36) < 1e-12 for p in sp) and len({p["files"][0] for p in sp}) == 1
    row = next(r for r in json.loads((RUN / "nrml" / "tornado.json").read_text())["rows"] if r["id"] == "segmented")
    assert {tuple(b["files"]) for b in row["branches"]} == {tuple(p["files"]) for p in sp if p["branches"]["psi_seg"] == B.REF["psi"]}
    ids = {r["id"] for r in json.loads((RUN / "nrml" / "tornado.json").read_text())["rows"]}
    assert {"u3_free_m72", "fagnano_yc"} <= ids and any(i.startswith("LOFS_z12_") for i in ids)


def test_multifault_unit_rates_count_each_unit_once():
    one = np.zeros(F.NB)
    one[0] = 1.0
    sl = pd.DataFrame(dict(fid=["a", "b", "c"], cls=["patagonia", "patagonia", "arc"], lon=[-70.0, -69.0, -72.0], lat=[-54.0, -54.2, -40.0], L=[50.0, 80.0, 30.0]))
    s = sl.assign(members=[("a",), ("b",), ("c",)])
    r = dict(key="k", other={}, extra_idx=np.array([], int), extra_rates=[], fault_rates=[one, 2 * one, 4 * one], members=[(0, 1)], scenario_rates=[8 * one])
    out = B.mf_cls(r, {"k": sl}, s, np.zeros((3, len(F.BR), F.NB)), F.BR[0][0])
    n = {u: float(out[u].sum()) for u in C.UNITS}
    # Patagonia is class and region at once: its sections (1 + 2) and the linked rupture (8) once; the arc section in
    # its class and in its region
    assert n["patagonia"] == 11 and n["arc"] == n["lofs"] == 4 and n["backarc"] == n["forearc"] == n["arc_north"] == 0


def test_lofs_region_limit_is_the_same_in_the_crustal_and_the_stats_settings():
    import re
    m = re.search(r"arc_lofs: \{cls: arc, lat_max: (-?[\d.]+)", (C.ROOT / "config/stats.yaml").read_text())
    assert float(m.group(1)) == C.RG["lofs_lat"] == -37.8
    from psha9.crustal import multifault as MF
    assert max(max(p[1] for p in t) for t in MF.system("lofs").trace) < C.RG["lofs_lat"]


def test_regions_partition_the_classes_and_their_fits_sum_to_the_class_rate():
    k = C.cells()
    for c, parts in (("forearc", ("forearc_inland", "forearc_offshore")), ("arc", ("arc_north", "lofs"))):
        r = C.region_of(np.full(len(k), c, object), k.lon, k.lat)
        assert set(np.unique(r)) <= set(parts)
        f = {p: C.region_fit(p) for p in parts}
        assert all(f[p]["nev"] > 0 for p in parts)
        assert all(abs(f[p]["b"] - C.fit(c)["b"]) < 1e-12 for p in parts)
        tot = sum(G.n_ge(f[p], 5.0) for p in parts)
        assert abs(tot / G.n_ge(C.fit(c), 5.0) - 1) < 0.01, (c, tot)
        assert abs(sum(f[p]["rate"] for p in parts) - C.fit(c)["rate"]) < 1e-9


def test_model_background_is_cut_where_faults_are_mapped_and_joined_offshore():
    fault = np.zeros(J.CENTRES.size)
    for r in ("lofs", "forearc_inland", "patagonia"):
        fit = C.mfd(C.region_fit(r))
        bg = J.model_bg(fit, fault, r)
        assert np.allclose(bg[J.CENTRES < J.CUT - 0.05], fit[J.CENTRES < J.CUT - 0.05]) and (bg[J.CENTRES >= J.CUT - 0.05] == 0).all()
    fit = C.mfd(C.region_fit("forearc_offshore"))
    assert np.allclose(J.model_bg(fit, fault, "forearc_offshore"), fit)


def test_fagnano_sections_run_along_strike_and_link_as_contiguous_runs():
    from psha9.crustal import multifault as MF
    s = MF.system("fagnano")
    mid = np.array([(u[0] + u[-1]) / 2 for u in s.utm])
    assert (np.diff(mid[:, 0]) > 0).all() and s.fid.iloc[0] == "CL-056b" and s.fid.str.startswith("AR").iloc[-1]
    ch, t = MF.scenarios(s, "fagnano", 15.0, True)
    n = len(s)
    assert len(ch) == n * (n - 1) // 2 and tuple(range(n)) in ch and all(c == tuple(range(c[0], c[-1] + 1)) for c in ch)
    assert abs(t.L.max() - s.L.sum()) < 1e-6 and t.pass_coulomb.all()
    sl = MF.system("lofs")
    assert MF.scenarios(sl, "lofs", 15.0, True)[0] and len(MF.scenarios(sl, "lofs", 15.0, False)[0]) >= len(MF.scenarios(sl, "lofs", 15.0, True)[0])


def test_linked_sections_are_not_single_fault_sources_of_the_multi_fault_file():
    from psha9.crustal import multifault as MF
    S = {k: MF.system(k) for k in MF.SY}
    s = F.sources(F.read("A"))
    other = B.mf_other(S, s)
    assert not other[s.system.to_numpy()].any() and other.sum() == len(s) - 1 - len(S["lofs"])
    assert not s.fid.isin(S["lofs"].fid)[other].any()


def test_u3_form_reproduces_the_psha_chile8_run14_rates():
    from pathlib import Path
    from psha9.crustal import multifault as MF
    from psha9.crustal import u3 as U
    D = Path(__file__).parent / "data" / "u3_run14"
    inp = np.load(D / "inputs.npz", allow_pickle=True)
    ref = np.load(D / "run14_nocap_u3.npz", allow_pickle=True)
    s = MF.system("lofs")
    assert list(s.fid) == list(inp["slr_fid"]) and np.allclose(s.dip, inp["slr_dip"]) and np.allclose(s.L, inp["slr_L"], rtol=1e-6)
    p = json.loads((C.ROOT / "data/raw/faults/coulomb/lofs_u3_paths_2026-11-27.json").read_text())
    sub, pth = pd.DataFrame(p["sub"]), p["paths"]
    for z, cases in ((15.0, ((1.0, "BG_1"), (1.0, "BG_2"), (1.2, "BG_1"), (1.2, "BG_2"))), (20.0, ((1.2, "BG_1"),))):
        src, A = U.sources(s, sub, pth, z, "HB08")
        assert len(src) == int(inp[f"nsrc_{z:g}_1"])
        assert np.allclose([q["mw"] for q in src], inp[f"mw_{z:g}_1"])
        if z == 15.0:
            assert [" ".join(map(str, q["members"])) for q in src] == list(inp["src_members"])
            assert np.allclose([q["area"] for q in src], inp["src_area"])
        S = U.slipmat(src, len(sub))
        for f, bg in cases:
            bud = inp[f"bud_{z:g}_{f:g}"]
            tg = np.clip(inp["inc"] * inp[f"fon_{bg}"], 0, None)
            G, d, xmin, kb = U.system(src, S, A, bud, tg, 7.85, mask=inp[f"inreg_{z:g}_{f:g}"])
            rate, x, st = U.solve(G, d, xmin, kb)
            r = ref[f"UCERF3 Coulomb|{z}|{f}|hb08|nan|{bg}"]
            # bounded least squares picks one vertex of the solution set; the per-bin totals agree to the solver's play
            assert np.allclose(rate.sum(axis=0), r, rtol=1e-2, atol=2e-5) and abs(rate.sum() / r.sum() - 1) < 2e-3, (z, f, bg, np.abs(rate.sum(axis=0) - r).max())


def test_path_rules_reproduce_the_frozen_15km_scenarios():
    from psha9.crustal import multifault as MF
    from psha9.crustal import rupset as RS
    sl = MF.system("lofs")
    sl["main"] = sl.sr >= 1.0  # the frozen set linked the main traces only
    ch = RS.scenarios(RS.ruptures(sl, 15.0)[0])
    ref = [tuple(c) for c in json.loads((C.ROOT / "data/raw/faults/coulomb/lofs_scenarios_2026-11-22.json").read_text())["strict15"]]
    assert ch == ref and len(ch) == 75
    assert all(len(set(c)) == len(c) and sl.main[list(c)].all() for c in ch)


def test_u2_shape_splits_the_moment_as_ucerf2():
    sp = F.SP
    c, r = F.mfd("u2", 1.0, 7.2, 1e17)
    g = np.where(np.abs(c - 7.2) <= sp["u2_cut"] * sp["u2_sig"] + 1e-9, np.exp(-0.5 * ((c - 7.2) / sp["u2_sig"]) ** 2), 0.0) * F.m0(c)
    assert abs((r * F.m0(c))[c > 7.2].sum() / 1e17 - sp["u2_char"] * g[c > 7.2].sum() / g.sum()) < 1e-9
    low = c < 7.2 - sp["u2_cut"] * sp["u2_sig"] - 1e-9
    assert np.allclose(r[low][1:] / r[low][:-1], 10 ** (-0.1))
    assert c[-1] == pytest.approx(7.4) and c[0] == pytest.approx(F.MMIN)
    c, r = F.mfd("u2", 1.0, F.on_grid(sp["u2_gr_mmin"]), 1e17)
    assert abs((r * F.m0(c)).sum() / 1e17 - 1) < 1e-9 and r[c < sp["u2_gr_mmin"] - 2 * sp["u2_sig"] - 1e-9].sum() == 0


def test_off_system_faults_as_unlinked_members_of_the_sherifs_run():
    from psha9.crustal import multifault as MF
    S = {k: MF.system(k) for k in MF.SY}
    s = F.sources(F.read("A"))
    xi = np.flatnonzero(B.mf_other(S, s) & J.unit_masks(s)["lofs"])
    sl = S["lofs"]
    s2, bud = MF.members(sl, s.iloc[xi], 0.8)
    assert len(xi) > 0 and len(s2) == len(sl) + len(xi) and list(s2.fid[:len(sl)]) == list(sl.fid) and list(s2.fid[len(sl):]) == list(s.fid.iloc[xi])
    assert np.allclose(bud, 0.8 * s2.sr) and np.allclose(bud[:len(sl)], MF.budget(sl, 0.8))
    assert not s2.fid.duplicated().any()
    ch = MF.scenarios(sl, "lofs", 15.0, True)[0]
    assert max(max(c) for c in ch) < len(sl)


def test_off_system_faults_as_single_section_members_of_the_inversion():
    from psha9.crustal import multifault as MF, rupset as RS, u3 as U
    S = {k: MF.system(k) for k in MF.SY}
    s = F.sources(F.read("A"))
    xi = np.flatnonzero(B.mf_other(S, s) & J.unit_masks(s)["lofs"])
    sl, extra = S["lofs"], s.iloc[xi]
    n = len(sl)
    s2, bud = MF.members(sl, extra, 0.8)
    # the whole-fault scenarios as paths: every subsection of every member trace
    sub = RS.subsections(s2)[["fault", "k", "L"]]
    fa = sub.fault.to_numpy()
    pth = [dict(faults=list(c), subs=[int(i) for f in c for i in np.flatnonzero(fa == f)], L=float(sl.L[list(c)].sum()))
           for c in MF.scenarios(sl, "lofs", 15.0, True)[0]]
    src, A = U.sources(s2, sub, pth, 15.0, "Le2010")
    fa = sub.fault.to_numpy()
    assert sorted(set(fa)) == list(range(len(s2))) and (np.diff(fa) >= 0)[fa[1:] >= n].all()
    whole = [q for q in src if q.get("whole")]
    assert len(whole) == len(s2) and all(q["mw"] >= F.MMIN for q in src)
    assert all(max(q["faults"]) < n for q in src if len(q["faults"]) > 1)
    assert np.allclose(bud[fa][fa >= n], 0.8 * extra.sr.to_numpy()[fa[fa >= n] - n])
    tg, nm = U.target(J.fits()[("lofs", "taper")])
    assert np.allclose(tg, nm) and np.isclose(tg.sum(), J.nge(J.fits()[("lofs", "taper")], F.MMIN), rtol=1e-6)


def test_annealed_solve_gives_the_exact_bin_sums_and_spreads_the_ruptures():
    """One fault, 20 subsections of 5 x 15 km, every run of two or more a rupture: the annealed mean has the same
    sums per bin as the exact solve, an energy within 0.1 % of it, and more ruptures above the water level."""
    from scipy import sparse
    from psha9.crustal import u3 as U
    n, z, sr = 20, 15.0, 3.0
    A = np.full(n, 5.0 * z)
    rups = [(a, a + k) for k in range(2, n + 1) for a in range(n - k + 1)]
    mw = np.array([F.on_grid(F.leonard(A[a:b].sum(), 0.0)) for a, b in rups])
    area = np.array([A[a:b].sum() for a, b in rups]) * 1e6
    src = [dict(members=tuple(range(a, b)), mw=float(mw[i]), area=float(area[i])) for i, (a, b) in enumerate(rups)]
    S = U.slipmat(src, n)
    mo = F.MU * (A * 1e6).sum() * sr * 1e-3
    tg = np.zeros(F.NB)
    cg, rg = F.mfd("al2", 1.0, mw.max(), mo * 0.5)
    tg[:len(F.grid(cg, rg, int(round((mw.max() - F.MMIN) / F.DM)) + 1))] = F.grid(cg, rg, int(round((mw.max() - F.MMIN) / F.DM)) + 1)
    G, d, xmin, kb = U.system(src, S, A, np.full(n, sr), tg, mw.max(), smooth=0.0, norm=None)
    _, xb, sb = U.solve(G, d, xmin, kb)
    _, xa, sa = U.anneal(G, d, xmin, kb, runs=4, iters=int(1e6), seed=1)
    bb, ba = np.bincount(kb, xb, minlength=F.NB), np.bincount(kb, xa, minlength=F.NB)
    assert np.allclose(ba[bb > 0], bb[bb > 0], rtol=5e-3)
    assert sa["energy"] <= sb["energy"] * 1.001
    assert sa["above_mean"] > (xb - xmin > 1e-12).mean()


def test_annealing_returns_the_best_state_of_every_run_and_repeats():
    """Item 35: a run returns the state of lowest energy it passed through (at a high temperature the last state is
    worse), the energy it reports is that state's, and the seeds are fixed, so two solves are the same."""
    from scipy import sparse
    from psha9.crustal import u3 as U
    rng = np.random.default_rng(0)
    G = sparse.random(60, 40, density=0.3, random_state=1, format="csc")
    d = G @ rng.random(40)
    xmin, kb = np.full(40, 1e-3), np.zeros(40, int)
    e0 = float((d ** 2).sum())
    for t0, iters in ((1e6, 400000), (1.0, 200000)):
        a = U.anneal(G, d, xmin, kb, runs=3, iters=iters, t0=t0, seed=5)[2]
        b = U.anneal(G, d, xmin, kb, runs=3, iters=iters, t0=t0, seed=5)[2]
        assert np.array_equal(a["X"], b["X"]) and (a["X"] >= 0).all()
        e = np.array([float(((G @ x - d) ** 2).sum()) for x in a["X"]])
        assert np.allclose(e, a["energies"], rtol=1e-6, atol=1e-9) and (e <= e0).all()
    c = U.anneal(G, d, xmin, kb, runs=3, iters=200000, t0=1.0, seed=6)[2]
    assert not np.array_equal(a["X"], c["X"])


def test_inversion_rows_start_at_the_first_bin_enough_sources_reach():
    from psha9.crustal import u3 as U
    kb = np.r_[np.full(6, 1), np.full(528, 2), np.full(20, 3), np.full(40, 5)]
    r = U.first_bin(kb)
    assert list(np.flatnonzero(r)) == [2, 3, 5] and r.size == F.NB


def test_tree_holds_the_two_fault_systems_at_a_half_each():
    """Item 34: the single-fault system beside the multi-fault one at 0.5 / 0.5; 9 SHERIFS and 18 single-fault paths
    at 1/36, 3 inversion paths at 1/12."""
    from itertools import product
    T = B.M["tree"]
    cases = [(15.0, p, sc, 15.0, True, me) for p, sc, me in product(T["psi"]["options"], T["scaling"]["options"], T["method"]["options"])]
    mff = {k: dict(method=k[5], psi=k[1], scaling=k[2], file=f"cr_mf_A_{k[5]}_psi{B.tag(k[1])}_{k[2]}.xml", sections="cr_sections_A.xml") for k in cases}
    segf = [dict(psi=p, fshape=k, file=f"cr_seg_A_psi{B.tag(p)}_{k}.xml") for p in C.FM["psi"] for k in F.SHAPES]
    sets, paths = B.tree(cases, mff, segf, lambda key: f"bg_{key[5]}.xml", "bg_seg.xml", "full", 0.8)
    assert T["system"]["options"] == ["mf", "seg"] and {s["id"] for s in sets} == {"system", "method", "psi", "scaling", "psi_seg", "fshape"}
    w = lambda **kw: [p["weight"] for p in paths if all(p["branches"].get(k) == v for k, v in kw.items())]
    assert np.isclose(sum(w(system="mf")), 0.5) and np.isclose(sum(w(system="seg")), 0.5) and np.isclose(sum(p["weight"] for p in paths), 1.0)
    assert len(w(method="sherifs")) == 9 and np.allclose(w(method="sherifs"), 1 / 36) and len(w(method="u3")) == 3 and np.allclose(w(method="u3"), 1 / 12)
    assert len(w(system="seg")) == 18 and np.allclose(w(system="seg"), 1 / 36) and len({p["id"] for p in paths}) == 30
    seg = [p for p in paths if p["branches"]["system"] == "seg"]
    assert {(p["branches"]["psi_seg"], p["branches"]["fshape"]) for p in seg} == set(product(C.FM["psi"], F.SHAPES))
    assert all(p["files"][0] == "bg_seg.xml" and len(p["files"]) == 2 for p in seg) and all(p["branches"]["psi"] == 0.8 or p["branches"]["method"] == "sherifs" for p in paths if "psi" in p["branches"])
    assert all("psi" not in p["branches"] for p in paths if p["branches"].get("method") == "u3")


def test_tornado_has_the_three_rows_of_15_dec():
    assert B.MROW == {"u3_m72": 7.2} and B.FSH == {"sherifs_fagyc": "YC"} and set(B.MROW) <= set(B.INV)
    assert B.M["tornado"]["mf_thickness"] == B.MFC["thickness_rows"] == [20.0, 12.0]


def test_inversion_rows_end_at_the_top_and_slow_subsections_divide_by_sr_min():
    """page_2014 eq. 1: a slip row is divided by its rate, by sr_min where the rate is below it; the MFD rows run to
    the top and a source above it sits in none."""
    from psha9.crustal import u3 as U
    n, z = 6, 15.0
    A = np.full(n, 5.0 * z)
    rups = [(a, a + k) for k in range(2, n + 1) for a in range(n - k + 1)]
    src = [dict(members=tuple(range(a, b)), mw=F.on_grid(F.leonard(A[a:b].sum(), 0.0)), area=A[a:b].sum() * 1e6) for a, b in rups]
    S = U.slipmat(src, n)
    bud = np.array([0.05, 0.05, 3.0, 3.0, 3.0, 3.0])
    mw = np.array([q["mw"] for q in src])
    top = np.unique(mw)[-2]
    G = U.system(src, S, A, bud, np.full(F.NB, 1e-3), top)[0].toarray()
    nb = int((C.FC <= top + 1e-6).sum())
    assert G.shape[0] == 2 * n + nb
    assert np.allclose(G[:n], (U.U["wn"] / np.maximum(bud, U.U["sr_min"]))[:, None] * S.toarray())
    assert U.U["sr_min"] == 0.1 and (bud < U.U["sr_min"]).any()
    above = mw > top + 1e-6
    assert above.any() and not G[2 * n:, above].any() and G[2 * n:, ~above].any(axis=0).all()


def test_inversion_branch_with_and_without_the_implied_coupling(tmp_path, monkeypatch):
    """The top is the class Mmax of the region and no source lies above it; with the implied coupling the budget is
    c times psi x slip rate, without it psi x slip rate (the solver replaced by the water level alone)."""
    from psha9.crustal import multifault as MF, u3 as U
    S = {k: MF.system(k) for k in MF.SY}
    s = F.sources(F.read("A"))
    xi = np.flatnonzero(B.mf_other(S, s) & J.unit_masks(s)["lofs"])
    sl, extra = S["lofs"], s.iloc[xi]
    fit = J.fits()[("lofs", "taper")]
    rows = []
    monkeypatch.setattr(U, "anneal", lambda G, d, xmin, kb: (rows.append(G.shape[0]), xmin, dict(energy=0.0, status=0, solver="none", energies=[], above=[], X=[])))
    a = U.branch(tmp_path, "lofs", sl, 15.0, 0.8, "Le2010", fit, extra)
    f = U.branch(tmp_path, "lofs", sl, 15.0, 0.8, "Le2010", fit, extra, implied=False)
    # item 36: the catalogue rows only up to Mw 7.2, the sources still up to the top: five rows fewer (7.3 to 7.7)
    m = U.branch(tmp_path, "lofs", sl, 15.0, 0.8, "Le2010", fit, extra, implied=False, mrow=7.2)
    assert m["name"] == f["name"] + "_m7.2" and m["mtop"] == f["mtop"] and m["n_sources"] == f["n_sources"] and rows[1] - rows[2] == 5 and rows[0] == rows[1]
    # item 35: the rows start at the first bin enough sources reach: 6.1 here, 6.2 under Wells–Coppersmith (6 sources at 6.1)
    w = U.branch(tmp_path, "lofs", sl, 15.0, 0.8, "WC1994", fit, extra)
    assert a["mmin_fill"] == f["mmin_fill"] == 6.1 and w["mmin_fill"] == 6.2 and U.U["min_reach"] == 30
    assert a["mtop"] == f["mtop"] == C.unit_fit("lofs")["mmax_bin"] == C.FT["mmax_fixed"]["arc"]
    assert a["paths"]["mw"].max() <= a["mtop"] + 1e-6 and a["name"] + "_free" == f["name"] and a["implied"] and not f["implied"]
    assert np.isclose(a["coupling"], f["coupling"]) and 0 < a["coupling"] < 1
    # the water level is a share of the budget's moment, so the slip it spends follows the budget used
    assert np.allclose(f["slip_left"], f["slip_left_c"]) and np.allclose(a["slip_left_c"], f["slip_left"])
    assert np.allclose(1 - a["slip_left"], a["coupling"] * (1 - f["slip_left"]))


def test_background_of_an_inversion_branch_keeps_the_bins_below_its_first_filled_one():
    """Decision 17: in the LOFS region the background runs to the first bin the branch's faults fill (6.1 for a
    two-subsection rupture), the plain cut stays at 6.0."""
    fit = np.exp(-C.CENTRES)
    fm = np.zeros(C.CENTRES.size)
    bg0, bg1 = J.model_bg(fit, fm, "lofs"), J.model_bg(fit, fm, "lofs", 6.1)
    k6, k61 = np.argmin(np.abs(C.CENTRES - 6.0)), np.argmin(np.abs(C.CENTRES - 6.1))
    assert bg0[k6] == 0 and bg1[k6] == fit[k6] and bg1[k61] == 0 and np.all(bg1[:k6] == fit[:k6])


def test_subsection_planes_sit_on_the_subsection_ends():
    """Decision 19: a subsection of a trace written as one section whose top edge is the piece's two ends."""
    from psha9.crustal import nrml as X, rupset as RS
    from pyproj import Transformer
    s = pd.DataFrame([dict(trace=[(-72.3, -41.5), (-72.1, -41.2), (-72.0, -40.9)], dip=90.0)])
    sub = RS.subsections(s)
    back = Transformer.from_crs("EPSG:32719", "EPSG:4326", always_xy=True).transform
    ll = [[back(r.x0, r.y0), back(r.x1, r.y1)] for r in sub.itertuples()]
    pls = [X.planes(np.asarray(q), 15.0, 90.0) for q in ll]
    assert len(sub) == max(1, int(round(sub.L.sum() / RS.P["sub_km"]))) and all(len(p) == 1 for p in pls)
    assert np.allclose(pls[0][0][0][:2], (-72.3, -41.5), atol=1e-4) and np.allclose(pls[-1][0][1][:2], (-72.0, -40.9), atol=1e-4)
    assert np.allclose([p[0][2][2] for p in pls], 15.0)


def test_thickness_by_class_with_the_slab_cap_on_the_forearc():
    """Arc 15 km, backarc 20, Fagnano 15, forearc 30 but not below the slab top under the trace; the linked systems
    run at the thickness of their class; the width follows the dip whatever it is, and the moment rate the width."""
    s, rr = F.load("A")
    zc = C.FM["thickness"]
    for c in ("arc", "backarc", "patagonia"):
        assert (s.z[s.cls == c] == zc[c]).all()
    fo = s[s.cls == "forearc"]
    top = np.array([F.slab_top(t) for t in fo.trace])
    assert np.allclose(fo.z, np.minimum(zc["forearc"], np.floor(top))) and (fo.z < zc["forearc"]).any() and (top > 0).all()
    assert zc["arc"] == zc["patagonia"] == C.CFG["multifault"]["thickness"][0]
    q = s.iloc[int(np.argmin(s.dip))]
    _, mx, mo = F.branch(q.L, q.dip, q.rake, q.sr, q.b, q.z, 0.8, "al2")
    W = q.z / np.sin(np.radians(q.dip))
    assert W > 2 * q.z and np.isclose(mo, 0.8 * F.MU * q.L * 1e3 * W * 1e3 * q.sr * 1e-3) and mx == q.mmax


def test_hypocentre_depths_per_class_lie_in_the_layer_and_the_three_add_up():
    from psha9.crustal import background as BG
    from psha9.crustal import nrml as X
    h, P = BG.depths(), C.CFG["background"]["point"]
    for c in C.CLASSES:
        t3 = h[c]["three"]
        assert P["usd"] <= t3[0] <= h[c]["one"] == t3[1] <= t3[2] <= P["lsd"] and h[c]["n"] >= 1
    for k in list(C.CLASSES) + ["arc_north"]:
        three = B.hypo(k, True)
        assert abs(sum(p for p, _ in three) - 1) < 1e-9 and len({z for _, z in three}) == len(three)
    assert B.hypo("arc_north") == [(1.0, h["arc"]["one"])]
    x = X.point("p", -70.0, -30.0, 0.0, 30.0, B.hypo("forearc", True), "Active Shallow Crust", "", "WC1994", 1.0, [(1.0, 0, 90, 0)])
    assert x.count("<hypoDepth ") == len(B.hypo("forearc", True)) and 'probability="0.3334"' in x


def test_sherifs_runs_repeat_with_the_seed_of_the_wrapper(tmp_path, monkeypatch):
    """Two builds of one branch (25 seeded runs each, seeds 805 to 829; item 35) give the same rates and the runs
    differ among them; runs made one at a time are those made several at a time; a Youngs–Coppersmith target is
    another input and another result (item 36)."""
    import os
    import toml
    from psha9.crustal import multifault as MF
    if not os.path.exists(MF.SH["python"]) or not os.path.exists(MF.SH["repo"]):
        pytest.skip("no SHERIFS environment on this machine")
    assert MF.SH["runs"] == 25 and MF.SH["seed"] == 805 and MF.SH["workers"] > 1
    s = MF.system("fagnano")
    ch = MF.scenarios(s, "fagnano", 15.0, True)[0]
    b = C.unit_fit("patagonia")["b"]
    r = [MF.branch(tmp_path / k, "fagnano", s, ch, 15.0, 0.8, "Le2010", b, tmp_path / f"{k}.log") for k in ("a", "b")]
    assert np.array_equal(r[0]["fault_rates"], r[1]["fault_rates"]) and np.array_equal(r[0]["scenario_rates"], r[1]["scenario_rates"])
    assert np.array_equal(r[0]["n6_runs"], r[1]["n6_runs"]) and len(set(np.round(r[0]["n6_runs"], 12))) > 5 and len(r[0]["n6_runs"]) == 25
    monkeypatch.setitem(MF.SH, "runs", 4)
    monkeypatch.setitem(MF.SH, "workers", 1)
    c = MF.branch(tmp_path / "c", "fagnano", s, ch, 15.0, 0.8, "Le2010", b, tmp_path / "c.log")
    assert np.array_equal(c["n6_runs"], r[0]["n6_runs"][:4])
    y = MF.branch(tmp_path / "c", "fagnano", s, ch, 15.0, 0.8, "Le2010", b, tmp_path / "c.log", shape="YC")
    assert y["name"] == c["name"] + "_yc" and not np.allclose(y["scenario_rates"], c["scenario_rates"])
    lt = [toml.load(tmp_path / "c" / "sherifs" / "input" / f"{q['name']}_r1" / "LT.toml")["MFD_shape"] for q in (c, y)]
    assert lt[0] == [["GR", f"{b:.3f}"]] and lt[1] == [["YC", f"{b:.3f}"]]


def test_database_A_of_the_final_run_has_fagnano_at_rake_0_and_the_mesamavida_fault():
    """The database prepared beside data/raw (data/for_raw) until Pablo copies it in; then data/raw itself."""
    import geopandas as gpd
    f = C.ROOT / "data/for_raw/faults/faults_A_2026-11-22.shp"
    g = gpd.read_file(f) if f.exists() else F.read("A")
    fg = g[g.system == "Magallanes–Fagnano"]
    assert len(fg) == 6 and (fg.rake == 0).all() and (fg.dip == 90).all() and np.allclose(fg.sr, 5.9)
    m = g[g.fid == "CHAF-390601"].iloc[0]
    assert m.dip == 35 and m.sr == 0.58 and m.rake == 90 and 25 < m.length < 27 and len(g) == 138


def test_fault_buffers_cut_the_background_inside_and_keep_it_outside():
    from psha9.crustal import background as BG
    buf, bt = BG.buffers("A")
    assert buf.is_valid and len(bt) >= 130 and (bt.reach_km[bt.dip >= 90] == 0).all() and (bt.reach_km[bt.dip < 90] > 0).all()
    s = F.sources(F.read("A"), split_system=True)
    tr = np.asarray(s.trace.iloc[0], float)
    assert BG.inside("A", [tr[len(tr) // 2][0]], [tr[len(tr) // 2][1]])[0] and not BG.inside("A", [-60.0], [-30.0])[0]
    k = C.cells()
    ins = BG.inside("A", k.lon, k.lat)
    assert 0 < ins.mean() < 0.5
    fit = np.exp(-C.CENTRES)
    hi, i60 = C.CENTRES >= J.CUT - 1e-6, int(np.argmin(np.abs(C.CENTRES - 6.0)))
    J.OUT["_t"] = 0.25
    try:
        bg, bg1 = J.model_bg(fit, None, "_t"), J.model_bg(fit, None, "_t", 6.1)
        assert np.allclose(bg[~hi], fit[~hi]) and np.allclose(bg[hi], 0.25 * fit[hi]) and np.isclose(bg1[i60], fit[i60])
        lists = {r: (fit, J.CUT) for r in C.REGIONS}
        assert set(B.joined({(r, "taper"): fit for r in C.REGIONS}, None)) == set(lists)
    finally:
        del J.OUT["_t"]
    # the Liquiñe–Ofqui region is cut whole: nothing of its pattern is left above the cut, the others keep a share
    pat = pd.DataFrame(dict(lon=k.lon, lat=k.lat, **{c: 1.0 for c in C.CLASSES}))
    sh = BG.outside_share(pat, "A")[0]
    assert J.WHOLE == {"lofs"} and sh["lofs"] == 0 and 0 < sh["arc"] < sh["arc_north"] < 1 and 0.5 < sh["backarc"] < 1
