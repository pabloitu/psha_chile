"""Trial, not used by the pipeline. Figures of the interface bridge (analysis.py tables), per GMM set:
- ladder_<set>.png: the steps from their interface to our tree, sites north to south, in two orders (% change of
  interface PGA 475 yr at each step; the last column ours / theirs);
- swaps_<set>.png: each ingredient swapped alone, from their end (their model with our ingredient) and from ours (our
  model with theirs);
- disagg_<set>.png: exceedance rate per magnitude slice at their 475 yr level, theirs, ours on their three faults,
  ours as built;
- gmms.png: ours / theirs per single model.

Usage: python trials/interface_bridge/figure.py
"""
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

from psha9.common.plots import INK, SERIES, apply, darkgrid

import bridge as B

TD = B.TD
SITES = [s for s, _, _ in B.SITES]
BASE = ["frame_t", "frame_o", "tree"]
# the ladder: (label, from, to) as (job, branch)
FWD = [("discretisation\n(0.1 bins on our Mw)", ("frame_t", "T"), ("frame_t", "Ti_L")),
       ("scaling\nLeonard → Strasser", ("frame_t", "Ti_L"), ("frame_t", "Ti_S")),
       ("MFD\ntheirs → ours", ("frame_t", "Ti_S"), ("frame_t", "OT_S")),
       ("extent\ntheir faults → our surface", ("frame_t", "OT_S"), ("frame_o", "Ocut_S")),
       ("zone edges\nremoved", ("frame_o", "Ocut_S"), ("frame_o", "O_S")),
       ("scaling\nStrasser → our three", ("frame_o", "O_S"), ("frame_o", "O_mix")),
       ("our tree\nfull margin → tree", ("frame_o", "O_mix"), ("tree", "tree"))]
REV = [("our tree → full margin", ("tree", "tree"), ("frame_o", "O_mix")),
       ("our three → Strasser", ("frame_o", "O_mix"), ("frame_o", "O_S")),
       ("Strasser → Leonard", ("frame_o", "O_S"), ("frame_o", "O_L")),
       ("zone edges added", ("frame_o", "O_L"), ("frame_o", "Ocut_L")),
       ("our surface → their faults", ("frame_o", "Ocut_L"), ("frame_t", "OT_L")),
       ("MFD ours → theirs", ("frame_t", "OT_L"), ("frame_t", "Ti_L")),
       ("0.1 bins → their GR", ("frame_t", "Ti_L"), ("frame_t", "T"))]


def table(s, imt="PGA", rp=475):
    d = pd.read_csv(TD / "values.csv")
    d = d[(d.gmm == s) & (d.imt == imt) & (d.rp == rp)]
    return {(j, b): q.set_index("site").value.reindex(SITES) for (j, b), q in d.groupby(["job", "branch"])}


def heat(ax, z, cols, title, lim=40):
    im = ax.imshow(z, cmap="RdBu_r", norm=TwoSlopeNorm(0, -lim, lim), aspect="auto")
    for (i, j), v in np.ndenumerate(z):
        if np.isfinite(v):
            ax.text(j, i, f"{v:+.0f}", ha="center", va="center", fontsize=6.5,
                    color="white" if abs(v) > 0.6 * lim else INK)
    ax.set_xticks(range(len(cols)), cols, rotation=0, fontsize=6.5)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(SITES)), SITES)
    ax.set_title(title, loc="left", pad=28)
    for x in np.arange(-0.5, len(cols), 1):
        ax.axvline(x, color="white", lw=0.6)
    return im


def ladder(s):
    t = table(s)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
    for ax, steps, name in zip(axs, (FWD, REV), ("theirs → ours", "ours → theirs")):
        z = np.array([100 * (t[b] / t[a] - 1) for _, a, b in steps]).T
        tot = 100 * (t[steps[-1][2]] / t[steps[0][1]] - 1)
        z = np.column_stack([z, tot])
        pd.DataFrame(z, index=SITES, columns=[x.replace("\n", " ") for x, _, _ in steps] + ["all"]).round(1).to_csv(
            TD / f"ladder_{s}_{'fwd' if steps is FWD else 'rev'}.csv")
        im = heat(ax, z, [x for x, _, _ in steps] + ["all"], f"{name}: change of interface PGA 475 yr at each "
                  f"step (%), GMMs {s}")
    fig.colorbar(im, ax=axs, shrink=0.6, label="%")
    fig.savefig(TD / f"ladder_{s}.png", dpi=200, facecolor="white")
    plt.close(fig)


SW = [("scaling\nStrasser", ("frame_t", "Ti_L"), ("frame_t", "Ti_S"), ("frame_t", "OT_S"), ("frame_t", "OT_L")),
      ("scaling\nThingbaijam", ("frame_t", "Ti_L"), ("frame_t", "Ti_Th"), None, None),
      ("scaling\nAllen–Hayes", ("frame_t", "Ti_L"), ("frame_t", "Ti_AH"), None, None),
      ("MFD\nall Mw", ("frame_t", "Ti_L"), ("frame_t", "OT_L"), ("frame_t", "OT_S"), ("frame_t", "Ti_S"))] + [
    (f"MFD\nMw {lo:g}–{hi:g}", ("frame_t", "Ti_L"), ("frame_t", f"Ti_L_s{i + 1}"), ("frame_t", "OT_S"),
     ("frame_t", f"OT_S_s{i + 1}")) for i, (lo, hi) in enumerate(B.SLICES)] + [
    ("extent", None, None, ("frame_o", "Ocut_S"), ("frame_t", "OT_S")),
    ("zone edges", None, None, ("frame_o", "O_S"), ("frame_o", "Ocut_S"))]


def swaps(s):
    """Their model with one of our ingredients (left), and our model with one of theirs, as the change from theirs to
    ours (right: ours over ours-with-their-ingredient), so both read as 'what this ingredient of ours adds'."""
    t = table(s)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), layout="constrained")
    cols = [x for x, *_ in SW]
    za = np.array([100 * (t[b] / t[a] - 1) if a else np.full(len(SITES), np.nan) for _, a, b, _, _ in SW]).T
    zb = np.array([100 * (t[c] / t[d] - 1) if c else np.full(len(SITES), np.nan) for _, _, _, c, d in SW]).T
    heat(axs[0], za, cols, f"from their end: their interface with our ingredient (%), GMMs {s}")
    im = heat(axs[1], zb, cols, f"from our end: ours over ours with their ingredient (%), GMMs {s}")
    fig.colorbar(im, ax=axs, shrink=0.6, label="%")
    fig.savefig(TD / f"swaps_{s}.png", dpi=200, facecolor="white")
    plt.close(fig)


def disagg(s, imt="PGA"):
    d = pd.read_csv(TD / "disagg.csv")
    d = d[(d.gmm == s) & (d.imt == imt) & (d.level == "theirs 475") & (d.slice != "all (branch)")]
    sl = list(dict.fromkeys(d.slice))
    fig, axs = plt.subplots(3, 5, figsize=(11, 6.2), sharex=True, layout="constrained")
    lab = {"Ti_L": "theirs", "Ti_S": "theirs, Strasser", "OT_S": "our MFD on their faults, Strasser",
           "O_S": "ours (full margin, Strasser)"}
    for ax, site in zip(axs.ravel(), SITES):
        q = d[d.site == site]
        x = np.arange(len(sl))
        for i, (m, c) in enumerate(zip(lab, (SERIES[3], SERIES[8], SERIES[1], SERIES[0]))):
            v = q[q.model == m].set_index("slice").rate.reindex(sl)
            ax.bar(x + (i - 1.5) * 0.2, v * 1e4, 0.2, color=c, label=lab[m])
        g = q.level_g.iloc[0]
        ax.set_title(f"{site}, {g:.2f} g", fontsize=7, loc="left")
        ax.set_xticks(x, [z.replace("-", "–") for z in sl], rotation=60, fontsize=6)
        darkgrid(ax)
    for ax in axs[:, 0]:
        ax.set_ylabel("rate (10⁻⁴ / yr)")
    axs[0, 0].legend(fontsize=6, frameon=False, loc="upper left")
    fig.suptitle(f"Exceedance rate of their interface PGA 475 yr level, by Mw slice (GMMs {s}); their total "
                 "is 21 × 10⁻⁴", fontsize=8, x=0.01, ha="left")
    fig.savefig(TD / f"disagg_{s}.png", dpi=200, facecolor="white")
    plt.close(fig)


def gmms():
    d = pd.read_csv(TD / "values.csv")
    d = d[(d.imt == "PGA") & (d.rp == 475) & d.job.isin(BASE)]
    ms = [g for g in dict.fromkeys(d.gmm) if g not in B.GMMS]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True, layout="constrained")
    for ax, (j, b), tag in zip(axs, (("frame_o", "O_mix"), ("tree", "tree")), ("our full margin", "our tree")):
        for k, g in enumerate(ms + B.GMMS):
            q = d[d.gmm == g]
            o = q[(q.job == j) & (q.branch == b)].set_index("site").value.reindex(SITES)
            t = q[(q.job == "frame_t") & (q.branch == "T")].set_index("site").value.reindex(SITES)
            ax.plot(range(len(SITES)), o / t, "-o" if g in B.GMMS else "-", ms=3,
                    color=INK if g == "fit" else "0.5" if g == "csn" else SERIES[k], lw=2 if g in B.GMMS else 1,
                    label=g if g not in B.GMMS else f"set {g}")
        ax.axhline(1, color=INK, lw=0.8)
        ax.set_xticks(range(len(SITES)), SITES, rotation=60, ha="right")
        ax.set_title(f"{tag} / theirs, interface PGA 475 yr, per GMM", loc="left")
        darkgrid(ax)
    axs[0].legend(fontsize=6, frameon=False, ncol=2)
    fig.savefig(TD / "gmms.png", dpi=200, facecolor="white")
    plt.close(fig)


ALTS = {"hg2012": "Hakimhashemi–Grünthal", "albarello2001": "Albarello", "automatic": "automatic rule",
        "instrumental": "instrumental only (no history)", "csn": "the CSN's Stepp tables"}


DEC = {"nn": "nearest neighbour", "gk": "Gardner–Knopoff", "gk_gruenthal": "Grünthal windows",
       "gk_uhrhammer": "Uhrhammer windows", "csn": "the CSN's windows", "csn_complete": "the CSN's windows and completeness"}
NICE = {"margin": "full margin", "seg": "segments", "seis": "seismic rates", "geo08": "moment-constrained rates",
        "p05": "(a, b) 5th percentile", "p95": "(a, b) 95th percentile", "shared": "shared b on the segments",
        "strasser": "Strasser", "thingbaijam": "Thingbaijam", "allenhayes": "Allen–Hayes"}


def rows():
    """Every row of the tornado: (group, label, numerator, denominator, kind). kind 'swap': ours with theirs' ingredient
    over ours; 'tree': a level of our tree over our tree; 'ratio': the change of ours / theirs under a shared
    setting; 'gap': theirs over ours."""
    R = [("their interface", "their interface, as distributed", ("frame_t", "T"), ("tree", "tree"), "gap")]
    R += [("our tree", "full margin, seismic, ML instead of our tree", ("frame_o", "O_mix"), ("tree", "tree"), "tree")]
    for lv, ops in (("geometry", ("margin", "seg")), ("rate model", ("seis", "geo08")), ("(a, b)", ("p05", "p95")),
                    ("b per segment", ("shared",)), ("rupture scaling", ("strasser", "thingbaijam", "allenhayes"))):
        for o in ops:
            R.append(("our tree", f"our tree, {NICE[o]} only", ("tree", f"tree | {lv}: {o}"), ("tree", "tree"), "tree"))
    S = ("their ingredient in our full margin (Strasser)",)
    R += [(S[0], "scaling: Leonard 2014", ("frame_o", "O_L"), ("frame_o", "O_S"), "swap"),
          (S[0], "zone edges at 25 and 36° S", ("frame_o", "Ocut_S"), ("frame_o", "O_S"), "swap"),
          (S[0], "extent: their three faults", ("frame_t", "OT_S"), ("frame_o", "Ocut_S"), "swap"),
          (S[0], "MFD, all Mw (on their faults)", ("frame_t", "Ti_S"), ("frame_t", "OT_S"), "swap")]
    R += [(S[0], f"MFD, Mw {lo:g}–{hi:g} only", ("frame_t", f"OT_S_s{i + 1}"), ("frame_t", "OT_S"), "swap")
          for i, (lo, hi) in enumerate(B.SLICES)]
    R += [(S[0], "their GR as written (not on our bins)", ("frame_t", "T"), ("frame_t", "Ti_L"), "swap")]
    for a, lab in ALTS.items():
        R.append(("completeness, our full margin", lab, ("complete", f"Oc_{a}"), ("complete", "Oc_ref"), "swap"))
        R.append(("completeness, our segments (seismic, own b)", lab, ("complete", f"Sc_{a}"), ("complete", "Sc_ref"),
                  "swap"))
    for m, lab in DEC.items():
        R.append(("declustering, our full margin", lab, ("decluster", f"Od_{m}"), ("complete", "Oc_ref"), "swap"))
        R.append(("declustering, our segments (seismic, own b)", lab, ("decluster", f"Sd_{m}"), ("complete", "Sc_ref"),
                  "swap"))
    C = ("catalogue, our fit", "catalogue, their fit re-done (their three faults, Leonard)")
    R += [(C[0], "their catalogue (our classes), full margin, our completeness held", ("catalog2", "Oa_theirs_ours_T11"),
           ("complete", "Oc_ref"), "swap"),
          (C[0], "their catalogue (our classes), segments, our completeness held", ("catalog2", "Sa_theirs_ours_T11"),
           ("complete", "Sc_ref"), "swap"),
          (C[0], "their magnitudes on our events, full margin, our completeness held",
           ("catalog2", "Oa_ours_theirmags_ours_T11"), ("complete", "Oc_ref"), "swap"),
          (C[0], "their magnitudes on our events, segments, our completeness held",
           ("catalog2", "Sa_ours_theirmags_ours_T11"), ("complete", "Sc_ref"), "swap"),
          (C[0], "their catalogue (our classes), full margin", ("catalog", "Oa_theirs_ours"), ("complete", "Oc_ref"), "swap"),
          (C[0], "their catalogue (our classes), segments", ("catalog", "Sa_theirs_ours"), ("complete", "Sc_ref"), "swap"),
          (C[0], "their magnitudes on our events, full margin", ("catalog", "Oa_ours_theirmags_ours"), ("complete", "Oc_ref"),
           "swap"),
          (C[0], "their magnitudes on our events, segments", ("catalog", "Sa_ours_theirmags_ours"), ("complete", "Sc_ref"),
           "swap"),
          (C[1], "their catalogue instead of ours (our classes)", ("catalog", "Tm_theirs_ours"), ("catalog", "Tm_ours_ours"),
           "swap"),
          (C[1], "their magnitudes on our events", ("catalog", "Tm_ours_theirmags_ours"), ("catalog", "Tm_ours_ours"),
           "swap"),
          (C[1], "their classes (Slab2 buffer) on their catalogue", ("catalog", "Tm_theirs_theirs"),
           ("catalog", "Tm_theirs_ours"), "swap"),
          (C[1], "check: re-done fit on their catalogue against their Table 16", ("catalog", "Tm_theirs_theirs"),
           ("frame_t", "Ti_L"), "swap"),
          ("our Mmax pad (full margin)", "+0 instead of +0.2", ("catalog", "Opad00"), ("frame_o", "O_S"), "swap"),
          ("our Mmax pad (full margin)", "+0.4 instead of +0.2", ("catalog", "Opad04"), ("frame_o", "O_S"), "swap")]
    for j, lab in (("vs900", "Vs30 900 m/s (both)"), ("trunc25", "truncation 2.5 σ (both)"),
                   ("trunc40", "truncation 4 σ (both)")):
        R.append(("shared settings: change of ours / theirs", lab, (j, "O_mix"), (j, "T"), "ratio"))
    return R


def effects(s, imt="PGA", rp=475):
    """Per row and site, the change in %; for 'ratio' rows the change of ours (full margin) / theirs against the
    reference settings, and per single GMM the change of ours / theirs against the set."""
    d = pd.read_csv(TD / "values.csv")
    d = d[(d.imt == imt) & (d.rp == rp)]
    v = lambda g, j, b: d[(d.gmm == g) & (d.job == j) & (d.branch == b)].set_index("site").value.reindex(SITES)
    out = []
    ref = v(s, "frame_o", "O_mix") / v(s, "frame_t", "T")
    for grp, lab, a, b, k in rows():
        x = v(s, *a) / v(s, *b) if k != "ratio" else (v(s, *a) / v(s, *b)) / ref
        out.append(dict(group=grp, row=lab, kind=k, **(100 * (x - 1)).to_dict()))
    for g in [g for g in dict.fromkeys(d.gmm) if g not in B.GMMS]:
        if g not in set(d[d.job == "frame_t"].gmm):
            continue
        x = (v(g, "frame_o", "O_mix") / v(g, "frame_t", "T")) / ref
        if x.notna().any():
            out.append(dict(group="GMM: change of ours / theirs against the set", row=f"{g} alone", kind="ratio",
                            **(100 * (x - 1)).to_dict()))
    e = pd.DataFrame(out)
    e.to_csv(TD / f"tornado_{s}.csv", index=False, float_format="%.2f")
    e.attrs["title"] = {x: f"our interface {o:.2f} g, theirs {th:.2f} g (PGA 475 yr)" for x, o, th in
                        zip(SITES, v(s, "tree", "tree"), v(s, "frame_t", "T"))}
    return e


def tornado(e, s):
    """One horizontal tornado per site: rows grouped, ordered inside each group by the change at the site."""
    gs = list(dict.fromkeys(e.group))
    for site in SITES:
        q = e[["group", "row", site]].dropna()
        lines, y = [], 0
        fig, ax = plt.subplots(figsize=(8.2, 0.19 * (len(q) + 2 * len(gs)) + 0.8), layout="constrained")
        for gi, g in enumerate(gs):
            r = q[q.group == g].sort_values(site, key=np.abs, ascending=False)
            ax.text(-0.01, y, g, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7,
                    weight="bold", color=INK)
            y += 1
            for _, x in r.iterrows():
                c = SERIES[gi % len(SERIES)]
                ax.barh(y, x[site], color=c, height=0.7)
                ax.text(x[site] + (0.6 if x[site] >= 0 else -0.6), y, f"{x[site]:+.0f}", va="center",
                        ha="left" if x[site] >= 0 else "right", fontsize=6)
                lines.append((y, x.row))
                y += 1
            y += 0.6
        ax.set_yticks([a for a, _ in lines], [b for _, b in lines], fontsize=6.5)
        ax.set_ylim(y, -1)
        ax.axvline(0, color=INK, lw=0.8)
        ax.axvspan(-5, 5, color="0.5", alpha=0.15, lw=0)
        ax.set_xlabel(f"change of our interface PGA 475 yr (%), GMMs {s}")
        ax.set_title(f"{site}: {e.attrs['title'][site]}", loc="left")
        darkgrid(ax)
        fig.savefig(TD / "tornado" / f"{s}_{site.replace(' ', '_')}.png", dpi=200, facecolor="white")
        plt.close(fig)


def matrix(e, s):
    """Rows by sites, the rows grouped and ordered inside each group by their mean absolute change over the sites."""
    q = e.dropna(subset=SITES, how="all").copy()
    q["m"] = q[SITES].abs().mean(axis=1)
    q = pd.concat([g.sort_values("m", ascending=False) for _, g in q.groupby("group", sort=False)])
    z = q[SITES].to_numpy()
    fig, ax = plt.subplots(figsize=(8.6, 0.17 * len(q) + 1.6), layout="constrained")
    im = ax.imshow(z, cmap="RdBu_r", norm=TwoSlopeNorm(0, -40, 40), aspect="auto")
    for (i, j), v in np.ndenumerate(z):
        if np.isfinite(v):
            ax.text(j, i, f"{v:+.0f}", ha="center", va="center", fontsize=5, color="white" if abs(v) > 25 else INK)
    ax.set_yticks(range(len(q)), q.row, fontsize=5.5)
    ax.set_xticks(range(len(SITES)), SITES, rotation=60, ha="left", fontsize=6)
    ax.xaxis.tick_top()
    b0 = 0
    for g, x in q.groupby("group", sort=False):
        ax.axhline(b0 - 0.5, color=INK, lw=0.8)
        ax.text(len(SITES) - 0.4, b0 - 0.1, g, ha="left", va="top", fontsize=5.5, weight="bold", color=INK)
        b0 += len(x)
    ax.set_xlim(-0.5, len(SITES) - 0.5)
    ax.set_title(f"Change of our interface PGA 475 yr (%), each factor alone, GMMs {s}", loc="left", fontsize=7)
    fig.colorbar(im, ax=ax, shrink=0.3, label="%", location="bottom")
    fig.savefig(TD / f"matrix_{s}.png", dpi=200, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def shapley(s, imt="PGA", rp=475):
    """Shapley decomposition of ln(PGA) from their model on our bins (P_00000) to our MFD and Strasser on their
    faults (P_11111): each factor's average change over all orders of the five swaps; also each factor alone from
    their end and from ours. Written as % (exp of the log contribution)."""
    import itertools
    from math import factorial
    import params as PR
    d = pd.read_csv(TD / "values.csv")
    d = d[(d.gmm == s) & (d.imt == imt) & (d.rp == rp) & (d.job == "params")]
    if d.empty:
        return None
    v = {b: q.set_index("site").value.reindex(SITES) for b, q in d.groupby("branch")}
    n = len(PR.FACTORS)
    L = lambda bits: np.log(v["P_" + "".join(map(str, bits))])
    rows = []
    for i, fa in enumerate(PR.FACTORS):
        phi = 0
        for bits in itertools.product((0, 1), repeat=n):
            if bits[i]:
                continue
            k = sum(bits)
            w = factorial(k) * factorial(n - k - 1) / factorial(n)
            on = list(bits)
            on[i] = 1
            phi = phi + w * (L(on) - L(bits))
        alone_t = L([int(j == i) for j in range(n)]) - L([0] * n)
        alone_o = L([1] * n) - L([int(j != i) for j in range(n)])
        rows.append(dict(factor=fa, kind="Shapley", **(100 * (np.exp(phi) - 1)).to_dict()))
        rows.append(dict(factor=fa, kind="alone from theirs", **(100 * (np.exp(alone_t) - 1)).to_dict()))
        rows.append(dict(factor=fa, kind="alone from ours", **(100 * (np.exp(alone_o) - 1)).to_dict()))
    rows.append(dict(factor="all five", kind="total", **(100 * (np.exp(L([1] * n) - L([0] * n)) - 1)).to_dict()))
    x = pd.DataFrame(rows)
    x.to_csv(TD / f"shapley_{s}.csv", index=False, float_format="%.2f")
    sh = x[x.kind == "Shapley"].set_index("factor")[SITES]
    fig, ax = plt.subplots(figsize=(9, 3.6), layout="constrained")
    lg = np.log1p(sh / 100)
    pos, neg = np.zeros(len(SITES)), np.zeros(len(SITES))
    for k, (fa, r) in enumerate(lg.iterrows()):
        h = r.to_numpy()
        base = np.where(h >= 0, pos, neg)
        ax.bar(range(len(SITES)), h, bottom=base, color=SERIES[k], label=fa)
        pos, neg = pos + np.clip(h, 0, None), neg + np.clip(h, None, 0)
    tot = np.log1p(x[x.kind == "total"][SITES].to_numpy()[0] / 100)
    ax.plot(range(len(SITES)), tot, "kD", ms=4, label="all five")
    ax.axhline(0, color=INK, lw=0.8)
    yt = np.log([0.8, 0.9, 1.0, 1.1, 1.2, 1.3])
    ax.set_yticks(yt, ["−20 %", "−10 %", "0", "+10 %", "+20 %", "+30 %"])
    ax.set_xticks(range(len(SITES)), SITES, rotation=55, ha="right")
    ax.set_title(f"Their three faults, from their MFD and Leonard to ours: Shapley share of each swap (GMMs {s})",
                 loc="left")
    ax.legend(ncol=6, fontsize=6.5, frameon=False, loc="upper right")
    darkgrid(ax)
    fig.savefig(TD / f"shapley_{s}.png", dpi=200, facecolor="white")
    plt.close(fig)
    return x


# the ranking: each factor in which our interface differs from theirs, as the change of our interface PGA 475 yr when
# that factor alone is taken from theirs; one row per independent factor, (group, row) of tornado_<set>.csv
RANK = [("structure", "segments: none (our full margin only)", ("our tree", "our tree, full margin only")),
        ("structure", "moment-constrained rates: none (seismic only)", ("our tree", "our tree, seismic rates only")),
        ("structure", "zone edges at 25 and 36° S", ("their ingredient in our full margin (Strasser)", "zone edges at 25 and 36° S")),
        ("structure", "extent of their three faults", ("their ingredient in our full margin (Strasser)", "extent: their three faults")),
        ("rupture", "scaling relation: Leonard 2014", ("their ingredient in our full margin (Strasser)", "scaling: Leonard 2014")),
        ("catalogue treatment", "declustering: the CSN's windows", ("declustering, our full margin", "the CSN's windows")),
        ("catalogue treatment", "completeness: the CSN's Stepp tables", ("completeness, our full margin", "the CSN's Stepp tables")),
        ("catalogue", "their catalogue (our fit, our classes, our completeness)", ("catalogue, our fit", "their catalogue (our classes), full margin, our completeness held")),
        ("catalogue", "their magnitudes on our events (our fit, our completeness)", ("catalogue, our fit", "their magnitudes on our events, full margin, our completeness held")),
        ("other", "their GR as written (bins)", ("their ingredient in our full margin (Strasser)", "their GR as written (not on our bins)"))]
REGION = {"north": SITES[:5], "central": SITES[5:14], "Concepción": SITES[14:]}


def ranking(s):
    e = pd.read_csv(TD / f"tornado_{s}.csv").set_index(["group", "row"])
    rows = []
    for g, lab, k in RANK:
        if k in e.index:
            rows.append(dict(kind=g, factor=lab, **e.loc[k, SITES].astype(float).to_dict()))
    sp = TD / f"shapley_{s}.csv"
    if sp.exists():
        q = pd.read_csv(sp)
        for fa, lab in (("rate", "MFD rate of Mw >= 7"), ("b", "MFD b-value"), ("Mmax", "MFD Mmax"),
                        ("shape", "MFD shape (truncated / tapered)")):
            x = q[(q.factor == fa) & (q.kind == "Shapley")][SITES].iloc[0]
            rows.append(dict(kind="MFD (Shapley, their faults)", factor=f"{lab}: theirs",
                             **(100 * (1 / (1 + x / 100) - 1)).to_dict()))
    r = pd.DataFrame(rows).dropna(subset=SITES, how="all")
    for k, v in REGION.items():
        r[k] = r[v].median(axis=1)
    r["mean_abs"] = r[SITES].abs().mean(axis=1)
    r = r.sort_values("mean_abs", ascending=False)
    r.round(1).to_csv(TD / f"ranking_{s}.csv", index=False)
    fig, ax = plt.subplots(figsize=(8.5, 0.34 * len(r) + 1.2), layout="constrained")
    y = np.arange(len(r))
    cols = {"north": SERIES[0], "central": SERIES[1], "Concepción": SERIES[3]}
    for k, v in REGION.items():
        for c in v:
            ax.plot(r[c], y + {"north": -0.15, "central": 0, "Concepción": 0.15}[k], "o", ms=3.5, color=cols[k],
                    alpha=0.8, label=k if c == v[0] else None)
    ax.set_yticks(y, [f"{a}  [{k}]" for a, k in zip(r.factor, r.kind)], fontsize=6.5)
    ax.set_ylim(len(r) - 0.5, -0.5)
    ax.axvline(0, color=INK, lw=0.8)
    ax.axvspan(-5, 5, color="0.5", alpha=0.12, lw=0)
    ax.set_xlabel(f"change of our interface PGA 475 yr when only this factor is taken from theirs (%), GMMs {s}")
    ax.set_title("North: Arica to Antofagasta; central: Taltal to Constitución; ordered by the mean absolute change",
                 loc="left", fontsize=7)
    ax.legend(frameon=False, fontsize=6.5, loc="lower left")
    darkgrid(ax)
    fig.savefig(TD / f"ranking_{s}.png", dpi=200, facecolor="white")
    plt.close(fig)
    return r


PROV = [("their declustering\nwindows", ("frame_t", "OT_L"), ("catalog", "OTd_csn")),
        ("their completeness\n(Stepp per zone)", ("catalog", "OTd_csn"), ("catalog", "OTd_csn_complete")),
        ("their zoning and\nWeichert fit", ("catalog", "OTd_csn_complete"), ("catalog", "Tm_ours_ours")),
        ("their catalogue\n(our classes)", ("catalog", "Tm_ours_ours"), ("catalog", "Tm_theirs_ours")),
        ("their Slab2\nclasses", ("catalog", "Tm_theirs_ours"), ("catalog", "Tm_theirs_theirs")),
        ("residual to their\nTable 16", ("catalog", "Tm_theirs_theirs"), ("frame_t", "Ti_L"))]


def provenance(s):
    """From our MFD to theirs on their three faults (Leonard), one step of their catalogue treatment at a time."""
    t = table(s)
    if ("catalog", "Tm_ours_ours") not in t:
        return None
    z = np.array([100 * (t[b] / t[a] - 1) for _, a, b in PROV]).T
    z = np.column_stack([z, 100 * (t[("frame_t", "Ti_L")] / t[("frame_t", "OT_L")] - 1)])
    cols = [x for x, _, _ in PROV] + ["theirs / ours\n(all)"]
    pd.DataFrame(z, index=SITES, columns=[c.replace("\n", " ") for c in cols]).round(1).to_csv(TD / f"provenance_{s}.csv")
    fig, ax = plt.subplots(figsize=(7.5, 4.6), layout="constrained")
    im = heat(ax, z, cols, f"Our MFD to theirs on their faults, step by step (%), GMMs {s}")
    fig.colorbar(im, ax=ax, shrink=0.6, label="%")
    fig.savefig(TD / f"provenance_{s}.png", dpi=200, facecolor="white")
    plt.close(fig)
    return z


if __name__ == "__main__":
    apply(size=7)
    (TD / "tornado").mkdir(exist_ok=True)
    for s in B.GMMS:
        ladder(s)
        swaps(s)
        disagg(s)
        e = effects(s)
        tornado(e, s)
        matrix(e, s)
        shapley(s)
        ranking(s)
        provenance(s)
    gmms()
