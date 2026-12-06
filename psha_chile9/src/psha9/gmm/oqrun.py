"""OpenQuake jobs run with the local GSIMs registered (Contreras & Boroschek 2015, psha9.gmm.gsims), in place of
`oq engine --run job.ini`. The workers re-import the module through PYTHONPATH.

Usage: PYTHONPATH=<repo>/src python -m psha9.gmm.oqrun job.ini [job.ini ...]
"""
import sys
from pathlib import Path

from . import gsims  # noqa: F401

if __name__ == "__main__":
    from openquake.engine import engine
    for f in sys.argv[1:]:
        jobs = engine.create_jobs([str(Path(f).resolve())])
        engine.run_jobs(jobs)
        print(f, "calc", jobs[0].calc_id, flush=True)
