"""Clusters of nodal planes in the manner of ACE (Specht et al. 2017) over the shallow slab: the families on the nodal
planes, their depth against Slab2, and the tight-thrust probability against the misfit m (topic 36 A: psha_chile8
explore/X5/x5_ace.py and x5_ace_fig.py, redrawn on the classified catalogue of config/fig.yaml; the misfit m is the
catalogue's mech_m). The EM is X5's, mechanism only: a mixture of components, each a normal distribution of strike
(against Slab2) and rake on the circle times a beta distribution of the dip, with one uniform noise component, the
number of components by BIC. X5 named the families by hand; here by one rule that reproduces X5's naming of its
clusters: a component of mean rake below 0 is normal; one of mean rake above 0 is tight thrust when most of the events
it holds lie inside the ellipse (m <= 1), else broad reverse. An event's family is the largest summed probability."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.special import betaln

from mech_common import events

from psha9.common import plots as P

KS, NINIT, NIT, SEED = range(2, 9), 12, 300, 1
FAM = {"tight thrust": P.CLASS_COLOR["interface"], "broad reverse": "#e6a100", "normal": P.CLASS_COLOR["intraslab_shallow"], "noise": "0.6"}
wrap = lambda a: (a + 180) % 360 - 180


def dens(X, th):
    mu, S, a, b = th
    r = np.c_[wrap(X[:, 0] - mu[0]), wrap(X[:, 1] - mu[1])]
    f = np.exp(-0.5 * np.einsum("ni,ij,nj->n", r, np.linalg.inv(S), r)) / (2 * np.pi * np.sqrt(np.linalg.det(S)))
    u = X[:, 2] / 90
    return f * np.exp((a - 1) * np.log(u) + (b - 1) * np.log1p(-u) - betaln(a, b)) / 90


def fit(X, K, rng):
    """EM for K components and noise: (log-likelihood, weights, components, responsibilities (n, K + 1))."""
    n, f0 = len(X), 1 / (360 * 360 * 90)
    th = [(X[i, :2].copy(), np.eye(2) * 25.0 ** 2, 2.0, 2.0) for i in rng.choice(n, K, replace=False)]
    w, ll = np.full(K + 1, 1 / (K + 1)), -np.inf
    for _ in range(NIT):
        F = np.c_[[dens(X, t) for t in th] + [np.full(n, f0)]].T * w
        new = np.log(F.sum(1)).sum()
        R = F / F.sum(1, keepdims=True)
        w = R.mean(0)
        for j in range(K):
            q = R[:, j] / max(R[:, j].sum(), 1e-9)
            mu = np.degrees(np.arctan2((q[:, None] * np.sin(np.radians(X[:, :2]))).sum(0), (q[:, None] * np.cos(np.radians(X[:, :2]))).sum(0)))
            r = np.c_[wrap(X[:, 0] - mu[0]), wrap(X[:, 1] - mu[1])]
            S = (q[:, None, None] * r[:, :, None] * r[:, None, :]).sum(0) + np.eye(2) * 4.0
            u = X[:, 2] / 90
            m, v = (q * u).sum(), max((q * u ** 2).sum() - (q * u).sum() ** 2, 1e-4)
            t = max(m * (1 - m) / v - 1, 0.5)
            th[j] = (mu, S, m * t, (1 - m) * t)
        if abs(new - ll) < 1e-5 * abs(new):
            break
        ll = new
    return new, w, th, R


x = events()
n = len(x)
X = np.concatenate([np.c_[wrap(x[f"strike{i}"] - x.sstr), wrap(x[f"rake{i}"]), x[f"dip{i}"].clip(0.5, 89.5)] for i in (1, 2)]).astype(float)
rng, keep = np.random.default_rng(SEED), None
for K in KS:
    r = max((fit(X, K, rng) for _ in range(NINIT)), key=lambda q: q[0])
    bic = -2 * r[0] + (K * 7 + K) * np.log(len(X))
    print("K", K, "BIC", round(bic))
    if keep is None or bic < keep[0]:
        keep = (bic, K) + r
bic, K, ll, w, th, R = keep
E = (R[:n] + R[n:]) / 2
lab = E.argmax(1)
ins = (x.mech_m <= 1).to_numpy()
name = []
for j in range(K):
    q = lab == j
    name.append("normal" if th[j][0][1] < 0 else "tight thrust" if q.any() and (q & ins).mean() / q.mean() > 0.5 else "broad reverse")
    print(j, f"w {w[j]:.2f} strike {th[j][0][0]:.0f} rake {th[j][0][1]:.0f} sd {np.sqrt(th[j][1][0, 0]):.0f}/{np.sqrt(th[j][1][1, 1]):.0f}",
          q.sum(), "inside", (q & ins).sum(), name[-1])
name.append("noise")
Fp = pd.DataFrame({k: E[:, [j for j, s in enumerate(name) if s == k]].sum(1) for k in FAM})
fam = Fp.idxmax(1).to_numpy()
print("K =", K, {k: int((fam == k).sum()) for k in FAM})
P.apply()
f, ax = plt.subplots(1, 3, figsize=(6.9, 2.5), gridspec_kw={"width_ratios": [1.3, 0.8, 0.9]}, layout="constrained")
for a in ax:
    P.darkgrid(a)
a = ax[0]
for k in ("noise", "normal", "broad reverse", "tight thrust"):
    q = np.r_[fam == k, fam == k]
    a.scatter(X[q, 0], X[q, 1], s=1.5, color=FAM[k], alpha=0.7, lw=0, label=k[0].upper() + k[1:], rasterized=True)
a.set(xlim=(-180, 180), ylim=(-180, 180), xticks=np.arange(-180, 181, 60), yticks=np.arange(-180, 181, 90),
      xlabel="Strike − Slab2 strike (°)", ylabel="Rake (°)")
a = ax[1]
b = np.arange(-45, 70.1, 5)
for k in ("tight thrust", "broad reverse", "normal"):
    a.hist(x.d[fam == k].clip(-45, 70), bins=b, histtype="step", lw=1.2, color=FAM[k], density=True, orientation="horizontal")
a.axhspan(-15, 15, color=P.CLASS_COLOR["interface"], alpha=0.12, lw=0)
a.axhline(0, color="k", lw=0.7)
a.set(ylim=(70, -45), xlabel="Density", ylabel="Depth − Slab2 top (km)")
a = ax[2]
a.scatter(x.mech_m.clip(upper=4.95), Fp["tight thrust"], s=1.5, color="0.3", alpha=0.5, lw=0, rasterized=True)
a.axvline(1, color="k", lw=0.8)
a.set(xlim=(0, 5), ylim=(-0.02, 1.02), xlabel="Misfit m to the interface mechanism", ylabel="Tight-thrust probability")
h = [plt.Line2D([], [], ls="", marker="o", ms=3.5, color=FAM[k], label=k[0].upper() + k[1:]) for k in ("tight thrust", "broad reverse", "normal", "noise")]
h += [plt.Rectangle((0, 0), 1, 1, color=P.CLASS_COLOR["interface"], alpha=0.25, label="Interface band, ± 15 km"),
      plt.Line2D([], [], color="k", lw=0.8, label="Ellipse edge, m = 1")]
f.legend(handles=h, loc="outside lower center", ncol=6, fontsize=6, frameon=False, handlelength=1.6, columnspacing=1.2)
P.save(f, "stats", "mech_ace")
