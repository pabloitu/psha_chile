"""T5 and T6 on a finished STATS run, ported from psha_chile8 fits/run_declustered.py, figs_declustered.py and
run_pad.py. Writes a new run: the files of the base run, the fits of every unit on each declustered catalogue
(the completeness table and Mmax of the full catalogue, D-STA-13) with the scoring for the co-authors, and the fits
at the Mmax pads of D-STA-10.

Usage: python -m psha9.stats.extend [quick]
"""
import datetime
import shutil
import sys
from multiprocessing import Pool

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

from . import figs as FG
from . import gr as G
from . import run as R
from . import table as TB

ROOT, S, F = R.ROOT, R.S, R.F
X = S["extend"]
NAMES = {"full": "Full catalogue", "gk": "Gardner–Knopoff", "gk_gruenthal": "Grünthal", "gk_uhrhammer": "Uhrhammer", "nn": "Nearest neighbour"}
COL = {"full": "0.15", "gk": "#4c72b0", "gk_gruenthal": "#8172b3", "gk_uhrhammer": "#55a868", "nn": "#dd8452"}


def setup(base):
    """Catalogue, units, completeness tables and clusters exactly as the base run had them."""
    info = yaml.safe_load((base / "run.yaml").read_text())
    cat, dat = (ROOT / info["reads"][k] for k in ("catalog", "data"))
    lim, area = R.geometry(dat)
    U = R.units(lim)
    d = R.load(cat, lim, area, U)
    te = float(d.t.max()) + 1 / 366
    st = pd.read_csv(base / "completeness_steps.csv")
    T = {k: sorted(zip(g.mw_from.round(1), g.complete_since)) for k, g in st.groupby("series")}
    U = R.rule(d, U, T)
    dec = {k: pd.read_csv(base / f"declustered_{k}.csv").set_index("event_id") for k in S["decluster"]["methods"]}
    d["cl"] = pd.factorize(d.event_id.map(dec[S["decluster"]["cluster"]].cluster).fillna(d.event_id))[0]
    return info, cat, dat, U, d, te, T, dec


def declustered(d, k):
    """The catalogue with the unit weights of the removed events set to 0."""
    x = d.copy()
    c = [q for q in x.columns if q.startswith("W_")]
    x[c] = x[c].to_numpy() * k[:, None]
    return x


def keep(d, dec, name):
    if name == "full":
        return np.ones(len(d), bool)
    return d.event_id.map(dec[name].mainshock).astype("boolean").fillna(False).to_numpy(bool)


def one(a):
    name, nboot = a
    dd = declustered(D, keep(D, DEC, name))
    Fs = {sh: R.fits(dd, U, TE, TT, sh, nboot=nboot, tops=TOPS) for sh in F["shapes"]}
    rows = [dict(method=name, **R.row(dd, u, U[u], Fs[sh][0][u], Fs[sh][1][u], TE, TT)) for sh in F["shapes"] for u in U]
    return name, rows, {u: {k: v for k, v in Fs["taper"][0][u].items() if k not in ("w", "k", "cl")} for u in U}


def great(d, dec, U):
    """Events of Mw >= X['great'] in any unit, and for each algorithm whether it keeps them, else the mainshock of
    their cluster."""
    w = d[[f"W_{u}" for u in U]].max(1)
    e = d[(d.mw >= X["great"] - 1e-6) & (w > 0)]
    nm = pd.read_csv(ROOT / S["named"]).set_index("event_id").name
    g = e[["event_id", "time", "lat", "lon", "mw"]].assign(name=e.event_id.map(nm).fillna(""),
                                                           units=[" ".join(u for u in U if r[f"W_{u}"] > 0) for _, r in e.iterrows()])
    for k, o in dec.items():
        ms = g.event_id.map(o.mainshock).astype("boolean").fillna(False)
        par = g.event_id.map(o.cluster)
        g[k] = np.where(ms, "kept", par.map(lambda c: f"{d.set_index('event_id').time.get(c, '')[:10]} Mw {d.set_index('event_id').mw.get(c, np.nan):.1f}"))
    return g.reset_index(drop=True)


def compare(x, g, U):
    """Per unit and algorithm (tapered): b against the full catalogue and against its b-positive, rates as a ratio to
    the full catalogue, the large-event check, and the great events of the unit removed."""
    q = x[x["shape"] == "taper"]
    full = q[q.method == "full"].set_index("unit")
    rows = []
    for r in q.itertuples():
        f = full.loc[r.unit]
        bp = full.loc[U[r.unit].get("b_from", r.unit)]
        o = dict(method=r.method, unit=r.unit, name=r.name, events=r.events, b=r.b, b_sd=r.b_sd, b_full=f.b, b_positive_full=bp.b_positive,
                 b_positive_lo=bp.b_positive_lo, b_positive_hi=bp.b_positive_hi, n_pairs=bp.n_pairs, N5=r.N5, N7=r.N7, N8=r.N8)
        o["db_bpos"] = r.b - o["b_positive_full"]
        for k in ("N5", "N6", "N7", "N8"):
            o[f"r_{k}"] = getattr(r, k) / f[k] if f[k] > 0 else np.nan
        o.update(exp7=r.exp7, obs7=r.obs7, ok7=r.ok7, exp8=r.exp8, obs8=r.obs8, ok8=r.ok8)
        gu = g[g.units.str.split().map(lambda v: r.unit in v)]
        o["great"] = len(gu)
        o["great_removed"] = 0 if r.method == "full" else int((gu[r.method] != "kept").sum())
        rows.append(o)
    return pd.DataFrame(rows)


def psha8(c):
    """b and N(>= 7) against psha_chile8's declustered fits of 18 Nov (tapered, own b, full table), where a unit exists
    in both."""
    old = pd.read_csv(ROOT / X["compare"])
    old = old[(old["shape"] == "taper") & (old.b_option == "own") & (old.table == "full")]
    mp = dict(X["psha8_methods"], full="full")
    rows = []
    for r in c.itertuples():
        o = old[(old.method == mp[r.method]) & (old.unit == r.unit)]
        if len(o):
            o = o.iloc[0]
            rows.append(dict(method=r.method, unit=r.unit, b_old=o.b, b=r.b, b_sd=r.b_sd, N7_old=o.N7, N7=r.N7, r_N7=r.N7 / o.N7,
                             beyond=abs(r.b - o.b) > 1.645 * r.b_sd))
    return pd.DataFrame(rows)


def pads(d, U, te, T):
    """Maximum-likelihood fits with every pad of the config, the corner by the Kagan rule."""
    rows = []
    for p in X["pads"]:
        tops = {u: R.top(d, u, p) for u in U}
        for sh in F["shapes"]:
            A, _ = R.fits(d, U, te, T, sh, nboot=0, tops=tops)
            for u, f in A.items():
                o = dict(unit=u, name=U[u]["name"], shape=sh, pad=p, mmax=round(f["mmax"] - G.DM / 2, 1), corner=f["corner"], b=f["b"],
                         rate_mlo=f["rate"], **{f"N{M:g}": float(G.n_ge(f, M)) for M in F["ref"]})
                for M in F["check"]:
                    o[f"exp{M:g}"], o[f"obs{M:g}"], o[f"ok{M:g}"] = G.check(f, M)
                rows.append(o)
    x = pd.DataFrame(rows)
    pr = {u: F.get("pad_of", {}).get(U[u]["cls"], F["pad"]) for u in U}
    ref = x[np.isclose(x.pad, x.unit.map(pr))].set_index(["unit", "shape"])
    q = ref.loc[list(zip(x.unit, x["shape"]))]
    x["db"] = x.b - q.b.to_numpy()
    for M in (6, 7, 8):
        r = q[f"N{M}"].to_numpy()
        x[f"r_N{M}"] = np.where(q.mmax.to_numpy() >= M, x[f"N{M}"] / r, np.nan)
    return x


def fig_fmd(out, U, A, te):
    """Cumulative observed rates and tapered fits per unit, the full catalogue and the four algorithms."""
    us = [u for u in FG.SEGS] + [u for u in U if u not in FG.SEGS]
    nr = -(-(len(us) + 1) // 5)
    fig, ax = plt.subplots(nr, 5, figsize=(10, 2.1 * nr), sharex=True, sharey=True)
    for a, u in zip(ax.ravel(), us):
        bs = []
        for k, col in [*list(COL.items())[1:], ("full", COL["full"])]:
            f = A[k][u]
            use = f["T"] > 0
            cum = np.cumsum(np.where(use, f["cnt"] / np.where(use, f["T"], 1), 0.0)[::-1])[::-1]
            s = use & (f["cnt"] > 0)
            xx = np.arange(5.0, f["mmax"] + 0.05 + 1e-6, 0.01)
            z = 5 if k == "full" else 3
            a.plot(xx, G.n_ge(f, xx), color=col, lw=1.1 if k == "full" else 0.8, zorder=z)
            a.plot(G.centres()[s], cum[s], "o", ms=2.2, color=col, mec="white", mew=0.25, zorder=z + 1)
            bs.insert(0, f"{f['b']:.2f}") if k == "full" else bs.append(f"{f['b']:.2f}")
        a.set_yscale("log")
        nm = U[u]["name"]
        a.text(0.04, 0.04, f"{nm[0].upper() + nm[1:]}\n$b$: " + " / ".join(bs), transform=a.transAxes, fontsize=6, va="bottom")
    for a in ax.ravel()[len(us):]:
        a.axis("off")
    ax[0, 0].set(ylim=(1e-4, 100), xlim=(4.9, 9.85))
    for a in ax[:, 0]:
        a.set_ylabel("Annual rate at and above $M_\\mathrm{w}$")
    for a in ax[-1]:
        a.set_xlabel("$M_\\mathrm{w}$")
    h = [plt.Line2D([], [], color=c, marker="o", ms=3) for c in COL.values()]
    ax.ravel()[-1].legend(h, list(NAMES.values()), loc="center", frameon=False, title="Tapered fit, $b$ in this order")
    fig.tight_layout()
    FG.save(fig, out / "declustered_fmd.png")


def fig_n(out, U, c):
    """Rate ratios to the full catalogue at Mw 5 and 7, b against b-positive, per unit and algorithm."""
    us = [u for u in FG.SEGS] + [u for u in U if u not in FG.SEGS]
    fig, ax = plt.subplots(1, 3, figsize=(10, 0.27 * len(us) + 1.2), sharey=True)
    yy = np.arange(len(us))[::-1]
    for j, k in enumerate(COL):
        z = c[c.method == k].set_index("unit").loc[us]
        dy = (j - 2) * 0.13
        ax[0].plot(z.b, yy + dy, "o", color=COL[k], ms=3.5, label=NAMES[k])
        ax[0].errorbar(z.b, yy + dy, xerr=z.b_sd, fmt="none", ecolor=COL[k], lw=0.7)
        ax[1].plot(z.r_N5, yy + dy, "o", color=COL[k], ms=3.5)
        ax[2].plot(z.r_N7, yy + dy, "o", color=COL[k], ms=3.5, mec="k" if False else COL[k])
        bad = ~z.ok7.astype(bool)
        ax[2].plot(z.r_N7[bad], (yy + dy)[bad.to_numpy()], "o", mfc="none", mec="k", ms=5.5)
    z = c[c.method == "full"].set_index("unit").loc[us]
    ax[0].errorbar(z.b_positive_full, yy, xerr=[z.b_positive_full - z.b_positive_lo, z.b_positive_hi - z.b_positive_full], fmt="x", color="k", ms=5,
                   lw=0.6, capsize=1.5, label="b-positive, full catalogue, 5–95 %")
    for y, r in zip(yy, z.itertuples()):
        ax[0].text(1.0, y, f"{r.n_pairs:.0f}", transform=ax[0].get_yaxis_transform(), fontsize=5, color="0.35", va="center", ha="left")
    ax[0].text(1.0, 1.0, "pairs", transform=ax[0].transAxes, fontsize=5, color="0.35", va="bottom", ha="left")
    ax[0].set_xlabel("b")
    for a, t in zip(ax[1:], ("N(≥ 5)", "N(≥ 7)")):
        a.axvline(1, color="0.5", lw=0.6)
        a.set_xscale("log")
        a.set_xticks([0.2, 0.3, 0.5, 1, 2], ["0.2", "0.3", "0.5", "1", "2"])
        a.minorticks_off()
        a.set_xlabel(f"{t}, ratio to the full catalogue")
    ax[0].set_yticks(yy, [U[u]["name"][0].upper() + U[u]["name"][1:] for u in us])
    h, l = ax[0].get_legend_handles_labels()
    h.append(plt.Line2D([], [], ls="", marker="o", mfc="none", mec="k", ms=5.5))
    l.append("fails the Mw ≥ 7 check")
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False)
    FG.save(fig, out / "declustered_scores.png")


def fig_pad(out, U, p):
    """N(>= 6, 7, 8) at each pad as a ratio to the reference pad, tapered."""
    us = [u for u in FG.SEGS] + [u for u in U if u not in FG.SEGS]
    q = p[p["shape"] == "taper"]
    fig, ax = plt.subplots(1, 3, figsize=(9, 0.25 * len(us) + 1.2), sharey=True)
    yy = np.arange(len(us))[::-1]
    for a, k in zip(ax, ("N6", "N7", "N8")):
        for pd_, mk in zip(X["pads"], ("<", "|", ">")):
            z = q[q.pad == pd_].set_index("unit").loc[us]
            a.plot(z[f"r_{k}"], yy, mk, color="0.15" if pd_ == F["pad"] else "#4c72b0", ms=5, label=f"pad {pd_:.1f}")
        a.set_xscale("log")
        a.set_xticks([0.3, 0.5, 0.7, 1, 1.5, 2], ["0.3", "0.5", "0.7", "1", "1.5", "2"])
        a.set_xlim(0.3, 2.2)
        a.minorticks_off()
        a.axvline(1, color="0.5", lw=0.6)
        a.set_xlabel(f"N(≥ {k[1:]}), ratio to pad {F['pad']:.1f}")
    ax[0].set_yticks(yy, [U[u]["name"][0].upper() + U[u]["name"][1:] for u in us])
    ax[0].legend(frameon=False, loc="lower left")
    fig.tight_layout()
    FG.save(fig, out / "pad.png")


def main(quick=False):
    global D, DEC, U, TE, TT, TOPS
    base, out = (ROOT / "runs" / "stats" / X[k] for k in ("base", "run"))
    same = base == out
    if (out / ("fits_declustered.csv" if same else "run.yaml")).exists():
        raise SystemExit(f"{out} exists; a run is never edited")
    if not same:
        shutil.copytree(base, out, ignore=shutil.ignore_patterns("run.yaml"), dirs_exist_ok=True)
    info, cat, dat, U, D, TE, TT, DEC = setup(base)
    TOPS = {u: R.top(D, u) for u in U}
    nboot = 100 if quick else F["nboot"]
    with Pool(len(COL)) as p:
        res = p.map(one, [(k, nboot) for k in COL])
    x = pd.DataFrame([r for _, rows, _ in res for r in rows])
    x.round(5).to_csv(out / "fits_declustered.csv", index=False)
    A = {k: a for k, _, a in res}
    g = great(D, DEC, U)
    g.to_csv(out / "declustered_great.csv", index=False)
    c = compare(x, g, U)
    c.round(4).to_csv(out / "declustered_compare.csv", index=False)
    o8 = psha8(c)
    o8.round(4).to_csv(out / "declustered_compare_psha8.csv", index=False)
    p = pads(D, U, TE, TT)
    p.round(5).to_csv(out / "fits_pad.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 30)
    print(c[["method", "unit", "b", "b_sd", "b_positive_full", "r_N5", "r_N7", "ok7", "ok8", "great_removed"]].round(3).to_string(index=False))
    print(g.to_string(index=False))
    print(o8.round(3).to_string(index=False))
    print(p[p["shape"] == "taper"][["unit", "pad", "mmax", "b", "db", "r_N6", "r_N7", "r_N8", "ok7", "ok8"]].round(3).to_string(index=False))
    FG.rc()
    fig_fmd(out / "figs", U, A, TE)
    fig_n(out / "figs", U, c)
    fig_pad(out / "figs", U, p)
    full = pd.read_csv(base / "fits.csv")
    eq = np.allclose(full.b, x[x.method == "full"].b.to_numpy(), atol=1e-4)
    if same:
        info.setdefault("parts", {})["extend"] = {"date": datetime.date.today().isoformat(), "full_equals_base": bool(eq)}
        (out / "run.yaml").write_text(yaml.safe_dump(info, sort_keys=False, allow_unicode=True))
        return out
    meta = {"date": datetime.date.today().isoformat(), "base": str(base.relative_to(ROOT)),
            "reads": {"stats": str(base.relative_to(ROOT)), **info["reads"]}, "found": dict(info["found"], full_equals_base=bool(eq)),
            "settings": S}
    (out / "run.yaml").write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True))
    return out


if __name__ == "__main__":
    print(main("quick" in sys.argv))
