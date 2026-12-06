"""The Kaverina diagram of the approved 36 AK figure (ternary.py, copied here so that the per-class figures draw the
same octant without running that script): Lambert azimuthal equal-area projection of (P, T, B) plunges about the
octant centre, the octant's outline and the FMC class boundaries (Alvarez-Gomez 2019)."""
import numpy as np

C35 = np.radians(35.26)
NAME = {"normal": "Normal", "reverse": "Reverse", "strike-slip": "Strike-slip"}
PURE = 67.5


def project(pl):
    """Kaverina coordinates of (P, T, B) plunges in degrees."""
    p, t, b = np.radians(np.asarray(pl, float)).T
    z = np.arctan2(np.sin(t), np.sin(p)) - np.pi / 4
    k = np.sqrt(2 / (1 + np.sin(C35) * np.sin(b) + np.cos(C35) * np.cos(b) * np.cos(z)))
    return k * np.cos(b) * np.sin(z), k * (np.cos(C35) * np.sin(b) - np.sin(C35) * np.cos(b) * np.cos(z))


def bounds(n=60):
    out = []
    g = np.linspace(0, np.pi / 2, n)
    for i in range(3):
        pl = np.zeros((n, 3))
        pl[:, i] = PURE
        pl[:, [j for j in range(3) if j != i]] = np.degrees(np.arcsin(np.cos(np.radians(PURE)) * np.c_[np.cos(g), np.sin(g)]))
        out.append(np.c_[project(pl)])
    for i in range(3):
        a = np.linspace(0, 45, n)
        c = np.degrees(np.arcsin(np.sqrt(np.clip(1 - 2 * np.sin(np.radians(a)) ** 2, 0, 1))))
        pl = np.c_[a, a, a]
        pl[:, i] = c
        out.append(np.c_[project(pl)])
    return out


def edges(n=60):
    e = np.linspace(0, 90, n)
    pts = []
    for i, j in ((0, 1), (2, 0), (1, 2)):
        pl = np.zeros((n, 3))
        pl[:, i], pl[:, j] = e, 90 - e
        pts.append(np.c_[project(pl)])
    return np.vstack(pts)


CORNER = {k: tuple(float(v[0]) for v in project(np.array([[90.0 * (k == "normal"), 90.0 * (k == "reverse"), 90.0 * (k == "strike-slip")]])))
          for k in NAME}


def octant(ax, fs=5.5):
    """The grey octant with its outline, the white class boundaries and the corner names."""
    out = edges()
    ax.set_aspect("equal")
    ax.axis("off")
    ax.fill(out[:, 0], out[:, 1], color="0.9", zorder=0)
    ax.plot(np.r_[out[:, 0], out[0, 0]], np.r_[out[:, 1], out[0, 1]], color="0.4", lw=0.6, zorder=1)
    for line in bounds():
        ax.plot(line[:, 0], line[:, 1], color="white", lw=0.9, zorder=1)
    for k, (x, y) in CORNER.items():
        ax.text(x, y + (0.07 if k == "strike-slip" else -0.09), NAME[k], ha="center", va="bottom" if k == "strike-slip" else "top",
                fontsize=fs, color="0.35")
    return out
