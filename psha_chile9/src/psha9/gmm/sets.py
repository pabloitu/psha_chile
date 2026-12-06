"""GMM sets of config/model.yaml as OpenQuake GMM logic trees: one branch set per tectonic region, equal weights
inside each set (D-GMM-01 to 05, D-LT-04) unless the set gives its own under weights
(csn_exact, bravo_2026 Table 27). Ported from psha_chile8 hazard/jobs.py (gmm_sets) and hazard/nrml.py (gmm_tree)."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
CFG = yaml.safe_load((ROOT / "config" / "model.yaml").read_text())["gmm"]
TRT = {"interface": "Subduction Interface", "inslab": "Subduction IntraSlab", "crustal": "Active Shallow Crust"}
TID = {"Subduction Interface": "sinter", "Subduction IntraSlab": "sslab", "Active Shallow Crust": "asc"}


def gsim(x):
    """OpenQuake text of one model: a name, or {name: {argument: value}}."""
    if isinstance(x, str):
        return f"[{x}]"
    (k, kw), = x.items()
    return f"[{k}]" + "".join(f'\n{a} = "{v}"' if isinstance(v, str) else f"\n{a} = {v}" for a, v in kw.items())


def name(x):
    return x if isinstance(x, str) else next(iter(x))


def members(s, f):
    """Models of set s for family f (a family the set does not name takes the model's); s a list of sets: their
    union, each model once, in the order of the sets."""
    if isinstance(s, (list, tuple)):
        out = {}
        for x in s:
            out |= {"".join(gsim(m).split()): m for m in members(x, f) if "".join(gsim(m).split()) not in out}
        return list(out.values())
    return CFG["sets"][s].get(f) or CFG["sets"][CFG["model"]][f]


def weights(s, f):
    """Weights of the models of set s for family f: the set's own (key weights, in the order of the models) or
    equal; a union of sets is equal."""
    ms = members(s, f)
    w = None if isinstance(s, (list, tuple)) or f not in CFG["sets"][s] else CFG["sets"][s].get("weights", {}).get(f)
    w = w or [1 / len(ms)] * len(ms)
    if len(w) != len(ms) or abs(sum(w) - 1) > 1e-9:
        raise ValueError(f"set {s}, {f}: {len(w)} weights summing to {sum(w)} for {len(ms)} models")
    return w


def gmms(s=None, fams=None):
    """{trt: [(gsim text, weight)]} of set s (default the model; a list: the union, equal weights) for the families
    fams (default all)."""
    out = {}
    for f in fams or TRT:
        s0 = s or CFG["model"]
        out[TRT[f]] = [(gsim(m), w) for m, w in zip(members(s0, f), weights(s0, f))]
    return out


def labels(s=None, fams=None):
    """{trt: [branch id]}, the ids gmm_tree writes."""
    return {TRT[f]: [f"{TID[TRT[f]]}_g{k}_{name(m)}" for k, m in enumerate(members(s or CFG["model"], f))]
            for f in fams or TRT}
