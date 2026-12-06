"""Trial: DATA build from the current data/raw/shapes and the CAT classification on it, into trials/data_classify/<tag>/
(data/, cat/). Trial, not used; nothing in runs/ or config changes.
Usage: python run_trial.py <tag>
"""
import sys
from pathlib import Path

from psha9.data_processing import build as B
from psha9.catalog import classify as C

tag = sys.argv[1]
d = Path(__file__).parent / tag
B.main(d / "data")
C.S["data"] = str((d / "data").relative_to(C.ROOT))
print(C.main(str((d / "cat").relative_to(C.ROOT))))
