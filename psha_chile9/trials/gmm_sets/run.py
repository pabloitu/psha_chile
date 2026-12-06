"""Trial, not used: the hazard check of GMMs_02 Part D. One local OpenQuake job per family on the haz-07 reference source
path (if-06 margin, is-04 reference, cr-21 reference) at the 25 haz-07 sites, every candidate model once (equal
weights; the sets are read out afterwards). Run in-process so that OpenQuake sees Contreras & Boroschek (2015).

Usage: PYTHONPATH=src python trials/gmm_sets/run.py if is cr
"""
import os
import sys
from pathlib import Path

import psha9.gmm.gsims  # noqa: F401
from openquake.engine import engine

J = Path(__file__).resolve().parent / "jobs"
if __name__ == "__main__":
    for k in sys.argv[1:]:
        os.chdir(J / k)
        jobs = engine.create_jobs([str(J / k / "job.ini")], log_level=30)
        engine.run_jobs(jobs)
        (J / k / "calc_id.txt").write_text(str(jobs[0].calc_id))
        print(k, "calc", jobs[0].calc_id, flush=True)
