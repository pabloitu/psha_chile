"""Trial, not used: bootstrap depth error (picks resampled with replacement, relocated with NLLoc, sigma = standard
deviation of the relocated depths; Efron's bootstrap, used for location errors as noted in sippl_2018 p. 5).
Sample: events matched to GCCEL or Riedel-Hornig (compare_matched.csv), nb resamples each, settings of pass p2."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).parent
sys.path.insert(0, str(H))
from nlloc_in import control  # noqa: E402
from prep import NLL, windows  # noqa: E402

NB, NS, SEED = 30, 600, 1


def blocks(w):
    out = {}
    for b in (NLL / w / "picks.obs").read_text().split("\n\n"):
        if b.startswith("PUBLIC_ID"):
            l = b.strip().split("\n")
            out[int(l[0].split("_")[-1])] = l[1:]
    return out


def main():
    rng = np.random.default_rng(SEED)
    m = pd.read_csv(H / "compare_matched.csv")
    p = pd.read_csv(NLL / "potin_events.csv").set_index("i")
    ids = m.drop_duplicates("i").i.to_numpy()
    ids = rng.choice(ids, min(NS, len(ids)), replace=False)
    O = NLL / "boot"
    O.mkdir(exist_ok=True)
    jobs = []
    for w in p.window.reindex(ids).dropna().unique():
        B = blocks(w)
        sel = [i for i in ids if p.window.get(i) == w and i in B]
        for c in range(0, len(sel), 75):
            txt = []
            for i in sel[c:c + 75]:
                pk = B[i]
                for b in range(NB):
                    s = rng.choice(len(pk), len(pk), replace=True)
                    txt += [f"PUBLIC_ID potin_{i}_{b}"] + [pk[j] for j in s] + [""]
            f = O / f"{w}_{c:04d}"
            (f.with_suffix(".obs")).write_text("\n".join(txt) + "\n")
            ctl = control(w, windows()[w], f.with_suffix(".obs"), O / f"{w}_{c:04d}_loc", "default")
            ctl += (NLL / f"delays_{w}.txt").read_text()
            f.with_suffix(".in").write_text(ctl.replace("LOCMETH EDT_OT_WT 9999.0 4 -1 -1 -1.0 -1 -1.0 1", "LOCMETH EDT_OT_WT 9999.0 4 -1 -1 -1.0 -1 -1.0 0"))
            jobs.append(str(f.with_suffix(".in")))
    (O / "jobs.txt").write_text("\n".join(jobs) + "\n")
    b = H / "nll_src/src/bin/NLLoc"
    subprocess.run(f"cat {O}/jobs.txt | OMP_NUM_THREADS=1 xargs -P 8 -I{{}} sh -c '{b} {{}} > {{}}.log 2>&1'", shell=True, check=True)
    subprocess.run(f"find {O} -name '*.grid0.loc.hdr' ! -name '*.sum.*' -delete", shell=True)
    rows = []
    for f in O.glob("*_loc.sum.grid0.loc.hyp"):
        for blk in f.read_text().split("END_NLLOC"):
            if "PUBLIC_ID" not in blk or '"LOCATED"' not in blk:
                continue
            i = int(blk.split("PUBLIC_ID")[1].split()[0].split("_")[1])
            g = blk.split("GEOGRAPHIC")[1].split("\n")[0].split()
            rows.append((i, float(g[g.index("Depth") + 1])))
    d = pd.DataFrame(rows, columns=["i", "z"]).groupby("i").z.agg(["std", "count"])
    d = d[d["count"] >= NB // 2]
    d.rename(columns={"std": "sz_boot", "count": "nb"}).to_csv(NLL / "boot_errors.csv")
    print(len(d), "events; bootstrap sigma_z median %.1f km" % d["std"].median())


if __name__ == "__main__":
    main()
