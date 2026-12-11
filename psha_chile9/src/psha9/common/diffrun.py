"""Compare two run folders file by file (QA): which outputs are identical, which differ, which are only in one.
Datastores (.hdf5) are compared by size, everything else byte for byte; run.yaml is diffed in full. Nothing is
written. Replaces the ad-hoc `for f in $(ls …); do cmp …; done` shell checks.

Usage: python -m psha9.common.diffrun <run A> <run B> [--full]
"""
import difflib
import filecmp
import sys
from pathlib import Path

SKIP = {"figs", "__pycache__"}
BIG = {".hdf5", ".h5"}


def files(root):
    return {p.relative_to(root) for p in root.rglob("*")
            if p.is_file() and not SKIP & set(p.relative_to(root).parts)}


def same(a, b):
    if a.stat().st_size != b.stat().st_size:
        return False
    return a.suffix in BIG or filecmp.cmp(a, b, shallow=False)


def diffrun(ra, rb, full=False):
    """Print how run folders ra and rb differ (identical/different/only-in-one counts, the differing and
    unmatched files, and the run.yaml diff) and return the number of differences."""
    a, b = Path(ra), Path(rb)
    fa, fb = files(a), files(b)
    both, onlya, onlyb = sorted(fa & fb), sorted(fa - fb), sorted(fb - fa)
    diff = [f for f in both if not same(a / f, b / f)]
    print(f"{a}  vs  {b}")
    print(f"  {len(both) - len(diff)} identical, {len(diff)} different, {len(onlya)} only in A, {len(onlyb)} only in B")
    for f in diff:
        print(f"  DIFF    {f}  ({(a / f).stat().st_size} vs {(b / f).stat().st_size} bytes)")
    for f in onlya:
        print(f"  A-only  {f}")
    for f in onlyb:
        print(f"  B-only  {f}")
    ry = Path("run.yaml")
    if ry in both:
        d = list(difflib.unified_diff((a / ry).read_text().splitlines(), (b / ry).read_text().splitlines(),
                                      "A/run.yaml", "B/run.yaml", lineterm=""))
        if d:
            print("  run.yaml diff:")
            for line in (d if full else d[:40]):
                print("    " + line)
    return len(diff) + len(onlya) + len(onlyb)


if __name__ == "__main__":
    pos = [x for x in sys.argv[1:] if x != "--full"]
    if len(pos) != 2:
        sys.exit("usage: python -m psha9.common.diffrun <run A> <run B> [--full]")
    diffrun(pos[0], pos[1], "--full" in sys.argv)
