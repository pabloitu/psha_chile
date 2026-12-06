"""Trial, not used (CAT_04, Pablo 21 Nov): one event against the interface test. Left: section along the slab dip
direction through the event (± 25 km) with the Slab2 top, the ± 15 km band, the catalogue events, the event and its nodal planes (apparent
dips). Right: lower-hemisphere focal mechanism with the local Slab2 plane, the plane fitted within 100 km and the
convergence direction.

Usage: python case_fig.py <event_id> [tag]
"""
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import common as K
from psha9.catalog import figs  # noqa: F401

C = K.C
IF, LOC, REG = "#4682b4", "#1f4e9c", "#2e8b57"


def ball(ax, s, d, k, planes):
    """Beachball by sampling the lower hemisphere (equal area); planes: (strike, dip, colour, style)."""
    n, u = C.nu(s, d, k)
    x, y = np.meshgrid(np.linspace(-1, 1, 401), np.linspace(-1, 1, 401))
    r = np.hypot(x, y)
    inc = 2 * np.arcsin(np.clip(r / np.sqrt(2), 0, 1))
    az = np.arctan2(x, y)
    v = np.stack([np.sin(inc) * np.cos(az), np.sin(inc) * np.sin(az), np.cos(inc)], -1)
    n, u = np.reshape(n, -1), np.reshape(u, -1)
    pol = (v @ n) * (v @ u)
    ax.imshow(np.where(r <= 1, pol > 0, np.nan), extent=(-1, 1, -1, 1), origin="lower", cmap="Greys", vmin=-0.3, vmax=1.6)
    t = np.linspace(0, 2 * np.pi, 361)
    ax.plot(np.cos(t), np.sin(t), "k", lw=1)
    for st, dp, col, ls in planes:
        a = np.radians(np.linspace(0, 180, 181))
        s0, d0 = np.radians(st), np.radians(dp)
        h = np.stack([np.cos(a) * np.cos(s0) - np.sin(a) * np.cos(d0) * np.sin(s0),
                      np.cos(a) * np.sin(s0) + np.sin(a) * np.cos(d0) * np.cos(s0), np.sin(a) * np.sin(d0)], -1)
        inc = np.arccos(np.clip(h[:, 2], -1, 1))
        rr = np.sqrt(2) * np.sin(inc / 2)
        azz = np.arctan2(h[:, 1], h[:, 0])
        ax.plot(rr * np.sin(azz), rr * np.cos(azz), color=col, ls=ls, lw=1.6)
    a = np.radians(C.SI["az"])
    ax.annotate("", xy=(1.18 * np.sin(a), 1.18 * np.cos(a)), xytext=(0.75 * np.sin(a), 0.75 * np.cos(a)),
                arrowprops=dict(arrowstyle="-|>", color="#c0141c", lw=1.5))
    ax.set(xlim=(-1.3, 1.3), ylim=(-1.3, 1.3), aspect="equal")
    ax.axis("off")


def apparent(strike, dip, sec_az=90.0):
    """Apparent dip (degrees, positive down to the east) of a plane in an E-W section."""
    ddir = np.radians(strike + 90)
    t = np.tan(np.radians(dip)) * np.cos(ddir - np.radians(sec_az))
    return np.degrees(np.arctan(t))


def main(eid, tag=None):
    E = pd.read_csv(K.OUT / "mech_events_regional.csv").set_index("event_id")
    e = E.loc[eid]
    c = pd.read_csv(K.ROOT / "runs/catalog/cat-07/catalog.csv", usecols=["lon", "lat", "depth", "mw", "depth_kind"], low_memory=False)
    az = np.radians(e.slab_strike + 90)
    kx = 111.195 * np.cos(np.radians(e.lat))
    c = c[(c.depth_kind == "measured") & (c.mw >= 4.0)]
    ex, ny = (c.lon - e.lon) * kx, (c.lat - e.lat) * 111.195
    along, across = ex * np.sin(az) + ny * np.cos(az), ex * np.cos(az) - ny * np.sin(az)
    c = c[(np.abs(across) <= 25) & (along > -200) & (along < 300)]
    ck = along[c.index]
    fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.3), gridspec_kw={"width_ratios": [2.4, 1]})
    a = ax[0]
    km = np.linspace(-170, 260, 300)
    top = C.slab_at(e.lon + km * np.sin(az) / kx, e.lat + km * np.cos(az) / 111.195)[0]
    a.fill_between(km, top - 15, top + 15, where=top <= C.SI["top"], color=IF, alpha=0.18, lw=0)
    a.plot(km, top, color="k", lw=0.8)
    a.scatter(ck, c.depth, s=2 + 3.5 ** (c.mw - 4), color="#999999", alpha=0.5, lw=0)
    L = 40
    for st, dp, col, ls in ((e.strike1, e.dip1, "k", "-"), (e.strike2, e.dip2, "k", "--"),
                            (e.slab_strike, e.slab_dip, LOC, ":"), (e.slab_strike_r100, e.slab_dip_r100, REG, ":")):
        ad = np.radians(apparent(st, dp, e.slab_strike + 90))
        a.plot([-L * np.cos(ad), L * np.cos(ad)], [e.depth - L * np.sin(ad), e.depth + L * np.sin(ad)], color=col, ls=ls, lw=1.4)
    a.scatter([0], [e.depth], marker="*", s=220, color="#c0141c", edgecolor="w", zorder=5)
    a.set(xlim=(km[0], km[-1]), ylim=(max(100, e.depth + 50), -5), xlabel="distance down the slab dip from the event (km)", ylabel="depth (km)",
          aspect="equal")
    ball(ax[1], e.strike1, e.dip1, e.rake1, [(e.slab_strike, e.slab_dip, LOC, "-"), (e.slab_strike_r100, e.slab_dip_r100, REG, "--")])
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color="k", label="nodal planes"), Line2D([], [], color=LOC, ls=":", label="Slab2 plane, local"),
         Line2D([], [], color=REG, ls=":", label="slab plane, 100 km fit"), Line2D([], [], color="#c0141c", label="convergence 257°")]
    fig.legend(handles=h, loc="lower center", ncol=4, frameon=False, fontsize=7, bbox_to_anchor=(0.5, -0.04))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    out = K.OUT / "cases" / f"{tag or eid}.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=170, bbox_inches="tight")
    return out


if __name__ == "__main__":
    print(main(*sys.argv[1:]))
