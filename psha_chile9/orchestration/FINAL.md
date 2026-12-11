# FINAL: the final run of the model (orchestrator, 11 Dec)

Pablo, 11 Dec: the final run goes "with the final repository (… cleaning all code, make it reproducible, review all the code, fit the code to my coding style, and being sure that you didn't made up anything along the way …)". The review is done (`orchestration/REVIEW_*.md`); this brief rebuilds the whole model in one chain from `data/raw/`, from a tagged commit.

A **new** Claude Code session, on pansito; the hazard jobs go to the servers of `config/hosts.yaml`.

## Brief FINAL_01

**Read first:** `CLAUDE.md`; `orchestration/DECISIONS.md`: the block at the top, "After the code review" and "After phase 2 of the review" (11 Dec); in every `orchestration/REVIEW_*.md`, the lines under "Requests" addressed to the final run or the final-run brief (CAT, STATS, SRC, CR, HAZ, MODEL, AUDIT and their follow-ups). Where this brief and those lines disagree, ask.

**Rules for this session:**
- Nothing is written under `data/raw/`, by any tool or script (a Python write is not stopped by the settings; it is still forbidden). Outputs go to `runs/` and `logs/` only.
- No git command that changes the repository. Read-only git is fine (`git describe`, `git status`).
- On the servers: only your own home and results, never other users' data, no sudo, no remote deletes (Pablo's rule for the wrappers).
- A difference you cannot explain stops the chain at that stage: report it, do not adjust code or configs to make it match.
- Say beforehand which steps take long, with an estimate.

### Phase A: prepare (then stop)

1. **One entry point** for the chain: a script (`run_all.sh` or `python -m psha9.pipeline`, your choice, in Pablo's style: short, few helpers, no decorative comments). It runs the stages below in order, each with its own config, logs each stage to `logs/final/`, stops at the first error, and has a `--dry` mode that prints the chain, the run ids and every input path without running anything. It refuses to start for real if `git status` shows changes in tracked files or `HEAD` has no tag, and writes `git describe --tags` into every `run.yaml`.
2. **Run ids:** the next free id of every stage (ids written by the review, e.g. `stats-18`, `stats-19`, `if-10`, `is-08`, may be renumbered). Put the table (stage, config, new id, reads) at the top of your report before anything runs. Set every config to them: the `run:` lines, the upstream pointers (`stats.yaml` still names `stats-13`, `cat-27`, `data-09`; `interface.yaml`, `inslab.yaml`, `crustal.yaml` their `stats`, `catalog` and `catalogues`; `data.yaml` `figs.catalog` to the final classified catalogue; `hazard.yaml` `run`, `sources`, `jobs`, `reuse` empty, `compare` off; `gmm.yaml`).
3. **Checks before the tag:** `--dry` output; the whole test suite (`pytest`); `trials/review2/model/after_edit.py` (rows per family, no catalogue row missing in a stage config); every catalogue overlay in `config/` accounted for (say what `catalog_antarctic.yaml` and `stats_review.yaml` are, and that the chain does not use them unless a row reads them).
4. **Stop.** Write the report of Phase A and ask Pablo to commit and tag. Suggested tag: `final-2026-12` (his choice). Last chat line: "Ready: commit and tag, then tell me to start."

### Phase B: the chain (after Pablo says start)

| step | what | notes |
|---|---|---|
| 1 | DATA | geometry, Antarctic plane, grids, site files |
| 2 | CAT: build, classify | reference catalogue; prints "equal split: n" (expected 0) |
| 3 | CAT twins | NonLinLoc (`catalog_nll`), ± 20 km band, ± 12.5 km band (the configs the tornado rows read) |
| 4 | STATS reference | `run`, `extend`, `geodetic`, `uncertainty`, `planes` |
| 5 | STATS overlays | `stats_nll`, `stats_band20`, `stats_band125`, `stats_hg` (8.0 from 1570), each with `completeness_from` the reference |
| 6 | IF | tree and the 29 rows (`band125` in, `mags` out); expect the Antarctic coupling 0.066, N(≥ 6) 0.0751 |
| 7 | IS | tree and 23 rows (with `cat_band125`); the (a, b) pairs read from STATS |
| 8 | CR | tree (12 paths) and rows (`crustal.build --cat nll`, `band20`, `band125`; the three `u3_free`; no `db_Bmm`); SHERIFS and the 12 inversions (about 2 min each); the one-site OpenQuake read-back job |
| 9 | GMM | the rule's run; stop if its sets differ from `config/model.yaml` |
| 10 | HAZ, sites | 25 sites: the three trees, every row of `tornado.json` of the three families, the GMM rows `csn_nga` and `fit`; the tornado table (one base per level) |
| 11 | HAZ, disaggregation | the targets of `haz-11` |
| 12 | HAZ, grid | the 0.05° grid, sets `proposed`, `csn_exact`, `csn_nga`; and the no-faults grid (as `haz-10`). Long: hours |
| 13 | sensitivities without rows | the reverse type: `trials/review2/cat/measure.py` on the final catalogue (Frohlich against ours); the count of completeness windows on one estimate (in `run.yaml` of STATS) |

Not in this run: the CSN comparison (parked, Q-92); the convergence check against Angermann et al. (waits for the PDFs); figures beyond what the stages draw by default (a figure review comes later).

### Checks (in the report)

Compare every stage with the run of the model it replaces (`data-09`, `cat-26`/`cat-27`, `stats-13`, `if-08`, `is-06`, `cr-22`/`cr-23`, `gmm-05`, `haz-08` + `haz-12`, `haz-09`, `haz-11`). Every difference listed with its size and its cause. Expected, and nothing else:

- catalogue: 1936-07-13 at 60 km; class totals otherwise unchanged; database A with 137 faults;
- STATS: Antarctic rate 1.97 cm/yr; (a, b) pairs for every unit; no constructions A, B, C; no psha_chile8 tables;
- interface: Antarctic source −0.8 % (coupling 0.066); `hg` at 8.0 from 1570; `band125` new; `mags` gone; tree otherwise equal;
- in-slab: lists end at Mmax (moment −2 %, rates equal below Mmax); (a, b) within 0.13 % in bin rates;
- crustal: lists end at Mmax; inversion top 7.7 and the divisor 0.1; Magallanes–Fagnano without CL-056d (system N(≥ 6) −9 to −12 %); `u3_free` rows new, near zero; `db_Bmm` gone;
- ground motion: the same sets; no EDR columns;
- hazard: the "source bottom" level split by base; no GEM row; rows all from this run (none reused).

Hazard: the mean at the 25 sites, PGA, SA(0.2), SA(1.0), 475 and 2475 yr, against `haz-08` (with `haz-12`), per family and total; any change above 1 % at a site traced to the list above. More than ten sites in every comparison (OpenQuake 3.26.2 takes another path for ten sites or fewer). Grid: the difference map against `haz-09` and its largest values.

**Report:** `orchestration/FINAL.md`, under "Report FINAL_01", with the headings of `CLAUDE.md` (Phase A first, then Phase B added). Long runs in the background with a log (`CLAUDE.md`, "Running").
