"""Trial, not used: NLLoc control files. Settings are the NonLinLoc sample defaults (nll_src/nlloc_sample/run/nlloc_sample.in):
LOCSEARCH OCT 10 10 4 0.01 20000 5000 0 1, LOCMETH EDT_OT_WT, LOCGAU 0.2 0.0, LOCGAU2 0.02 0.05 2.0. Variant "pick" has no
model error (pick uncertainties only). The search grid is the model grid less two cells."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from prep import NLL, windows  # noqa: E402

VAR = {"default": ["LOCGAU 0.2 0.0", "LOCGAU2 0.02 0.05 2.0"], "pick": ["LOCGAU 0.0 0.0"], "ls2022": ["LOCGAU 0.05 0.0", "LOCGAU2 0.02 0.02 1.0"]}


def control(k, w, obs, out, var):
    m = 2
    g = [f"CONTROL 1 54321", f"TRANS SIMPLE {w['lat0']} {w['lon0']} 0.0",
         f"LOCFILES {obs} NLLOC_OBS {NLL / k}/time/t {out}",
         "LOCHYPOUT SAVE_NLLOC_SUM",
         "LOCSEARCH OCT 10 10 4 0.01 20000 5000 0 1",
         f"LOCGRID {w['nx'] - 2 * m} {w['ny'] - 2 * m} {w['nz'] - m - 1} {w['x0'] + m * w['d']} {w['y0'] + m * w['d']} {w['z0'] + w['d']} "
         f"{w['d']} {w['d']} {w['d']} PROB_DENSITY SAVE",
         "LOCMETH EDT_OT_WT 9999.0 4 -1 -1 -1.0 -1 -1.0 1",
         *VAR[var],
         "LOCPHASEID P P", "LOCPHASEID S S",
         "LOCQUAL2ERR 0.1 0.5 1.0 2.0 99999.9", "LOCANGLES ANGLES_NO 5",
         "LOCPHSTAT 9999.0 -1 9999.0 1.0 1.0 9999.9 -9999.9 9999.9"]
    return "\n".join(g) + "\n"


if __name__ == "__main__":
    k, obs, out, var, f = sys.argv[1:6]
    Path(f).write_text(control(k, windows()[k], obs, out, var))
