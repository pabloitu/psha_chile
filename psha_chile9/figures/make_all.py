"""Redraw every approved figure of the registry (docs/FIGURES.md: the rows with an ok date) and refresh its final copy (a
folder output is copied whole). Run from the repository root in conda psha9: python figures/make_all.py [topic number ...]."""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def approved():
    """(topic, letter, script, outputs, finals) of every registry row with an ok date."""
    rows = []
    for l in (ROOT / "docs" / "FIGURES.md").read_text().splitlines():
        if not l.startswith("| ") or l.startswith("| topic |"):
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) == 9 and c[8] and c[5]:
            out, fin = (tuple(x.strip().strip("`") for x in c[k].split(",")) for k in (6, 7))
            rows.append((c[0], c[1], c[5].strip("`"), out, fin))
    return rows


if __name__ == "__main__":
    want = set(sys.argv[1:])
    done = set()
    for t, letter, script, out, final in approved():
        if want and t.split()[0] not in want:
            continue
        if script not in done:
            print(f"{t} {letter}: {script}")
            subprocess.run([sys.executable, script], cwd=ROOT, check=True, env={"PYTHONPATH": "src", **__import__("os").environ})
            done.add(script)
        for o, f in zip(out, final):
            if (ROOT / o).is_dir():
                shutil.copytree(ROOT / o, ROOT / f, dirs_exist_ok=True)
                continue
            for ext in (".png", ".pdf"):
                src = (ROOT / o).with_suffix(ext)
                if src.exists():
                    shutil.copy(src, (ROOT / f).with_suffix(ext))
