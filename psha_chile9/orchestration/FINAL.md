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

## Report FINAL_01

### Phase A: prepare (11 Dec; nothing of the model has run)

Done by the REV_HAZ session at Pablo's request (the brief asks for a new session). The chain is ready and stops at the git check until the commit is tagged.

**Run ids of the final run** (the next free id of every stage; all free on disk)

| step of the brief | what | config (overlay) | new id | reads |
|---|---|---|---|---|
| 1 | DATA | `data.yaml` | `data-11` | `data/raw/` (shapes, PB2002 trench, site grid, cities) |
| 2 | catalogue, built | `catalog.yaml` | `cat-34` | `data/raw/catalog/` |
| 2 | catalogue, classified | `catalog.yaml`, block `classify` | `cat-35` | `cat-34`, `data-11` |
| 3 | NonLinLoc twin, built | `catalog_nll.yaml` | `cat-36` | `data/raw/catalog/` (Potin events of 26 Nov) |
| 3 | NonLinLoc twin, classified | `catalog_nll.yaml` | `cat-37` | `cat-36`, `data-11` |
| 3 | band ± 20 km | `catalog_band20.yaml` | `cat-38` | `cat-34`, `data-11` |
| 3 | band ± 12.5 km | `catalog_band125.yaml` | `cat-39` | `cat-34`, `data-11` |
| 4 | STATS, reference | `stats.yaml` | `stats-18` | `cat-35`, `data-11` |
| 5 | STATS, NonLinLoc | `stats_nll.yaml` | `stats-19` | `cat-37`, `data-11`, completeness of `stats-18` |
| 5 | STATS, band ± 20 km | `stats_band20.yaml` | `stats-20` | `cat-38`, `data-11`, completeness of `stats-18` |
| 5 | STATS, band ± 12.5 km | `stats_band125.yaml` | `stats-21` | `cat-39`, `data-11`, completeness of `stats-18` |
| 5 | STATS, Hakimhashemi–Grünthal (8.0 from 1570) | `stats_hg.yaml` | `stats-22` | `cat-35`, `data-11`, instrumental completeness of `stats-18` |
| 6 | interface | `interface.yaml` | `if-10` | `data-11`, `stats-18`; rows `stats-19`, `-20`, `-21`, `-22` |
| 7 | in-slab | `inslab.yaml` | `is-08` | `stats-18`, `cat-35`, `data-11`; rows `stats-19` / `cat-37`, `stats-20` / `cat-38`, `stats-21` / `cat-39` |
| 8 | crustal | `crustal.yaml` | `cr-24` | the same runs as the in-slab; database A, database B (restricted), SHERIFS |
| 9 | ground motion | `gmm.yaml` | `gmm-06` | `cat-35`, the Bastías flatfiles |
| 10 | hazard, 25 sites | `hazard.yaml` | `haz-14` | `if-10`, `is-08`, `cr-24`, cities of `data-11` |
| 11 | hazard, disaggregation | `hazard_disagg.yaml` (new) | `haz-15` | targets of `haz-14`; `haz-16` where `haz-14` has no value |
| 12 | hazard, grid | `hazard_grid.yaml` (new) | `haz-16` | the three source runs; checked against `haz-14` |
| 12 | hazard, grid without faults | `hazard_nofaults.yaml` (new) | `haz-17` | `cr-24` |
| 13 | sensitivities without rows | none | none | `cat-34` / `cat-35`; `run.yaml` of `stats-18` |

Renumbered against the review files: their `stats-18` (Hakimhashemi–Grünthal) is `stats-22`, their `stats-19` (band ± 12.5 km) is `stats-21`; the reference takes `stats-18`. `if-10` and `is-08` keep their ids.

**Steps that take long** (from the logs of the runs they replace; estimates, not measured on the changed code)

| step | estimate | from |
|---|---|---|
| DATA, catalogue, twins, their figures | 20 min | `cat-26` to `cat-29`, `data-10` |
| STATS, five chains | 1.5 to 2 h (about 20 min each) | `stats-13` 23 min, `stats-17` 19 min |
| interface, in-slab | 15 min | `if-09`, `is-07` |
| crustal (three catalogue rows, SHERIFS, 12 inversions, read-back job, tests) | 1 to 2 h | `cr-23`; "about 2 min" per inversion (REV_CR) |
| ground motion | 5 min | `gmm-05` |
| hazard, 25 sites (about 95 jobs on rs1, rs28, rs80) | 1.5 to 2 h | 3.4 machine-hours in `haz-08` plus the crustal rows of `haz-02` |
| hazard, grid (48 jobs on rs28) and its tables | 9 to 10 h | `haz-09`: 8.4 h |
| hazard, grid without faults (1 job on rs80, beside the grid) | 1.3 h | `haz-10` |
| hazard, disaggregation (about 585 jobs on rs80, rs1, rs28) | 8 to 10 h | `haz-11`: 23 machine-hours |
| **whole chain** | **about one day** (4 h here, then 19 to 22 h on the servers) | |

The servers need the VPN up for that day; a machine that does not answer is asked again ten minutes later, and the queue on each server waits while other users load it. Disk: about 70 GB here (`haz-11` alone was 57 GB); 505 GB are free on `/data`.

#### Done
1. **One entry point: `python -m psha9.pipeline`** (`src/psha9/pipeline.py`, 167 lines).
   - It runs 20 steps in order, each with its config and overlay, and writes one log per step to `logs/final/<nn>_<step>.log`. It stops at the first command that fails.
   - `--dry` prints the chain and runs nothing: per step the commands, the run it writes, every run its config names (with the step that makes it) and every input path, marked `MISSING`, `EXISTS` (id not free) or `NOT MADE BY THE CHAIN`. Output: `logs/final/prep/dry.log`.
   - A real start is refused when tracked files have changes, when `src/` or `config/` hold a file git does not have, or when `HEAD` has no tag. Today it answers: "a real start is refused: tracked files changed, files in src/ or config/ that git does not hold, HEAD has no tag".
   - After each step it adds `tag: <git describe --tags>` to the `run.yaml` of every run the step wrote.
   - `--from <step>` and `--to <step>` run a part; `--from <step>:<n>` starts at the n-th command of a step, for after a stop inside it. A stage still refuses to write into a run that exists.
   - Every command runs with `OMP_NUM_THREADS=1`.
2. **The hazard runs of the chain.** One config could hold one hazard run; the chain needs four. The hazard stage now takes an overlay as the catalogue and STATS do (`PSHA9_HAZARD_ALT`, five lines in `hazard/jobs.py`): `hazard.yaml` is the 25 sites, `hazard_grid.yaml`, `hazard_nofaults.yaml` and `hazard_disagg.yaml` the other three.
   - `hazard/remote.py` has two new commands. `start` deals the jobs of a run out over the machines of config `hosts`, pushes and starts them; `wait` pulls the finished jobs every ten minutes until all are in, and stops if a queue stopped at a failed job.
   - Tested end to end on this machine with two jobs of `haz-13` (trial folder `logs/final/prep/queue_test/`, 7 min): both started, waited for and pulled; their mean curves equal `haz-13`'s to 3 × 10⁻⁸. Not tested on the servers: nothing was sent there in Phase A.
   - `hazard/disagg.py targets` writes the rows' own totals before the jobs are built (it was a hand step in `haz-11`).
   - Order: 25 sites, then the grid, then the disaggregation. The brief lists the disaggregation before the grid, but its targets fall back on the grid tables where the sites run has no value (four totals of `haz-08`), so the grid comes first. The no-faults job starts before the grid and is collected after it.
3. **Ground motion stops the chain if the rule's sets differ from `config/model.yaml`** (two lines at the end of `gmm/run.py`, after the run is written; `gmm-05` has the same sets in its three rows).
4. **Every config on the final ids** (table above): the `run:` lines, every upstream pointer and the row labels that name a catalogue (`logs/final/prep/set_ids.log` lists the 70 changed lines). `hazard.yaml`: sources `if-10`, `is-08`, `cr-24`; the three trees; every row of the three families with the GMM rows `csn_nga` and `fit`; `reuse` empty; `compare` off; `grid.cities` and the disaggregation targets on `haz-14`.
5. **Checks before the tag.**
   - Dry chain: no missing input, every id free, "runs named by a config that the chain does not make: none".
   - Tests, configs still on the model's runs: **144 passed** (2 min; `logs/final/prep/tests_old_ids.log`). Three are new: the dealing of jobs over machines, the run ids and commands of the chain, the tag written once.
   - Tests, configs on the final ids: 119 passed, 2 skipped, **23 fail, each on a file of a run the chain has not made yet** (`stats-18`, `data-11`, `if-10`, `is-08`, `cr-24`; `tests_new_ids.log`). So `pytest` on the tagged commit fails until the chain has run; the whole suite is run again at the end of Phase B.
   - `trials/review2/model/after_edit.py` (`logs/final/prep/after_edit.log`): interface tree 4 branches × 2 scaling relations and 29 rows (`band125` in, `mags` out); in-slab tree 3 paths and 23 rows; no catalogue row missing in a stage config; crustal `cat` rows `nll`, `band20`, `band125`, the three `u3_free`, `db` `B` alone; GMM rows `csn_nga` and `fit` for interface and in-slab.
   - The inputs carry the decided changes: 1936-07-13 at 60 km in the overrides, database A with 137 faults (no CL-056d), the Antarctic rate 0.0197 m/yr with the corrected poles, lists ending at Mmax in crustal and in-slab, the slip-row divisor 0.1.
6. **The overlays in `config/`.**
   - Used by the chain: `catalog_nll`, `catalog_band20`, `catalog_band125`; `stats_nll`, `stats_band20`, `stats_band125`, `stats_hg`; `hazard_grid`, `hazard_nofaults`, `hazard_disagg`.
   - `catalog_antarctic.yaml`: the record of CAT_08, the Antarctic plane rule that `catalog.yaml` holds since `cat-27`. Its first line says "do not run"; no step reads it.
   - `stats_review.yaml`: the rerun of `stats-13` with the reviewed code (`stats-17`, REVIEW_01). No step reads it.
   - Also outside the chain: `compare.yaml` (the CSN comparison, parked) and the block `runs` of `fig.yaml` (the FIG session's frozen runs of 1 Dec; the check figures read only its basemaps and outlines).

#### Outputs (run ids, paths)
- No run. Code: `src/psha9/pipeline.py` (new), `src/psha9/hazard/jobs.py`, `remote.py`, `disagg.py`, `figs.py` (one label), `src/psha9/gmm/run.py`; tests `tests/test_pipeline.py` (new), `tests/test_hazard.py`.
- Configs: the 14 stage configs and overlays on the new ids, `config/hazard.yaml`, and the new `config/hazard_grid.yaml`, `hazard_nofaults.yaml`, `hazard_disagg.yaml`. `README.md` (one line on the chain), `.gitignore` (`logs/`).
- `logs/final/prep/`: `dry.log`, `tests_old_ids.log`, `tests_new_ids.log`, `after_edit.log`, `set_ids.py` and `.log`, `set_hazard.log`, `hazard_overlays.log`, `queue_test.py`, `.log` and folder (trial, not used; calcs 787 and 788 in `~/oqdata`).
- `trials/review2/cat/measure.py` (REV_CAT's trial, three lines changed): it reads the runs of `config/catalog.yaml` instead of `cat-27` and takes a folder for its two tables.

#### Figures to look at
- None in Phase A.

#### Decisions with Pablo
- None new. The brief's rules are followed as written.

#### Defaults taken
- The chain is a Python module, not a shell script: it reads the run ids from the configs, so they are typed once.
- The reference takes the first free id of each stage and the twins follow in the order of the brief.
- The hazard steps reach rs1, rs28 and rs80 from the chain itself (`psha9.hazard.remote`, the calls `hz-submit` and `hz-fetch` make), not through the wrappers. Pablo's "start" is the approval for that; the alternative is `--to gmm` and the hazard steps by hand with the wrappers.
- Machines: 25 sites on rs1, rs28, rs80; grid on rs28 alone, as `haz-09` (Pablo, 6 Dec: "would prefer to use one machine"); no-faults job on rs80, as `haz-10`; disaggregation on the three, rs80 with a double share (it ran a job of `haz-11` in half the time).
- Step 13 is not a step of the chain: `measure.py` lives in `trials/review2/`, which git does not hold and the pipeline must not read. I run it by hand in Phase B, tables to `logs/final/sens/`. The count of completeness windows is already in `run.yaml` of STATS (`found.mc_windows`).
- The crustal step ends with the one-site OpenQuake job of the brief and with `tests/test_crustal.py` (two of its tests read the new run), which every crustal run since `cr-11` was followed by.
- Catalogue figures for the reference and the NonLinLoc twin; the two band twins are classified only, as `cat-30` and `cat-33` were.
- The "final run" replaces the review's wording in the `code:` lines of `crustal.yaml` and `gmm.yaml`; the commit is the `tag` line of `run.yaml`.
- The base of the new crustal tornado level (the inversion without the implied coupling) is labelled "tied to the catalogue" in the tornado figures.
- The local test of `start` and `wait` ran two OpenQuake jobs though the brief lists no such test: a day-long chain should not meet that code for the first time on the servers.
- `logs/` is ignored by git.

#### Questions for Pablo
- None on the science.

#### Requests for other sessions
- **Pablo, the commit:** it must add the five new files (`src/psha9/pipeline.py`, `tests/test_pipeline.py`, `config/hazard_grid.yaml`, `config/hazard_nofaults.yaml`, `config/hazard_disagg.yaml`) with the changed ones (23 files of code and config, and this report); the chain refuses to start while `src/` or `config/` hold a file outside git. Then the tag on that commit.
- **Orchestrator:** `trials/review2/` is not in git (`after_edit.py`, `measure.py` and the review's other scripts): add `!/trials/review2/` to `.gitignore`'s list if the tagged commit should hold them.
- **Orchestrator, known and left as they are** (none changes the model):
  - DATA still writes the old Antarctic plane (dip 30°, from 45.55° S; REV_CAT mismatch 3). No stage reads it, but two DATA figures draw it. The brief expects DATA unchanged, so I did not touch it.
  - `config/inslab.yaml` `figs.pituplots` and `config/crustal.yaml` `sherifs.repo` / `python` are paths outside the repository (`/data/PyCharmProjects/pituPLOTS/src`, `/data/PyCharmProjects/SHERIFS`, the environment `psha9_sherifs`). The chain runs on pansito only as long as they are.
- **METHODS_03:** `docs/methods/HAZARD.md`: the hazard overlays and the commands `start`, `wait`; the run ids of the notes after Phase B.

#### Learnings (proposed lines)
- A stage config that tests read makes the test suite depend on the runs it names: after a renumbering the suite fails until the runs exist. Tests that need a run should skip when it is missing, as the two crustal ones do.
- A check "no change in tracked files" lets a run start from a commit that lacks a new file; untracked files in the code and config folders have to count too.
- Two review sessions used the same next id for different runs (`stats-18`, `stats-19`): an id is taken when the run is written, not when a config names it.

#### Left to do
- **Pablo:** commit and tag (suggested `final-2026-12`), then say start.
- **Phase B, at the start:** `git describe`, the local job list (`oq engine --lhc`), `hz-status` on rs1, rs28, rs80 (stale jobs, disk), then `python -m psha9.pipeline` in the background, log `logs/final/chain.log`.
- **Likely stops.** Several mains have not run end to end on the code as changed by the review: the in-slab build on the new (a, b) columns, `stats.extend`, `stats.geodetic` and `stats.uncertainty` with the pairs of every unit, the interface and crustal builds, and in the hazard stage `grid.py`, `verdicts.py`, `curves.py`, `disagg.py`. A stop there is reported before anything is changed.
- Phase B then: step 13 by hand, the whole test suite, and the comparisons of the brief (every stage against the run it replaces; the 25 sites against `haz-08` with `haz-12`; the grid against `haz-09`).

### Phase B: the chain (11 Dec, 22:28 to 13 Dec, 07:52)

**In one line:** the chain ran from DATA to the grid without a stop; the model's hazard changes by less than 1 % everywhere except around the Magallanes–Fagnano fault, where it falls as expected; one side effect was not on the expected list (31 old magnitudes +0.02) and its cause is found.

| step | run | time | where |
|---|---|---|---|
| DATA, catalogue and twins | `data-11`, `cat-34` to `cat-39` | 4 min | pansito |
| STATS, five chains | `stats-18` to `stats-22` | 36 min | pansito |
| interface, in-slab | `if-10`, `is-08` | 11 min | pansito |
| crustal | `cr-24` | 34 min | pansito |
| ground motion | `gmm-06` | 2 min | pansito |
| hazard, 25 sites (92 jobs) | `haz-14` | 4.2 h | rs1, rs28, rs80 |
| hazard, grid (48 jobs) | `haz-16` | 13.7 h | rs28 |
| hazard, grid without faults | `haz-17` | 72 min | rs80 |
| hazard, disaggregation (585 jobs) | `haz-15` | 12 Dec 18:02 to 13 Dec 07:52 (13.9 h; the VPN was down 02:24 to 07:29, the jobs went on) | rs1, rs28, rs80 |

#### Done
1. **The local steps** (1 to 15 of the chain) ran in 1.5 h, 11 Dec 22:28 to 23:55, with `python -m psha9.pipeline --no-tag --to gmm`. No stop.
2. **The hazard steps** were sent by `logs/final/continue2.sh` (it replaced `continue.sh`: it sends the sites, the no-faults job and the grid together and waits for the VPN before each submission).
   - 25 sites in at 04:16 on 12 Dec, grid at 18:00, no-faults grid at 18:01, disaggregation sent at 18:02.
   - **One change by hand:** on rs28 the sites jobs waited one by one behind the grid jobs (one sites job per grid job of 50 min). At 02:50 I ended that waiting queue (no job was running in it) and sent its 25 jobs to rs1 (`logs/final/move_sites.py`, log beside it). Results do not depend on the machine.
   - The VPN was down from about 04:20 to 18:00 on 12 Dec. The jobs went on; the fetching waited.
3. **The code that ran is the tagged commit.** Pablo committed and tagged while the local steps ran (0999496, `final-2026-12`); the files on disk equal the copy taken at the start (`logs/final/code_at_start.tgz`, no difference). The runs of the local steps record `tag: base-final-8-ga46d2f6-dirty`, the four hazard runs `tag: final-2026-12`. Same code.
4. **Test suite on the final runs: 144 passed** (`logs/final/compare/tests.log`).
5. **Step 13:** `python trials/review2/cat/measure.py logs/final/sens` (exit 0, log `logs/final/sens.log`, tables in `logs/final/sens/`). Completeness windows: `found.mc_windows` in `runs/stats/stats-18/run.yaml` (margin: 1153 windows, 125 without a completeness magnitude).
6. **Every stage compared with the run it replaces** (`logs/final/compare/tables.py` reads every csv of both runs; one log per stage beside it).

| stage | difference | size | cause |
|---|---|---|---|
| DATA `data-11` / `data-09` | none | six tables equal | |
| catalogue `cat-34`, `cat-35` / `cat-26`, `cat-27` | 1936-07-13 depth | 80 → 60 km | expected |
| | class totals | equal; no event changes class | expected |
| | **31 events with Abe's body-wave magnitude** | Mw +0.02; 5 of them +0.1 after rounding | **not on the list**, see 7 |
| | `equal_split` column | new, 0 events | review |
| | 12 override texts (reason, page) | wording | review |
| STATS `stats-18` / `stats-13` | fits of the 48 units, full catalogue | b, a, N5, N7 equal | |
| | declustered fits | crustal backarc 75 → 76 events, b +0.26 %, rate +1.7 %; forearc 421 → 422, +0.06 % | follows the 5 magnitudes |
| | b and a standard deviations, covariance | up to 9 % in 16 rows | the (a, b) pairs of every unit, expected |
| | geodetic fits | 324 → 66 rows; psha_chile8 tables gone | expected |
| interface `if-10` / `if-08` | Antarctic source | −0.78 % in every row (coupling 0.072 → 0.066) | expected |
| | row `hg` | N7 −3.4 %, N8 −5.0 %, moment −5.9 % | expected |
| | `band125` in, `mags` out; weights equal | | expected |
| | rows p05, p95 | N5 ±0.4 %, moment ±0.9 % | the (a, b) pairs |
| | row `nn` | +0.1 % | follows the 5 magnitudes |
| in-slab `is-08` / `is-06` | rates above Mmax | gone (Jujuy nest N7.5 → 0) | expected |
| | (a, b) rows | within 0.12 % | expected |
| | `band125` row | new | expected |
| crustal `cr-24` / `cr-23` | Fagnano system | 7 → 6 sections, 490 → 446 km, Mmax 8.0 → 7.9, moment −8.9 %; linked rates −10 % in every bin from 6.0 to 8.0 | expected (−9 to −12 %) |
| | lists end at Mmax, inversion top and divisor, `u3_free` rows, `db_Bmm` gone, `cat_band125` in | many tables | expected |
| | declustered class fits | +1 event in backarc and forearc | follows the 5 magnitudes |
| ground motion `gmm-06` / `gmm-05` | EDR columns | gone | expected |
| | sets | the same (the run stops otherwise) | |

7. **The one difference outside the expected list, cause found.** Abe's body-wave magnitudes are converted with an offset measured on the events deeper than 60 km that also have a measured Mw. The 1936-07-13 event at 60 km is no longer "deeper than 60 km", so it leaves that set: 10 pairs → 9, offset −0.08 → −0.06 (`abe_offset` in `run.yaml` of `cat-26` and `cat-34`). All 31 events converted this way gain 0.02; five cross a rounding step (6.7 → 6.8, 6.9 → 7.0, 7.0 → 7.1, 7.1 → 7.2, 7.2 → 7.3). They are deep events of 1909 to 1971. Effect on the model: the full-catalogue fits are equal; the declustered rows move by one event; in the hazard it is inside the 0.8 % below.
8. **Hazard at the 25 sites, `haz-14` against `haz-08`** (mean; PGA, SA(0.2), SA(1.0); 475 and 2475 yr; 150 values per family).

| ground-motion set | interface | in-slab | crustal | total |
|---|---|---|---|---|
| the model's | −0.80 to +0.18 % | −0.79 to −0.03 % | above 1 % only at Puerto Williams (−1.4 to −3.1 %) and Punta Arenas (SA(1.0): −1.3, −2.5 %) | the same two sites |
| CSN subduction + NGA-West2 crustal | −0.79 to +0.17 % | −0.87 to +0.21 % | the same two sites, to −3.1 % | the same |
| CSN's own | −0.79 to +0.17 % | −0.87 to +0.21 % | Puerto Williams and Punta Arenas −13 to −15 % (475 yr), −7 % (2475 yr); Talca SA(1.0) −1.3 % | the same two sites |

   - The sets `fit` and `gem` are no longer in `hazard.csv` (decided before the run: `gmm_union` in `config/hazard.yaml`).
   - **Tornado rows against `haz-08` with `haz-12`:** 74 rows compared. New: `band125` (crustal), the three `u3_free` rows. Gone: `db_Bmm`, `mags`, `z60_geo08`. Interface rows: within 1.3 % in the row's hazard, except `hg` (to −3.4 %, the expected change). Crustal rows differ by up to 7 % in the row's hazard: the old rows were reused from `haz-02` and `haz-03` (older source runs), the new ones are all from this run, as the brief asks.
9. **Grid, `haz-16` against `haz-09`** (104 523 values, the same nodes; figure `logs/final/compare/grid_diff.png`).
   - Interface and in-slab: within 0.6 % at every node.
   - Total, the model's set: no node above 1 % north of 52.3° S. All 2629 nodes above 1 % (PGA, 475 yr) lie between 52.3 and 55.9° S; the largest is −42 % (PGA), −45 % (SA(1.0)) at 68.99° W, 54.38° S, the place of the section taken out (CL-056d, centre 68.93° W, 54.38° S).
   - Crustal alone, north of 51.9° S: −1.5 to +3.4 %, 268 nodes above 1 % (36 to 48° S); in the total they stay below 0.7 %.
   - The grid against the 25 sites of `haz-14`, mean of the model's set: −2.2 to +5.0 %, as in `haz-09` (−2.3 to +5.0 %; the largest at Pucón, the nearest node 2.1 km away; `tables/grid_check.csv`).
10. **The two open points at Puerto Williams and Punta Arenas.**
    - **Fault rate near Puerto Williams +16.6 % while the hazard falls: explained.** `tables/cities.csv` is built from the single-fault reading of the faults (`crustal/build.py`, lines 420 and 480: the sources `S` and rates `RR` that also make `fault_sources.csv`). There the system is one fault of 446 km instead of 490 km with the same slip rate and Mmax 7.9 instead of 8.0: N(≥ 6) +2.9 %, per kilometre +13 %, and within 50 km of the city +16.6 %. The model's tree does not use that reading; it uses the linked ruptures (`faults_mf` in `class_mfd.csv`), whose rates fall 10 % in every bin. The single-fault reading is one tornado row ("fault linkage: segmented").
    - **CSN's own set −13 to −15 %: explained by inference, not by a run.** The crustal model of that set is Arteta et al. (2023) (paper not read). With it the crustal hazard is a plateau over the whole region: 0.549 g at Punta Arenas and 0.550 g at Puerto Williams (PGA, 475 yr), 1.657 g at both (2475 yr), five to eleven times the four NGA-West2 models (0.04 to 0.10 g), and equal at two sites 250 km apart, one 95 % controlled by the faults and one 27 % (row "with faults"). The grid shows the same: about 0.55 g everywhere south of 54° S. So with this model the hazard there does not depend on the distance to the fault system; it follows the system's rate. The system lost 10 % of its rate and its top magnitude bin, the plateau fell 13 %, and its northern edge moved south (−48 % at 52.5° S, +4 % at 52.0° S). Same place, same sign, same cause as with the model's set; the size is a property of that ground-motion model in Magallanes.

#### Outputs (run ids, paths)
- Runs: `data-11`; `cat-34` to `cat-39`; `stats-18` to `stats-22`; `if-10`; `is-08`; `cr-24`; `gmm-06`; `haz-14` (25 sites), `haz-16` (grid), `haz-17` (grid without faults), `haz-15` (disaggregation, running).
- Logs: `logs/final/chain.log`, one log per step beside it, `continue2.log`, `move_sites.log`, `sens.log`.
- Comparisons: `logs/final/compare/` (`tables.py`, one log per stage, `tests.log`, `grid_diff.py` and `.png`; trial, not used).

#### Figures to look at
- `logs/final/compare/grid_diff.png`: change of the mean against `haz-09`; left three maps ±5 %, right the Magallanes region ±45 %. The change is centred on the section taken out.
- `runs/hazard/haz-16/figs/grid/proposed_PGA_475.png` against `runs/hazard/haz-09/figs/grid/proposed_PGA_475.png`.
- `runs/hazard/haz-14/figs/tornado/` and `tornado_matrix.png` against `haz-08`'s.

#### Decisions with Pablo
- **The chain runs without a commit and a tag.** Pablo, 11 Dec: "No, I don't want to commit, man. We commit later." He then committed and tagged it himself during the local steps (0999496, `final-2026-12`).
- **The chain drives the servers itself.** Pablo, 11 Dec: "Just do whatever you want, deploy them. When they come back, you ask me to commit".
- **A VPN drop is accepted.** Pablo, 12 Dec: "vpn can disconnect tonight. It is okay if the job deployment occurs nevertheless."

#### Defaults taken
- The 25 waiting sites jobs moved from rs28 to rs1 (Done 2).
- The chain was not stopped for the two open points: both sit in Magallanes, on the expected fault change, and the grid was already running. Both are explained above.
- The stage comparisons are made by one script over every csv, not by reading each table; the crustal tables are summarised by cause, not row by row (`logs/final/compare/cr.log` holds every line).
- The difference map is a trial figure in `logs/final/compare/`, not a figure of the run.

#### Questions for Pablo
- None. The behaviour of the CSN's crustal model in the south is already decided (D-GMM-03: Arteta et al. (2023) flagged "out of range for long ruptures", the CSN comparison shown also with the NGA-West2 crustal models; Pablo, 5 Dec: "the A23 model is horrible because of the decay"). The paper is still not read.

#### Requests for other sessions
- **Orchestrator:** the Abe offset depends on which events are deeper than 60 km; one override changed 31 magnitudes. Worth a line in the catalogue note (METHODS).
- **Orchestrator:** `cities.csv` and `fault_sources.csv` of the crustal run report the single-fault reading, not the linked rates the tree uses; their headers do not say so.
- **FIG:** the grid interface jobs took 47 to 52 min each on rs28 against 22 min in `haz-09`; cause not looked for.

#### Learnings (proposed lines)
- A depth override can change magnitudes: any rule that selects events by depth (here the Abe offset) reads the overridden depth.
- Two queues on one server take turns job by job; a short job then waits for a long one each time. Keep one run per server, or send the short run elsewhere.
- A ground-motion model outside its region can turn a local source change into a regional one; compare sets per model before reading a difference.

#### Left to do
- **Disaggregation `haz-15`: in (13 Dec, 07:52), 585 jobs, no error; table (171 site-IMT-return periods, 684 rows) and 171 figures made by the chain.** Against `haz-11` (`logs/final/compare/disagg.log`, `disagg_sum.py`, `.log`): the same 684 rows; of the 383 family shares above 1 %, none moves by more than 0.5 points (mean 0.1); mean magnitude within 0.04, mean distance within 0.7 km (largest at Punta Arenas and Puerto Williams, crustal: the Fagnano change), ground motion of the target within 1.8 %. The four tornado rows: the sum of the parts against the row's own total is as in `haz-11` (`cat_band20` 1.6 to 8.6 % low, `master_own` up to 7.7 %, the others and the trees within 1.2 %). Nothing to explain. This run is on `cr-24`; FINAL_02 repeats it on `cr-25` (`haz-20`).
- **Pablo:** commit the report (and `logs/` stays out of git).

## Brief FINAL_02 (13 Dec): the crust again, with the new thickness and Mesamávida

Pablo, 13 Dec: seismogenic thickness by fault group (arc 15 km, forearc 30 km capped by the Slab2 top, backarc 20 km, Magallanes–Fagnano 15 km) and the Mesamávida fault if the CSN holds it (DECISIONS, block "The rules not yet approved, from METHODS_03"). REV_CR implements both (REVIEW_CR.md, "Thickness and Mesamávida"). This brief reruns the crust and what depends on it. Same session, same rules as FINAL_01.

**Start only when all three hold** (check them; do not start on a guess):
1. REVIEW_CR.md has the report "Thickness and Mesamávida", with its tests passing.
2. If that report prepared database files for Mesamávida: they are in `data/raw/` (Pablo copies them; the report says which). If the CSN does not hold the fault, nothing to copy.
3. The disaggregation `haz-15` is in (its tables written), or Pablo has said to stop it.

**Then:**
- New ids, next free: crustal run, hazard sites, grid, disaggregation. A real start with `--no-tag` as in FINAL_01 (Pablo commits later); keep the code snapshot and diff beside the logs.
- Crust: `python -m psha9.pipeline --from crustal --to crustal` on the new config (SHERIFS, the 12 inversions, the catalogue rows, the read-back job).
- Hazard: run the crustal jobs only (trees and every crustal row) and combine them with the interface and in-slab jobs of `haz-14` and `haz-16`, after checking that `if-10` and `is-08` are the sources those jobs read and that their files are unchanged (checksums). Write in the report that the interface and in-slab jobs are reused, and from where.
- Disaggregation: rerun whole (it is computed on the total).
- Ground motion: unchanged (`gmm-06`).

**Checks:** the crustal run against `cr-24`: only the thickness groups and Mesamávida move, by the sizes of REVIEW_CR's table; the hazard at the 25 sites against `haz-14` (more than ten sites), per family and total, with Santiago, Valparaíso, Talca, Concepción and the forearc sites named; the grid difference map against `haz-16`.

**Report:** `orchestration/FINAL.md`, under "Report FINAL_02". Then ask Pablo to commit and tag (suggested `final-2026-12b`).

## Report FINAL_02

### State on 13 Dec, 00:39 (written before the waiting starts; the times of the sending are added below)

**In one line:** the crust is being rebuilt with the thickness by fault group (`cr-25`); as soon as it ends well, the crustal hazard jobs go to the servers by themselves; everything else of the brief (fetch, combination, checks, the new disaggregation) is for after.

#### Decisions with Pablo (in his words)
- Pablo, 13 Dec, on this brief: "Do not wait for haz-15; leave it running, it is fetched tomorrow." "No dry replay: start the crustal rebuild now (the thickness rule; the CSN does not hold Mesamávida, nothing to copy). If it fails, stop and report; nothing is sent." "As soon as the crust is built: build and send the crustal jobs for the 25 sites and the grid (trees and every crustal row), to the least loaded servers." "if pansito disconnects, the jobs keep running and the fetch, the combination, the checks and the new disaggregation are done tomorrow."
- So two start conditions of the brief are set aside by him: `haz-15` is not in (69 of 585 jobs left at 00:27), and the build runs for the first time end to end with the new rule (REV_CR's dry replay was not run).

#### Done
1. **Start conditions.** REVIEW_CR.md holds the report "Thickness and Mesamávida": the CSN does not hold the Mesamávida fault, no database file was prepared, nothing to copy into `data/raw/`; the thickness rule is in code, config and tests (32 pass, by that report).
2. **New ids:** crustal `cr-25`; hazard at the 25 sites `haz-18`; grid `haz-19`. The disaggregation will be `haz-20`. The grid without faults (`haz-17`) is not on the brief's list and is not rerun.
3. **The code as it runs:** `logs/final2/code_at_start.tgz` and `code_at_start.diff` (against the tag `final-2026-12`: REV_CR's six files, 284 lines of diff). `git describe`: `final-2026-12-dirty`.
4. **Crust:** `python -m psha9.pipeline --no-tag --from crustal --to crustal`, started 00:36:59, detached. Summary in `logs/final2/chain.log`; the step's own log is appended to `logs/final/14_crustal.log` (the chain's fixed place; the part of `cr-24` is kept as `logs/final2/14_crustal_cr-24.log`).
5. **Interface and in-slab jobs to be reused: checked** (`logs/final2/checksums.py`, `.log`).
   - Every interface and in-slab job of `haz-14` (59 jobs) and `haz-16` (23 jobs) reads only files of `runs/interface/if-10/` and `runs/inslab/is-08/`.
   - The 107 files they read are equal, by md5, here and on the machine that ran each job (rs1 66 files, rs28 20, rs80 41; no difference). Their dates are 11 Dec 23:08 and 23:19, before the jobs.
   - `haz-18` and `haz-19` name `if-10` and `is-08` as their interface and in-slab sources and run no job of those families.
6. **The crustal hazard jobs** (two overlays, `config/hazard_sites2.yaml` and `config/hazard_grid2.yaml`; `config/hazard.yaml` is not touched, because the waiting `haz-15` still reads it):

   | run | jobs | machine | why there |
   |---|---|---|---|
   | `haz-18`, 25 sites | 33: the two halves of the crustal tree, the reference and the 30 crustal rows | rs80 | idle but for the last `haz-15` jobs; it ran these rows in 0.8 min each |
   | `haz-19`, grid | 24: the two halves of the crustal tree in 12 chunks each | rs1 and rs28, 12 each | rs28 alone took 2.8 h for them in `haz-16` |

   - rs28 is not free: about 81 of its 96 cores are taken by other jobs of Pablo's own account (`vega`, running for three days). That is also why the grid of `haz-16` took twice the time of `haz-09` there. The queue does not wait for them (it waits only for other users).
   - `logs/final2/send.sh` (detached) waits for the crustal step, sends nothing unless `chain.log` says "crustal: done" and the VPN is up, then builds, pushes and starts `haz-18` and `haz-19`, writes the time of each into `logs/final2/chain.log`, and then waits and fetches (`logs/final2/haz_sites.log`, `haz_grid.log`).

#### Left to do (tomorrow, in this order)
- Fetch `haz-15` (the chain of FINAL_01 does it and makes its table and figures); its comparison with `haz-11`.
- `cr-25` against `cr-24`: only the thickness groups move, by the sizes of REVIEW_CR's table.
- Fetch `haz-18` and `haz-19` if pansito was away; combine them with the interface and in-slab jobs of `haz-14` and `haz-16`; tables, figures, verdicts, grid maps.
- The 25 sites against `haz-14`, per family and total, with Santiago, Valparaíso, Talca, Concepción and the forearc sites named; the grid difference map against `haz-16`.
- The disaggregation again, whole (`haz-20`).
- Then ask Pablo for the commit and the tag (suggested `final-2026-12b`).

### State on 13 Dec, 02:30: the crust is built, nothing is sent (the VPN is down)

**In one line:** `cr-25` is built and moves as REVIEW_CR's table says; the VPN dropped while it was building, so **no job of FINAL_02 is on the servers**; a detached script sends them the minute the VPN is back.

#### Done
7. **Crust built: `cr-25`**, 00:36:59 to 02:24:16 (107 min; `cr-24` took 34). The main build alone took 93 min against 23; I did not look for the reason (the laptop was loaded part of the time, load 13). The OpenQuake check of the step ran; the 32 crustal tests pass.
8. **Nothing sent.** At 02:24:28 the first script found the VPN down and stopped as written ("VPN down: nothing sent" in `logs/final2/chain.log`). The VPN was up at 00:36 (the checksums on the servers ran then). I did not touch the VPN (Pablo, 12 Dec: "no veas nada del VPN").
9. **The sending is armed again:** `logs/final2/send2.sh`, detached since 02:25:07. It asks for the VPN every minute; when it is connected it does what the first script did: starts `haz-18` on rs80 and `haz-19` on rs1 and rs28, writes each time into `logs/final2/chain.log`, then waits and fetches. To hold it back: create the file `logs/final2/hold`.
10. **`cr-25` against `cr-24`** (`logs/final2/cr_compare.log`, every table; `cr_classes.py`, `.log`, the classes). Only the thickness groups move.

    Single faults, N(≥ 6) per year (database A, as in REVIEW_CR's table):

    | class | sources | thickness, km | `cr-24` (20 km) | `cr-25` | REVIEW_CR's table | moment rate |
    |---|---|---|---|---|---|---|
    | forearc | 35 | 24 to 30 | 0.0589 | 0.0683 | 0.0683 | +49 % |
    | arc | 80 | 15 | 0.451 | 0.410 | 0.410 | −25 % |
    | backarc | 16 | 20 | 0.0695 | 0.0695 | 0.0695 | equal |
    | Magallanes–Fagnano | 1 | 15 | 0.0571 | 0.0484 | 0.0484 | −25 % |

    What the model's tree uses (the linked systems for the south; `faults_mf` in `class_mfd.csv`):

    | fault group | N(≥ 6) | N(≥ 7) | why |
    |---|---|---|---|
    | forearc (inland and offshore) | +16 % | about twice (0.0017 → 0.0035 per year) | thicker: Mmax 0.2 higher |
    | arc north of the Liquiñe–Ofqui system | −7 % | −58 % (0.0003 → 0.0001) | thinner: Mmax lower |
    | arc, the rest | −1.4 % | −3 % | the faults outside the linked system, at 15 km |
    | backarc | equal | equal | 20 km as before |
    | Liquiñe–Ofqui, linked | +0.1 % | +0.2 % | already at 15 km; the change is the run-to-run scatter of the linked rates (0.6 to 1.1 % between `cr-24` and the run before it) |
    | Magallanes–Fagnano, linked | −0.1 % | −0.1 % | the same |

    - The class totals with a background (forearc) stay: the background takes what the faults do not (forearc total N(≥ 6) +0.1 %, N(≥ 7) +1 to 2 %).
    - New in the files, as REV_CR announced: `tcls` in the file names, the columns `z` and `mmax`.
    - So in the hazard I expect the change where forearc faults are near (more M ≥ 7 on them) and at the arc north of 38° S (less); nothing in the south or the backarc beyond the scatter. This is an expectation, not a result.

#### Defaults taken
- Not waiting at the laptop for the VPN: the script sends by itself. If the VPN only comes back tomorrow, the jobs go out then; the 25 sites take about half an hour on rs80, the grid about 1.5 to 3 hours.
- The hazard runs started by the script carry no `tag:` line in `run.yaml` (they do not go through `psha9.pipeline`); the code they run is the snapshot `logs/final2/code_at_start.tgz`.

#### Left to do
- **The VPN** (Pablo's login). Then the sending times are in `logs/final2/chain.log` and are copied here.
- The rest as listed above, without the `cr-25` comparison (done).

### Sent: 13 Dec, 07:33 and 07:35 (written before the waiting)

The VPN came back at 07:29 (Pablo logged in through the link of `gfzvpn up`); `logs/final2/send2.sh` picked it up at once. Times are pansito's; rs28's own clock is one hour behind.

| run | what | jobs | machine | sent | state at 07:37 |
|---|---|---|---|---|---|
| `haz-18` | 25 sites: the two halves of the crustal tree, the reference, the 30 crustal rows, all on `cr-25` | 33 | rs80 | 07:33:41 | first job done in 125 s, the second running |
| `haz-19` | grid: the two halves of the crustal tree, 12 chunks each | 12 | rs1 | 07:35:31 | chunk 1 running since 07:34:45 |
| | | 12 | rs28 | 07:35:31 | chunk 2 running since 07:35:36 (06:35:36 there) |

- No error in the three queue logs. Load when sent: rs80 28, rs1 95, rs28 151 (rs28 with the `vega` jobs of Pablo's account).
- The same script now waits and fetches both runs; "haz-18 fetched" and "haz-19 fetched" are written into `logs/final2/chain.log`. If pansito is away, the jobs go on and the fetch is done afterwards (`python -m psha9.hazard.remote wait` with each overlay).
- Not yet done: the combination with the interface and in-slab jobs of `haz-14` and `haz-16`, the comparisons, the disaggregation `haz-20`; `haz-15` of FINAL_01 is not fetched yet.

### 25 sites: `haz-18` in and combined (13 Dec, 08:45)

11. **`haz-18` fetched** at 08:40: its 33 crustal jobs on rs80, no error, 0.9 machine-hours.
12. **Combined with the interface and in-slab jobs of `haz-14`** (`logs/final2/combine.py`, `combine_sites.log`): each of the 59 jobs was built again from the configs as they are now and taken only if its hash (job file, the two trees, the sites) is the old one: all 59 are. Their records in `haz-18/jobs/` point to the datastores of `haz-14`, with the key `from_run`. `run.yaml` is written for the whole run (key `combined`; tag `final-2026-12-dirty`); the one of the sending is kept as `run_sent.yaml`. Config of the whole run: `config/hazard_sites2_all.yaml`.
13. **Tables, figures, curves, verdicts** made as in the chain (`logs/final2/haz_sites_tables.log`), with the comparison against `haz-14` (`tables/compare.csv`).
14. **Against `haz-14`** (`logs/final2/sites_diff.log`, `sites_nofaults.log`, `haz18_tables.log`; mean of the model's set).
    - Interface and in-slab: equal (the same jobs).
    - **Total: within 1.4 % at every site, IMT and return period.** Above 0.5 % only at Santiago Peñalolén (+0.9 % PGA at 475 yr, +1.4 % SA(1.0)) and Mejillones (+0.7 % SA(1.0)). The 5 % and 16 % fractiles of the total move by up to 2.2 %.
    - Crustal alone, change in %:

      | site | PGA 475 yr | PGA 2475 yr | SA(1.0) 475 yr | SA(1.0) 2475 yr | total, PGA 475 yr |
      |---|---|---|---|---|---|
      | Santiago centro | +2.8 | +1.2 | +6.8 | +5.3 | −0.01 |
      | Santiago Peñalolén | +4.9 | +10.1 | +7.7 | +15.3 | +0.87 |
      | Valparaíso | +5.0 | +1.9 | +5.0 | +3.8 | +0.05 |
      | Talca | +2.3 | +1.2 | +3.6 | +4.6 | 0.00 |
      | Concepción | +0.3 | 0.0 | +0.6 | +0.2 | 0.00 |
      | Arica | +1.4 | +0.2 | +4.6 | +3.4 | 0.00 |
      | Iquique | **−4.1** | −3.6 | −3.9 | −2.5 | −0.26 |
      | Calama | +2.4 | +0.6 | +7.9 | +6.6 | 0.00 |
      | Mejillones | +5.7 | +4.4 | +6.6 | +6.0 | +0.16 |
      | Antofagasta | +3.7 | +2.3 | +6.7 | +5.4 | +0.01 |
      | Puerto Montt | +2.5 | +2.2 | +2.3 | +3.3 | +0.06 |

      The other 14 sites: crustal within 1 % (Chañaral to Fray Jorge within 0.2 %; Pucón, Hornopirén, Puerto Aysén, Punta Arenas, Puerto Williams within 0.8 %, the linked systems being at 15 km as before).
    - The direction is the thickness rule: up where forearc faults are near (30 km, Mmax 0.2 higher), nothing in the south. The crustal background alone (the row without faults) is equal at every site.
    - **Iquique goes down** though its faults are forearc faults. My reading, not tested: the Zofri fault under the town keeps its slip rate, its N(≥ 6) rises only 8 %, and its ruptures are now spread over a plane 31 km wide instead of 21, so fewer of them are shallow under the site. In the total it is −0.3 %.
    - The single branch of the tornado reference moves by 1 to 2 % at Pucón, Hornopirén, Puerto Aysén (tree: within 0.4 %): the run-to-run scatter of the linked rates, larger in one branch than in the tree's mean.
    - **Tornado verdicts:** 51 levels as before; one changes. "Max. jump distance" of the linked ruptures: spread 8.6 % → 10.6 % (now largest at Hornopirén), so it crosses the 10 % line and the line says "branch" where the tree holds it fixed. Its inputs did not change (15 km); the move is the scatter of the linked rates between two builds. The other crustal levels move by up to 2 points, except "fault linkage" (50.9 → 40.0 %, Puerto Aysén: single faults of the arc are now 15 km thick).

### Report FINAL_02, whole (13 Dec, 10:41; the disaggregation `haz-20` is running)

**In three lines.** The crust was rebuilt with the thickness by fault group (`cr-25`); its hazard jobs were run at the 25 sites and on the grid and combined with the unchanged interface and in-slab jobs. The total hazard moves by at most 1.4 % at the 25 sites and by more than 1 % at 159 of 34 841 grid nodes (PGA, 475 yr), all next to faults whose thickness changed. Nothing is unexplained; the disaggregation on the new totals is on the servers.

The sections above ("State on 13 Dec, 00:39", "02:30", "Sent", "25 sites") hold the steps 1 to 14 with their times and numbers; this section closes the report.

#### Done
15. **Grid `haz-19`:** 24 crustal jobs on rs1 (12, 2.0 machine-hours) and rs28 (12, 1.2), 07:35 to 09:44, no error. Combined with the 24 interface and in-slab chunks of `haz-16` (`combine_grid.log`: 24 of 24 with the same hash). Tables, noise, check against the sites and maps made as in the chain (`logs/final2/haz_grid_tables.log`, 09:45 to 10:36). Config of the whole run: `config/hazard_grid2_all.yaml`.
    - Check against the 25 sites (`haz-18`): −6.1 to +6.2 %, as `haz-16` against `haz-14` (−6.1 to +6.2). Monte Carlo noise of the fractiles: max 3.7 %, p95 3.0 %, as before.
16. **Grid against `haz-16`** (`logs/final2/grid_diff.py`, `.log`, `.png`; total mean of the model's set; the same 104 523 values):

    | | PGA 475 yr | SA(1.0) 475 yr | PGA 2475 yr | SA(1.0) 2475 yr |
    |---|---|---|---|---|
    | range, % | −8.4 to +1.7 | −7.7 to +3.7 | −6.4 to +1.4 | −7.3 to +4.7 |
    | nodes above 1 % (of 34 841) | 159 | 234 | 99 | 176 |
    | above 2 % | 53 | 64 | 35 | 48 |
    | above 5 % | 16 | 7 | 3 | 4 |

    - **Down:** one patch on the arc at 37.1° S, 71.1° W (largest −8.4 %; the arc faults north of the Liquiñe–Ofqui system, now 15 km thick: N(≥ 7) −58 %).
    - **Up:** next to forearc faults: 17.7–25° S (up to +1.7 % in PGA, +4.7 % in SA(1.0) at 2475 yr), 33–34.5° S (up to +1.6 %), and the forearc faults near 38.5, 39.8 and 42° S (up to +1.9 %). Faint patches of less than 1 % along the arc south of 43° S are the scatter of the linked rates.
    - **No change:** 27–32° S (within 0.01 %; the backarc faults keep 20 km and lie outside the grid) and south of 47° S (−0.8 to +0.2 %, the scatter of the linked rates).
17. **Disaggregation `haz-20` sent at 10:39:19:** 585 jobs, 195 each on rs80, rs1 and rs28 (`config/hazard_disagg2.yaml`, `logs/final2/send_disagg.sh`, `haz_disagg.log`). Targets: the totals of `haz-18`. The 77 row targets differ from those of `haz-15` by at most 0.3 %. The first jobs were running on the three machines at 10:40. The script waits, fetches, and makes the table and figures.
18. **`haz-15` (FINAL_01) came in** at 07:52; its comparison with `haz-11` is in "Left to do" of Phase B above (no share moves by more than 0.5 points).

#### Outputs
- Runs: `cr-25`; `haz-18` (25 sites, 92 jobs: 33 own, 59 of `haz-14`); `haz-19` (grid, 48 jobs: 24 own, 24 of `haz-16`); `haz-20` (disaggregation, running). `haz-17` (grid without faults) is not rerun: the crustal background alone is equal at the 25 sites.
- Configs (new, not in git): `config/hazard_sites2.yaml`, `hazard_grid2.yaml` (what was sent), `hazard_sites2_all.yaml`, `hazard_grid2_all.yaml` (the whole runs, for the tables), `hazard_disagg2.yaml`; `config/crustal.yaml` (run id and the `code:` line). `config/hazard.yaml`, `hazard_grid.yaml`, `hazard_disagg.yaml` still name `haz-14`, `haz-16`, `haz-15` and `cr-24`.
- Logs and scripts: `logs/final2/` (`chain.log` is the summary with every time; code snapshot `code_at_start.tgz`, `.diff`).
- Notes touched: `docs/methods/HAZARD.md` (the `haz-15` numbers).

#### Figures to look at
- `logs/final2/grid_diff.png`: the grid, `haz-19` against `haz-16`, four panels, with the faults by thickness group. Trial figure, not used.
- `runs/hazard/haz-18/figs/tornado/`, `tornado_matrix.png`, `crustal_faults.png`: against the same files of `haz-14`.
- `runs/hazard/haz-19/figs/grid/proposed_PGA_475.png`: against `haz-16`.
- `runs/crustal/cr-25/figs/`: against `cr-24`.

#### Decisions with Pablo (in his words)
- 13 Dec, on this brief: quoted in "State on 13 Dec, 00:39" above.
- 13 Dec, by the orchestrator's update (DECISIONS, "The model is frozen"): "the paper's model is final-2026-12 + cr-25. Let haz-19 finish and combine it; send the disaggregation haz-20 now on haz-18; then the comparisons and the report. Nothing else is rebuilt."
- 13 Dec, 09:15: "tell me when the grid is in" (told at 09:47).

#### Defaults taken
- The interface and in-slab jobs are not copied as results: their records in the new runs point to the datastores of `haz-14` and `haz-16` (key `from_run`). So `haz-18` and `haz-19` need those two runs to stay where they are.
- `run.yaml` of `haz-18` and `haz-19` was written again at the combination, for the whole run (the disaggregation reads the settings there); the one of the sending is `run_sent.yaml`. Tag recorded: `final-2026-12-dirty`.
- Machines: 25 sites on rs80; grid on rs1 and rs28; disaggregation in equal shares on the three (in `haz-15` rs80, with two shares, was the last to finish).
- The comparison against `haz-14` at the sites is the table step's own (`compare: {run: haz-14}` in the overlay).
- The new overlays are separate files; the configs of the tag are left as they were, so that the tag still runs as it did.

#### Questions for Pablo
None. Two things to know, both already on the orchestrator's post-freeze list or below 5 %:
1. Iquique's crustal hazard goes down 4 % (total −0.3 %) under the thicker forearc faults; my reading (ruptures spread over a deeper plane under the town) is not tested.
2. "Max. jump distance" crossed the 10 % line by the scatter of the linked rates (8.6 → 10.6 %).

#### Requests for other sessions
- **Orchestrator:** the run ids of the frozen model in DECISIONS are as you wrote them (`haz-18`, `haz-19`, `haz-20`). STATUS: the hazard configs of the tag do not name the frozen runs; the overlays `*2*.yaml` do.
- **FIG:** the hazard figures of the paper read `haz-18`, `haz-19` (and `haz-20` when in) with `PSHA9_HAZARD_ALT=hazard_sites2_all.yaml` / `hazard_grid2_all.yaml` / `hazard_disagg2.yaml`; crustal file names carry `tcls`.
- **Notes (my own, METHODS_03):** `HAZARD.md` and `GROUND_MOTION.md` carry the numbers of `haz-14`, `haz-16`, `haz-15`; one pass to `haz-18`, `haz-19`, `haz-20` is needed (the totals move by at most 1.4 % at the sites; the crustal tornado rows by more). Not done here: not in this brief.

#### Learnings (proposed lines)
- A family whose sources did not change is not run again: build its jobs from the present configs and take the old ones only if the hash is the same; the record points to the old datastore.
- A sender that needs the VPN waits for it in a loop; it does not stop at the first look.
- The crustal build took 107 min against 34 with other work on the laptop: give it the machine or expect three times the time.
- A tornado level within 2 points of the 10 % line can change sides between two builds while the linked rates are not seeded.

#### Left to do
- `haz-20`: fetch (the script does it; expected this evening, 9 to 14 hours after 10:39), its table and figures, the comparison with `haz-15`, three lines here.
- Then Pablo's commit and tag (suggested `final-2026-12b`): the code and config of the crust (REV_CR's six files), the five new overlays, the reports and notes.


## Brief FINAL_03 (13 Dec): the one final run

Pablo, 13 Dec: one final run after every note is validated; "I would like to see tornado results before sending final model in the night"; "want to be sure we are completely ready before deploying, and then AGAIN finding a detail". The list is DECISIONS, "One final run, after every note is validated", items 1–16, and the validation blocks under it (CRUSTAL, CATALOGUE/CLASSIFICATION, DATA, GROUND_MOTION, HAZARD). That list is the whole scope: nothing else changes. Anything found outside it is reported, not fixed.

Rules as FINAL_01: nothing written under `data/raw/` by any tool (prepare files beside it, Pablo copies them in); no git command that changes the repository; on the servers only your own home and results, no sudo, no remote deletes; say beforehand which steps take long.

### Step 1: implement, each session its part, with tests (no model run)
Each session writes "Report FINAL_03 (its name)" in its own orchestration file, with the files changed, the tests run and passing, and for each item the line of DECISIONS it implements.

**REV_CR** (crust):
- Buffers (CRUSTAL block, D-CR-13 reversed): per fault, the surface projection of the fault plane to the thickness of its class, plus 10 km each side; buffers merged; a grid cell is cut at Mw 6 if its centre is inside; outside, the background keeps its class Mmax. Write the buffers as a GeoJSON in the run, and a map figure.
- The check of the faults against the fit, per region, becomes faults + background above Mw 6 outside the buffers, against the fit (`join.csv`).
- The inversion in the Liquiñe–Ofqui region fits the in-buffer share of the regional fit (item 14; UCERF3, Field et al. 2014): the share is the smoothed rate inside the buffers over the region's, written in the run.
- Mesamávida into database A (items 10, 15): geometry from CHAF, slip rate 0.58 mm/yr, dip 35° E (vegaruiz_2025), class by its position. The database file is prepared beside `data/raw/`; say which file Pablo copies where.
- Magallanes–Fagnano: rake 0° on all six sections; vertical; 5.9 mm/yr (item 8).
- SHERIFS seed applied in our wrapper; each branch the mean of 5 runs (item 11). Show two builds give the same rates.
- Hypocentre depth (item 13): from the crustal events of each class with the best depths (GCCEL, ISC-EHB L1, and Potin where the depth rule of CATALOGUE lets it lead), one representative depth per class (the median; the reference, replacing 10 km) and three depths with weights (the tertiles' medians, 1/3 each; a tornado row `depth3` against the reference). Table of the depths and counts per class in the report before building.

**REV_CAT** (catalogue and DATA):
- Items 4 and 6: Copiapó 1859 and the audit corrections (already in `data/raw`, check the build reads them); USCGS and NEIS mb of 1964–72 converted as NEIC; the two matching cases of AUDIT_MW and Potin 94794 (code in `match.py`); 1913-08-06 depth by D-CLS-02; 1946-08-02 interface after Métois et al. 2014; the acceptance tests drawn on the new catalogue.
- DATA builds the model's Antarctic plane (from 46.2° S, dip 15°, 5–50 km); the old plane and its figures go. Puerto Williams at −67.610, −54.934.
- `REFERENCES.md`: ISC-GEM v13 (21 Oct 2026).

**REV_STATS**:
- Convergence 6.7 cm/yr (item 12), cited to Métois et al. 2013 (and its three sources) in config, note and REFERENCES.
- Completeness estimators as their papers (DECISIONS item 19): Woessner and Wiemer 2005 b_ave over the 5 cutoffs Mco to Mco + 0.4; Clauset et al. 2009 cutoff at the minimum KS distance, then p ≥ 0.1. Report the new steps against `stats-18` before anything is built on them.
- The Albarello sentence of STATS.md (flag 5): which is right, early or late, from the run's own check; fix the sentence.
- The supplementary figure "Full margin per segment", if not done.
- The Antarctic coupling rule counts every Mw ≥ 6 with its epicentre in the surface footprint of the Antarctic plane, any class, each as one event, from 1960 (the first such event); 1970-06-14 out by its published strike-slip mechanism (DECISIONS item 17: five events, coupling about 0.138). List the events and the new coupling in the report before the chain; the count from 1964 (two events, 0.088) is written beside it.

**REV_HAZ**:
- Interface and in-slab ruptures from Mw 5.5 in trees and rows; crustal from 5.0 (item 9).
- The new crustal row `depth3`; the job with the lists cut at Mw 9.5 as a measurement (11 Dec).
- The chain split as below, with a stop after the 25 sites.

### Step 2: readiness check (a new session, blind)
A fresh Claude Code session that has not built any of it reads DECISIONS (the list and the validation blocks of 13 Dec), the four reports of step 1, `git diff` against the tag `final-2026-12`, and runs `pytest` and the chain's `--dry`. For every item 1–16: implemented where, tested how, or missing. Any change in the diff that no item asks for is listed. Report: `orchestration/READY.md`. The chain starts only when that report has no "missing" and Pablo has read it.

### Step 3: the chain to the 25 sites, then stop (REV_HAZ)
After Pablo commits and tags (suggested `final-2026-12c`) and says start, everything from scratch, every run with a new id, nothing reused from earlier runs (Pablo: "Re-run all from scratch and we have a clean slate"): DATA, CAT and twins, STATS and overlays, IF, IS, CR, GMM, then the hazard at the 25 sites (trees, every row, the GMM rows). Then **stop**: report the tornado table and figure (the verdicts at PGA 475 yr as always; also the tornado at PGA 2475 yr and at SA(0.2) and SA(1.0) 475 yr, for Pablo to look at, no verdicts), the depth row and the comparison with `haz-18` per family and total, with every change above 1 % at a site traced to an item of the list. Say how long the grid and the disaggregation will take.

### Step 4: the grid and the disaggregation (night, after Pablo's word)
The 0.05° grid with the sets of the model, the no-faults grid, the disaggregation on the new totals. Report under "Report FINAL_03", step 4.

## Report FINAL_03 (REV_HAZ), step 1 (13 Dec, 15:50)

Code, config and tests only. No model run, nothing built under `runs/`, nothing sent to a server.

### Done
1. **Smallest rupture in the hazard** (DECISIONS, "One final run", item 9; "Validation of HAZARD.md", "Smallest rupture in the hazard").
   - `config/hazard.yaml` holds one setting per family, `mmin: {interface: 5.5, inslab: 5.5, crustal: 5.0}`. It replaces `tornado_mmin`.
   - Every job of a family reads it: the trees, the tornado rows, the single-row jobs (the grid without faults), the disaggregation jobs and the measurement job of point 3. Before, the trees and the disaggregation ran from the files' Mw 5.0 and only the interface and in-slab rows from 5.5.
   - The fits and the source files still start at Mw 5.0; the cut is in each `job.ini` (`minimum_magnitude`).
2. **The crustal row `depth3`** (item 13).
   - The job builder needs no change: the run of the 25 sites takes every row of the crustal `tornado.json` (`rows: {crustal: all}`), and the tornado table and the verdicts take a new level as it comes.
   - Added: its labels in the tornado figure ("three depths", base "one depth").
   - Tested as a row of three branches at 1/3 each, against the reference, from Mw 5.0, each branch read back by its label.
3. **The job with the lists cut at Mw 9.5** (DECISIONS, block of 11 Dec: "measured after the final run (one job with the lists cut at 9.5); no change before"; "Validation of INTERFACE.md": "run as a measurement by REV_HAZ ... no model change").
   - `config/hazard.yaml`, `jobs: mmax: {interface: 9.5}` gives one job, `mmax_if`: the interface tree (the same 8 branches and weights as `tree_if`, counted on `if-10`), the model's ground-motion set, from Mw 5.5.
   - It reads copies of the source files, written into its own job folder, in which every magnitude list ends at the bin centred on Mw 9.5. On `if-10` that drops the bins 9.6 and 9.7 of the margin; the Antarctic list ends at 8.5 and is not touched. The rates below stay as they are: no moment is moved.
   - `tables.py` writes `tables/mmax.csv`: per site, period and return period, the interface alone and the total of the three families, against the tree read at the model's set. A negative number is what the bins above Mw 9.5 add.
   - It is a measurement, not a tornado row: it is in no tornado table, figure or verdict.
4. **The chain in two parts** (brief FINAL_03, steps 3 and 4).
   - `python -m psha9.pipeline` now ends after the step `haz_sites` (the 25 sites: trees, every row, the GMM rows, tables, tornado figure, verdicts), whatever `--to` says, and prints how to go on.
   - The second part (the grid without faults, the grid, the disaggregation) starts only with `--from haz_nofaults_start`.
   - `--dry` still prints both parts, with a line at the stop.

Files changed (mine):
- `src/psha9/hazard/jobs.py`: `mmin` for every job; `capped` (the copy of a source file with its lists ended); the `mmax` job in `specs` and `build`.
- `src/psha9/hazard/tables.py`: `mmax`.
- `src/psha9/hazard/figs.py`: two labels.
- `src/psha9/pipeline.py`: `STOP`, `span`.
- `config/hazard.yaml`: `mmin`, `jobs.mmax`, comments. `config/hazard_grid.yaml`, `hazard_nofaults.yaml`, `hazard_disagg.yaml`: `mmax: {}`, so the measurement job is in the run of the 25 sites only.
- `tests/test_hazard.py` (six new tests), `tests/test_pipeline.py` (two new).
- The five overlays of FINAL_02 (`hazard_sites2.yaml`, `hazard_sites2_all.yaml`, `hazard_grid2.yaml`, `hazard_grid2_all.yaml`, `hazard_disagg2.yaml`): `mmax: {}`, so they read `haz-18`, `haz-19` and `haz-20` as before.

Tests run and passing (13 Dec, 15:40): `tests/test_hazard.py`, `tests/test_pipeline.py`, `tests/test_disagg.py`, 26 of 26. The whole suite at that minute, with the other sessions' files as they stood: 159 of 159.

| test | what it holds | item |
|---|---|---|
| `test_every_job_of_a_family_starts_at_its_magnitude` | trees, rows, single-row jobs and the measurement job carry 5.5 / 5.5 / 5.0; OpenQuake reads that value from the `job.ini` of `tree_if`, `tree_is` and the no-faults job | 9 |
| `test_disaggregation_jobs_start_at_the_family_magnitude` | the same for the disaggregation jobs, trees and rows | 9 |
| `test_a_row_of_three_depths_is_three_branches_of_a_third` | `depth3` against the reference, three branches at 1/3 read back by label, figure labels | 13 |
| `test_lists_end_at_the_bin_of_mmax` | bins above 9.5 gone, every rate below and the rest of the file unchanged; a file with another kind of magnitude distribution, or a list not found, is refused | 11 Dec |
| `test_the_measurement_job_is_the_tree_on_capped_lists` | the tree's branches and weights, the model's set, every file a copy ending at 9.5; the magnitude is in the job's hash | 11 Dec |
| `test_capped_job_against_the_tree` | the table's arithmetic on curves with a known answer, family and total | 11 Dec |
| `test_a_start_ends_after_the_25_sites` | a start ends at `haz_sites`; the rest only by `--from`; `--dry` shows all | brief, steps 3–4 |
| `test_the_measurement_job_is_in_the_run_of_the_25_sites_only` | no overlay of the chain carries the measurement job | 11 Dec |

### Outputs (run ids, paths)
None: no run.

### Figures to look at
None.

### Decisions with Pablo (in his words)
None new. Implemented: "That makes complete sense to me" (Mw 5.5 for interface and in-slab, crustal 5.0); "get 1 and 3 representative depths per class, and put them to tornado"; "I would like to see tornado results before sending final model in the night".

### Defaults taken
- The crustal 5.0 is written into the crustal jobs too. It equals the start of the crustal files (lists from the bin centred on 5.0), so it changes no result; it makes the rule readable in every job.
- The disaggregation jobs start at the same magnitude as the trees (5.5 / 5.5 / 5.0), so the families still add to the total they are disaggregated at.
- "Cut at 9.5" read as: the bin centred on 9.5 (Mw 9.45–9.55) is kept, the bins above are dropped.
- The Mw 9.5 job runs with the 25 sites, not after the grid (DECISIONS: "when the grid is in"): `tree_if` took 11 min with seven models, this job has three, and the number is then on the table at the stop. To move it: `mmax: {}` in `hazard.yaml`.
- The Mw 9.5 job runs the model's set only and is compared with the tree read at that set.
- A start never passes the stop, also with `--to` beyond it.
- Figure labels: "three depths" for the row, "one depth" at 0, on the level name "hypocentre depth".
- `jobs.build` lists a job's files by relative path (`os.path.relpath`), the same text as before for files inside the repo; needed for the test of a job built outside it.
- The run ids of the configs are not changed in this step (see "Left to do").

### Questions for Pablo
None.

### Requests for other sessions
- REV_CR, for `tornado.json`: row id `depth3`, `against` the reference, level "hypocentre depth" (the figure's base label hangs on that name; another name runs, with no label at 0). Either form is read: one branch whose point sources hold the three depths, or three branches at 1/3. With three branches each must name its own files: OpenQuake refuses a source tree whose branches name the same files (met in the test).
- Orchestrator, the run ids. The configs still name the runs of FINAL_01 and FINAL_02, so `--dry` shows "EXISTS, the id is not free" at every step and `cr-24` as "NOT MADE BY THE CHAIN" for the hazard. I left them: the tests of several stages read the run their config names, so new ids before the readiness check would break `pytest` there. Proposal: I set all ids in one pass after the check and before the commit, as in FINAL_01, and show `--dry` with every id free and every run made by the chain. Next free ids today: `data-12`; `cat-40` / `cat-41`, `cat-42` / `cat-43` (NonLinLoc), `cat-44` (± 20 km), `cat-45` (± 12.5 km); `stats-23` to `stats-27`; `if-11`; `is-09`; `cr-26`; `gmm-07`; `haz-21` (25 sites), `haz-22` (grid), `haz-23` (grid without faults), `haz-24` (disaggregation). A session that builds a run before then moves them.
- Readiness session: the "EXISTS" lines of `--dry` are this state, not a missing item.

### Learnings (proposed lines)
- A new key inside `jobs:` of `hazard.yaml` reaches every overlay (dictionaries are merged one level deep): each overlay must name it. A test holds it for the chain's overlays.
- OpenQuake refuses a source tree whose branches name the same files.
- In `haz-20` rs80 finished its 195 disaggregation jobs in under 5 h; rs1 and rs28, loaded by other work, still held 135 and 127 of their 195 at 15:44. Equal shares were the wrong deal on a day like this.

### Left to do
- The run ids in one pass (above), and the machines of the night's runs (the grid on one machine as on 6 Dec or on two as `haz-19`; the shares of the disaggregation once `haz-20`'s times are in). Both before the commit: a start refuses changed files.
- `docs/methods/HAZARD.md` still states the old rule (trees from Mw 5.0, rows from 5.5: settings, flags 3 and 8, rule row 4). It is brought to the final run with the numbers, after the run.
- `haz-20` is running (rs80 done, rs1 135 and rs28 127 jobs left at 15:44); the watch fetches it and makes its table; its three lines go under Report FINAL_02.
- Steps 3 and 4 of the brief.

### Before the commit (REV_HAZ, 13 Dec, 18:45; after `orchestration/READY.md`)
The five points of the orchestrator, nothing else. The chain is not started.
1. Run ids, one pass, 83 lines in 18 config files (only the settings, no comment): `data-12`; `cat-40` / `cat-41`, `cat-42` / `cat-43` (NonLinLoc), `cat-44` (± 20 km), `cat-45` (± 12.5 km); `stats-23` to `stats-27`; `if-11`; `is-09`; `cr-26`; `gmm-07`; `haz-21` (25 sites), `haz-23` (grid without faults), `haz-22` (grid), `haz-24` (disaggregation). `config/hazard.yaml`: `sources.crustal` `runs/crustal/cr-26` (was `cr-24`), `cities` `runs/data/data-12/sites_cities.csv`. The labels of the catalogue rows carry the new ids too. `--dry`: no id taken, no run "NOT MADE BY THE CHAIN", no input missing.
2. The nearest-neighbour margin row: nothing changed.
3. `crustal/build.py`: the level of `depth3` is "hypocentre depth", as `hazard/figs.py`.
4. `crustal/build.py` line 222: the comment says the inversion fits the whole regional fit (item 22). Code unchanged.
5. `pyproject.toml`: `testpaths = ["tests"]`.

`pytest tests` after the pass (18:41, `logs/final2/pytest_ids.log`): 134 passed, 32 failed, 3 skipped (169 in all, as READY counted). Every failure is a file of a run that the chain has not built yet: `stats-23` 21, `if-11` 6, `cr-26` 2, `cat-41`, `data-12`, `is-09` one each (`test_crustal.py` 20, `test_hazard.py` 9, `test_inslab.py` 2, `test_classify.py` 1). These tests read the run their config names; they pass again once the chain has built it (the crustal step runs its own). Not run again on the old ids after points 3 to 5: the three edits are one string, one comment and one setting; no test or other code holds the old level name (searched), and `build.py` compiles.

Left before a start: Pablo's commit and tag. The machines of the night's runs are as in FINAL_01 (grid rs28, without faults rs80, disaggregation rs80 twice, rs1, rs28); changing them later needs a commit.

`haz-20`: the VPN was down from about 15:50 to about 18:40; the fetch saw nothing in between (rs1 134, rs28 127 jobs not fetched at 18:32; rs80 all in). The jobs ran on; the fetch goes on by itself. The five overlays of FINAL_02 (`config/hazard_*2*.yaml`) now name the frozen source runs and sites themselves (`if-10`, `is-08`, `cr-25`, `data-11`), since `hazard.yaml` names the new ones; without that the table of `haz-20` would look for `data-12`. For the same reason `hz-status` cannot list a run until the chain has built `if-11`.

## Report FINAL_03 (REV_HAZ), step 3

### State on 13 Dec, 18:54: the chain is running
- Pablo committed (`c49454f`) and tagged `final-2026-12c`; the `--dry` header showed no refusal. He deleted the staging folder `data/for_raw/faults`; the database in `data/raw/faults/` holds Mesamávida (138 faults, one Mesamávida row), no tracked file changed.
- Pablo, 13 Dec, to "Do you want me to start the chain now?": "yes".
- Started 18:54:09: `python -m psha9.pipeline` (script `logs/final3/start.sh`, output `logs/final3/pipeline.log`, times in `logs/final3/chain.log`, one log per step in `logs/final/`, appended to those of FINAL_01). It ends by itself after `haz_sites` (`haz-21`, the 25 sites).
- `data-12` built at 18:54:10 (Puerto Williams at −67.610, −54.934; `tag: final-2026-12c` in its `run.yaml`).
- `haz-20` is still being fetched from rs1 and rs28; the jobs of `haz-21` on those two machines queue behind what is left of it.

### State on 13 Dec, 20:23: the chain stopped at the ground-motion step (a question for Pablo)
- Steps 1 to 14 ran in 87 min: `data-12`, `cat-40` to `cat-45`, `stats-23` to `stats-27`, `if-11`, `is-09`, `cr-26` (35.8 min, its OpenQuake check and the 32+ crustal tests of the step passed). Nothing is sent to the servers.
- Step 15 (`python -m psha9.gmm.run`) wrote `gmm-07` whole and then stopped as built: "the rule's sets differ from the model's". The selection rule on the new catalogue keeps four interface models, Parker 2020, Abrahamson–Gülerce 2020, Zhao 2016 and **Kuehn 2020 (South America)**; the model (`config/model.yaml`) has the first three. In-slab is unchanged (Parker, Zhao).
- Why, traced: one event more among the records. `cl20140401235804`, the Mw 7.0 aftershock of Iquique (1 April 2014, 23:58), enters with 6 records: the matching correction of the catalogue audit (`AUDIT_MW.md`, case `cl20140401235758`; DECISIONS, "One final run", item 4). Nothing else differs between the two record sets: the other 965 events have the same class, Mw and record count (10 649 records against 10 643).
- The numbers (`gmm-07` and `gmm-06`, `tables/select_boot.csv`, `tables/stability.csv`), interface, Mw ≥ 6.5:

  | | `gmm-06` (37 events, 730 records) | `gmm-07` (38 events, 736 records) |
  |---|---|---|
  | Kuehn 2020, share of resamples where it is among the best (the rule keeps ≥ 0.05) | 0.043 (0.041–0.051 over five seeds) | 0.065 (0.065–0.086 over five seeds) |
  | Parker / Abrahamson–Gülerce / Zhao | 1.00 / 0.27 / 0.20 | 1.00 / 0.27 / 0.18 |
  | Montalva 2017 (next below) | 0.037 | 0.021 |
  | the set after the bias test | three models, no drop | four models, no drop |

- What it would change: `GROUND_MOTION.md` (the borderline note) gives "about 8 %" more coastal interface hazard with Kuehn in the set; that number is from an earlier run, not measured on this catalogue.
- `gmm-07/run.yaml` has no `tag` line: the chain writes it when a step ends, and this one did not.
- Not done: nothing changed in code or config; the chain is not restarted. Either way it goes on from the 25 sites; the hazard reads the set from `config/model.yaml`.
- Figure: `logs/final3/gmm_pbest.png` (script beside it): the five best interface models, five seeds, before and after the new event, with the 0.05 line.
- **Question for Pablo (asked in chat, 20:30): which interface set runs?**
  1. The rule's four (Parker, Abrahamson–Gülerce, Zhao, Kuehn, 1/4 each). Needs `config/model.yaml` (the set), `config/gmm.yaml` (`gmm-08`), a commit and a new tag; then the chain goes on from the ground-motion step. The interface jobs run four models instead of three.
  2. The validated three ("Ground motion: no change", item 7). No commit; the chain goes on from the 25 sites. The paper then says that the rule on the final catalogue keeps Kuehn too.
  Recommendation: 1. The rule is the approved method and it is in the chain so that the set follows the catalogue; Kuehn passes at all five seeds now, not at one of five as before.

### State on 13 Dec, 20:45: the three interface models stay; the restart waits for a commit
- Pablo, 13 Dec, to "Which interface ground-motion set should the final run use?": "No, none more hazard from the ground motions." The model's three interface models stay (Parker, Abrahamson–Gülerce, Zhao); `config/model.yaml` is not changed. To state in the paper: on the final catalogue the rule keeps Kuehn 2020 too (0.065; 0.065–0.086 over five seeds), after one event more (the Mw 7.0 aftershock of 1 April 2014).
- The chain is not restarted yet. Its start check refuses a changed tracked file, and this report (`orchestration/FINAL.md`) is one since the tag. Code and config are as tagged. Ways on: Pablo commits this file and tags again, or the chain starts with its own `--no-tag` (the run then carries `final-2026-12c-dirty`). Asked in chat.
- Pablo asked how a record's event gets its class when the catalogue gives weights. As the code does it (`gmm/records.py`): the flatfile event is matched to the nearest catalogue event in time (within 90 s and 150 km; else within 330 s, 50 km and 0.3 in Mw); the event takes the class of its largest weight, whole, and all its records count fully in that class; nothing is weighted. Counts on `gmm-07`: interface 383 of 530 events have a largest weight below 1 (104 below 0.9, 32 below 0.75, 12 below 0.6, lowest 0.51); in-slab 41 of 384 (lowest 0.54). On Mw ≥ 6.5, where the models are chosen: interface 17 of 38 below 1, one below 0.9 (0.76, the Mw 6.6 of 3 April 2014, 27 records); in-slab 2 of 10 (0.74 and 0.82).

### State on 13 Dec, 20:57: Pablo's question on the edge of the selection ("Kuehn is right on the edge")
- Inside the present rule there is no way to keep Kuehn out on the final catalogue: it is above the 0.05 line at all five seeds (0.065–0.086), by more than the noise of 1 000 resamples (about ± 0.007 near 0.05). On the catalogue before, it was on the line (0.041–0.051).
- Trial, not used (`logs/final3/gmm_weights.py`, `.csv`; on the frozen 25 sites, `haz-18`): the three models weighted by their support in the selection (Parker 0.69, Abrahamson–Gülerce 0.19, Zhao 0.12) instead of 1/3 each. Total at 475 yr: PGA −3.5 to +6.8 % (median +1.2), SA(1.0) 0.0 to +9.9 % (median +4.5); Santiago centro +4.6 %, Arica +3.0 %, Antofagasta −1.5 %. Each model alone against the set, total PGA 475 yr: Parker −6.1 to +12.0 %, Abrahamson–Gülerce −2.7 to +4.5 %, Zhao −13.9 to +7.7 %.
- Ways put to Pablo: (1) keep the three and state the edge; (2) weights by support, no in/out line (more hazard, a new method); (3) a stricter line, 0.10, which gives the same three on both catalogues but is a number chosen after the result. Recommended: 1, with Kuehn as a measured row of the tornado if he wants its size on the final model.

### State on 13 Dec, 21:01: the chain runs again, from the 25 sites
- Pablo, 13 Dec, to "Should I add Kuehn as a tornado row before you commit and tag?": "No, just commit". No row; the model and the configs are as tagged in `final-2026-12c`.
- On that word I committed this report alone (`692611a`, one file) and tagged it `final-2026-12d`; nothing pushed. Code and config of `final-2026-12d` equal `final-2026-12c`. `data-12` to `cr-26` carry `final-2026-12c` in their `run.yaml`, `haz-21` will carry `final-2026-12d`; `gmm-07` has no tag line (its step did not end).
- Started 21:00:51: `python -m psha9.pipeline --from haz_sites` (`logs/final3/start2.sh`): the 93 jobs of `haz-21` to rs1, rs28 and rs80, then the fetch, the tables, the tornado figure and the verdicts; it ends there by itself.
- For the night's start this report has to be committed again, or that start refuses.
- Sent, 13 Dec, 21:11:48: the 94 jobs of `haz-21` (the 93 counted before plus the crustal row `depth3`), 32 on rs1, 31 on rs28, 31 on rs80; the queues started on all three, no error. The fetch runs (`logs/final/16_haz_sites.log`).

### State on 13 Dec, 21:23: DECISIONS item 26 (Allen–Hayes alone) applied; waiting for the commit and tag
- **Where the chain was** (21:14): in the step `haz_sites`. The 94 jobs of `haz-21` had been sent at 21:11:48 and were running; none was fetched. The orchestrator's third case.
- **Stopped, my own jobs only:** the local chain and its fetch of `haz-21` (process ids 3117474, 3117478, 3119761, 3119762); on rs1, rs28 and rs80 the queue of `haz-21` (the processes whose job list starts with `tree_`, `row_` or `mmax_`), on rs28 the OpenQuake job 710 (`psha9 haz-21 row_if_ref`) and its worker processes, by process id (they had gone on after the queue was killed). Checked after: no process under `runs/hazard/haz-21` on any machine. The `haz-20` disaggregation was not touched and goes on (rs1, rs28). Scripts: `logs/final3/stop_haz21.py`, `stop_orphan.py`, `look.py`, `look2.py`.
- **`haz-21` is a stopped run, not used:** four of its 94 jobs ended on the servers (rs80 calcs 823–825: `tree_cr_A_t15`, `row_if_master_own`, `row_if_geo09`; rs28 calc 709: `tree_is`), nothing was fetched. Its folder stays as it is. No earlier 25-site run of the final chain finished, so there is no per-site table "before and after item 26" from two runs; the row `msr_strasser` of the new run gives Strasser alone against Allen–Hayes alone.
- **Kept, with their ids:** `data-12`, `cat-40` to `cat-45`, `stats-23` to `stats-27`, `is-09`, `cr-26`, `gmm-07`. `if-11` stays on disk, not used.
- **The change (item 26):**
  - `config/model.yaml`: interface tree `msr: options: [allenhayes]` (was `[strasser, allenhayes]`); two comments.
  - `src/psha9/interface/build.py`, one line: a scaling relation that is the tree's only one gets no row of its own (it would equal the reference). The rows `msr_strasser` and `msr_thingbaijam` come from the same line as before: each relation alone on the reference branch, against the reference, which now runs Allen–Hayes. Every other row runs Allen–Hayes too. With one option the build writes "rupture scaling" under `fixed` in `tree.json`, not as a branch set: no zero-weight branch.
  - `src/psha9/hazard/figs.py`: the tornado figure writes "Allen–Hayes" at 0 of the interface row "rupture scaling".
  - Tests: `tests/test_hazard.py` (the pattern of the branch ids in `test_labels_read_back`; new `test_interface_scaling_is_allen_hayes_alone_and_the_others_are_rows`), `tests/test_interface.py` (new `test_tree_scaling_is_allen_hayes_alone`).
  - Not touched: `figures/interface/if_scaling.py`, figure 59, `docs/methods/INTERFACE.md`.
- **New ids** (9 lines in five config files): `if-12`; `haz-22` (25 sites), `haz-23` (grid), `haz-24` (grid without faults), `haz-25` (disaggregation). `haz-21` is taken by the stopped run.
- **`pytest tests`** (21:20, `logs/final3/pytest_item26.log`): 163 passed, 7 failed, 1 skipped. The 7 are hazard tests that read the interface run of the config, `if-12`, which the chain has not built yet (all seven: file of `if-12` not found). The start script runs the interface, hazard and chain tests again right after `if-12` is built and sends nothing if one fails (`logs/final3/start3.sh`).
- **`--dry --from interface`**: `if-12` and `haz-22` to `haz-25` free; no run "not made by the chain"; no input missing. `is-09`, `cr-26` and `gmm-07` show "EXISTS": their steps are not run again (the start is `--from interface --to interface`, then `--from haz_sites`).
- **Tag:** `final-2026-12d` is taken (the report commit of 20:59, on Pablo's "just commit"); suggested `final-2026-12e`. `data-12` to `cr-26` carry `final-2026-12c`; `if-12` and `haz-22` will carry the new tag.
- **Expected** (DECISIONS item 26, trial of 3 Dec): −0.7 to −3.8 % at PGA 475 yr on the coast against 0.5 / 0.5. In `haz-18` at Huasco coast: Allen–Hayes alone −3.1 % of the total against the mean of the three relations, Strasser alone +3.0 %.
- **Sentences of `docs/methods/INTERFACE.md` that change after the run** (line numbers of today's file):
  - 100: "In the tree: Strasser ... and Allen–Hayes ..., 0.5 / 0.5 (D-IF-05)" → Allen–Hayes alone (item 26); Strasser and Thingbaijam rows.
  - 103–105: the magnitudes that fill the margin and the "Mw 9.5 takes about 370 000 km², about 2 300 km" sentence are Strasser's; with Allen–Hayes a Mw 9.5 is about 150 000 km² (about 920 km on our margin, computed 13 Dec from OpenQuake's class); numbers from `if-12` `tables/area_check.csv`.
  - 107: "Why these two relations (D-IF-05)" → why Allen–Hayes alone, in the words of item 26 (the width limit of great ruptures, not the misfit test; chosen after a result).
  - 166: "Rupture scaling: Strasser and Allen–Hayes, 0.5 / 0.5" (the weights list).
  - 203: the tornado table: `msr_thingbaijam` is now against Allen–Hayes alone (new numbers); new row `msr_strasser`.
  - 216: the sentence of the verdicts against the 10 % line (the rupture-scaling level, new run).
  - 257: "chosen after a result", item 2 (Thingbaijam out of the tree): add Allen–Hayes alone as an item, as item 26 says.
  - 279: the table row on the bins above Mw 9.5 ("about 2 300 km by Strasser"): the measurement job now runs on Allen–Hayes lists.
  - 345: the rules table, row 24 (D-IF-05).
  - 365: the dropped path #64, "One interface scaling relation only, Allen–Hayes alone", is now the model (`TRIED_AND_DROPPED.md` too).

### State on 13 Dec, 21:33: commit and tag; `haz-20` stopped; the chain runs again
- Pablo, 13 Dec: "¿Puedes hacer tú los commits y el tag?" Done: commit `249b4c6` (13 files, with `DECISIONS.md` and `REVIEW_SRC.md` of other sessions), tag `final-2026-12e`; nothing pushed.
- Started 21:28:09 (`logs/final3/start3.sh`): `if-12` built 21:29:30 with its OpenQuake check; the interface, hazard and chain tests on it pass (21:29:36, `logs/final3/pytest_if12.log`); then `python -m psha9.pipeline --from haz_sites`: `haz-22` is being sent to rs1, rs28 and rs80.
- Pablo, 13 Dec, to "¿La detengo o la dejo terminar?" (`haz-20`, the disaggregation of the frozen model, which shared rs1 and rs28 with the new run): "Detén haz-20, prefiero el tornado antes". Stopped, `haz-20` only: the local fetch (process 2983950 and its script), on rs1 and rs28 the queues with a job list starting with `dis`, the executing jobs 697 (rs1) and 713 (rs28) and their processes, by process id, a second time with SIGKILL because the calculations restarted their workers (`logs/final3/stop_haz20.py`, `stop_haz20b.py`). Checked after: nothing under `runs/hazard/haz-20` runs on any machine; the `haz-22` queue on rs1 was not touched (its job 698, `tree_if`, executing).
- `haz-20` is incomplete and stays as it is: 492 of its 585 jobs ended on the servers (rs80 195, rs28 165, rs1 132), 488 are fetched here; no table was made. The frozen model's disaggregation is `haz-15` (on `cr-24`); the new one will be `haz-25`.
- Sent, 13 Dec, 21:38:17: the 93 jobs of `haz-22` (one less than `haz-21`: no row for Allen–Hayes itself), 31 each on rs1, rs28 and rs80; the queues started on all three, no error; the fetch runs. Tests on `if-12` before the sending: 32 passed, 1 skipped (`logs/final3/pytest_if12.log`).
- Machines at 21:35 (read only, `logs/final3/who.py`): rs1 64 cores busy under Pablo's account (his other runs and our `tree_if`), another user at 2; rs28 107 cores under Pablo's account, nobody else; rs80 idle. His other runs on rs1 and rs28 are still there after the stops.
- Pablo, 13 Dec: "Ten mucho cuidado en RS28 de matar procesos que no sean míos. También sería bueno antes de mandar procesos revisar si alguien más está ocupando la máquina." From now: list first, stop by explicit id; look at the machines and report before any sending.

### Check asked by Pablo, 13 Dec, 22:08: is the hazard right when the families run apart and are put together afterwards?
Pablo: "¿No es eso lo que está inflando nuestro hazard? ... Busca la información, busca la matemática." Trial, not used by the pipeline: `trials/joint_check/` (`build.py`, `build_separate.py`, `compare2.py`, `compare2.csv`); run on pansito, nothing on the servers.
- **The mathematics** (`hazard/combine.py`): in one realization the families are independent sources, so PoE_total = 1 − Π (1 − PoE_family), which is adding rates; OpenQuake does the same inside one job. The families share no branch (source branches per family, ground-motion branches per tectonic region), so the mean of the product is the product of the means and the total mean is 1 − Π (1 − mean PoE_family): exact, no approximation. Quantiles are taken over every combination of one realization per family.
- **The direct test:** ONE OpenQuake job with the three families together (interface with Allen–Hayes, in-slab and crustal reference paths of the frozen model, the model's ground-motion set per region: 3 × 2 × 4 = 24 realizations) at Huasco coast, Santiago centro and Pucón, against the same three families as three jobs at the same sites, put together by `combine.py`.

  | | three jobs combined against one job |
  |---|---|
  | mean curves, 384 points with PoE > 1e-7 | −6 × 10⁻⁶ to +8 × 10⁻⁶ (relative) |
  | mean ground motion, PGA, SA(0.2), SA(1.0) at 475 and 2475 yr, three sites | −0.0001 to +0.00015 % |
  | the five quantiles | within 0.0005 % |
  | each family alone at 3 sites against its 25-site job of `haz-18` | interface 0.0001 %, in-slab 0.01 %, crustal 0.0000 % |

- **A first try was wrong, by the test job, not by the method:** it gave the one job up to 0.9 % lower at Pucón. Cause: its `minimum_magnitude` named the interface and the in-slab (5.5) and not the crust; OpenQuake then gives the region left out the largest of the others (it read `default: 5.5`), so the crustal sources lost Mw 5.0–5.5. With the crust named (5.0) the numbers are those of the table. Our family jobs name their own region, so they are not touched by this.
- **What the test does not cover:** it is on one source path per family, at three sites. Inside a family the branches are weighted by OpenQuake itself in that family's job; the crustal tree in two jobs is a mixture by its shares (a test rebuilds the weights; `HAZARD.md` gives the ratio 1.00000 against the path run alone). The grid's quantiles are by 10 000 draws (noise ≤ 3.7 %, quantiles only; the mean is exact).
- Proposed learning: in a job with several tectonic regions, name every region in `minimum_magnitude`; a region left out gets the largest value of the others.

### `haz-22` is in: the report of step 3 (14 Dec, 00:30). The chain stands at the stop; nothing of step 4 has started

#### Done
- `haz-22`, the 25 sites of the final model (`if-12`, `is-09`, `cr-26`, the model's ground-motion sets): 93 jobs, 31 each on rs1, rs28 and rs80, 13 Dec 21:38 to 23:58, no error. Fetched, tables, figures, curves and verdicts written; the chain ended by itself after the 25 sites at 00:05:42 (`logs/final3/chain.log`: "third start: chain at the stop after the 25 sites"). Tag `final-2026-12e`.
- Numbers below are from `logs/final3/report3.py`, `report3b.py`, `report3c.py`, `report3d.py` (logs beside them) and one trial (`trials/final_trace/`, trial, not used).

#### The tornado at PGA 475 yr and its verdicts (`tables/verdicts.csv`, `figs/tornado/`, `figs/tornado_matrix.png`)
Largest change of the total over the 25 sites, per level (the two comparison sets of ground-motion models left out):

| family | level | PGA 475 | PGA 2475 | SA(0.2) 475 | SA(1.0) 475 | verdict at PGA 475 (10 % rule) | in the tree |
|---|---|---|---|---|---|---|---|
| crustal | with or without faults | 93.9 | 85.4 | 94.2 | 94.1 | branch | fixed (the question of the paper) |
| crustal | single faults at a coupling | 73.0 | 52.2 | 74.8 | 75.4 | branch | fixed |
| crustal | fault database, single-fault | 40.8 | 26.8 | 47.0 | 57.3 | branch | fixed |
| crustal | fault linkage | 39.9 | 34.7 | 44.2 | 60.0 | branch | fixed |
| in-slab | ground-motion models of the set | 22.2 | 25.1 | 21.2 | 6.5 | branch | branch |
| in-slab | rate convention (declustering) | 21.7 | 19.6 | 23.1 | 19.7 | branch | fixed |
| interface | geometry (six master units) | 21.0 | 21.9 | 22.6 | 25.3 | branch | fixed |
| interface | rate convention (declustering) | 20.5 | 20.5 | 21.2 | 27.5 | branch | fixed |
| in-slab | spatial pattern | 20.2 | 17.1 | 20.7 | 14.7 | branch | fixed |
| **interface** | **rupture scaling** | **19.9** | **18.1** | **22.5** | **22.5** | **branch** | **fixed (item 26)** |
| crustal | single-fault Mmax pad | 18.4 | 12.9 | 19.1 | 21.2 | branch | fixed |
| interface | (a, b) uncertainty | 16.6 | 12.9 | 17.9 | 19.2 | branch | fixed |
| crustal | scaling law of the linked ruptures | 16.2 | 10.9 | 16.6 | 18.9 | branch | branch |
| crustal | ground-motion models of the set | 16.0 | 17.1 | 8.2 | 12.2 | branch | branch |
| interface | (a, b) | 15.4 | 12.3 | 16.6 | 18.0 | branch | branch |
| crustal | inversion without the implied coupling | 14.6 | 18.8 | 15.7 | 23.5 | branch | fixed |
| crustal | moment partition of the linked ruptures | 13.5 | 8.6 | 14.6 | 15.1 | branch | branch |
| interface | ground-motion models of the set | 12.0 | 20.6 | 16.4 | 21.1 | branch | branch |
| crustal | aseismic coefficient | 11.7 | 8.1 | 12.2 | 13.8 | branch | branch |
| in-slab | (a, b) percentile | 10.5 | 9.7 | 10.3 | 8.2 | branch | branch |
| crustal | spatial pattern | 9.7 | 13.8 | 8.8 | 3.0 | fixed | fixed |
| in-slab | depth of the in-slab sources (from 50 km) | 9.6 | 5.6 | 8.1 | 4.6 | fixed | fixed |
| crustal | max. jump distance | 9.1 | 6.0 | 9.6 | 10.4 | fixed | fixed |
| crustal | multi-fault thickness | 7.0 | 6.3 | 7.3 | 10.4 | fixed | fixed |
| interface | rate model | 6.1 | 7.2 | 6.5 | 8.6 | fixed | branch (Pablo's choice) |
| all others (23 levels) | | ≤ 4.8 | ≤ 5.8 | ≤ 5.6 | ≤ 6.2 | fixed | fixed |

- Against `haz-18` two verdicts change, both from "branch" to "fixed", both just across the 10 % line: the crustal spatial pattern (10.4 → 9.7 %) and the max. jump distance (10.6 → 9.1 %). The rest read the same.
- **Rupture scaling of the interface, the new rows against Allen–Hayes (the tree):**

  | row | interface, PGA 475 | total, PGA 475 | total, PGA 2475 | total, SA(0.2) 475 | total, SA(1.0) 475 |
  |---|---|---|---|---|---|
  | Strasser 2010 | +4.2 to +11.0 % (median +8.4) | +0.4 to +7.2 % (median +4.7; Concepción +7.2, Huasco coast +6.3) | up to +7.6 % | up to +8.5 % | up to +9.3 % |
  | Thingbaijam 2017 | +18.5 to +29.6 % (median +23.3) | +1.0 to +19.9 % (median +12.2; Concepción +19.9, Valdivia +17.8) | up to +18.1 % | up to +22.5 % | up to +22.5 % |

  (Punta Arenas and Puerto Williams left out of the interface ranges: their interface is 0.014 and 0.002 g.) By the 10 % rule the level asks for a branch, through Thingbaijam (14 sites at 10 % or more); Strasser alone stays under 10 % at every site at PGA. The tree has Allen–Hayes alone by item 26, so `verdicts.csv` reads "no" in "agrees" for this level: that is the decision, not an error.
- **Three hypocentre depths in the crust (row `depth3`) against one depth per class:** crustal −7.7 to +2.2 % (median −6.1 %) at PGA 475 yr; total −0.4 to +2.1 % (median +0.02 %; Puerto Aysén +2.1, Hornopirén +0.7, Punta Arenas +0.6, every other site within ±0.4). PGA 2475: total 0.0 to +2.2 %; SA(0.2): −0.1 to +1.0 %; SA(1.0): 0.0 to +1.7 %. Verdict "fixed". By Pablo's rule of item 13 ("If change is little, just use 1 depth") one depth stays.
- **The interface lists ended at Mw 9.5 (job `mmax_if`, `tables/mmax.csv`):** interface −0.9 to −3.9 % (median −2.7 %) and total −0.1 to −2.2 % (median −1.6 %; Concepción −2.2, Copiapó −2.1, Chañaral −2.1, Antofagasta −2.0, Talca −2.0) at PGA 475 yr; total down to −2.9 % at PGA 2475, −2.3 % at SA(0.2), −3.3 % at SA(1.0). The ruptures of Mw 9.5 to 9.7 carry about 2 % of the total on the coast.

#### `haz-22` against `haz-18`, mean, PGA 475 yr (the model's sets)

| site | total % | interface % | in-slab % | crustal % | total g |
|---|---|---|---|---|---|
| Arica | −1.3 | −4.1 | 0.0 | +33.9 | 0.677 |
| Iquique | −1.7 | −3.1 | 0.0 | +6.6 | 0.943 |
| Calama | −0.3 | −3.0 | 0.0 | +59.5 | 0.939 |
| Mejillones | −2.7 | −3.8 | −0.3 | +4.5 | 1.178 |
| Antofagasta | −3.1 | −4.2 | +0.2 | +14.3 | 1.041 |
| Chañaral | −3.7 | −5.3 | −0.2 | +44.3 | 1.028 |
| Copiapó | −3.5 | −5.9 | −0.1 | +62.2 | 0.731 |
| Huasco coast | −3.9 | −6.5 | −0.2 | +24.7 | 1.480 |
| La Serena | −2.4 | −6.6 | −0.1 | +38.6 | 1.235 |
| Ovalle | −3.0 | −6.6 | −0.1 | +70.1 | 0.962 |
| Fray Jorge coast | −3.7 | −6.2 | −0.3 | +36.0 | 1.399 |
| Fray Jorge 24 km E | −3.4 | −6.3 | −0.1 | +54.7 | 1.193 |
| Los Vilos | −3.5 | −6.4 | −0.1 | +42.1 | 1.158 |
| Valparaíso | −3.8 | −6.3 | −0.1 | +1.4 | 1.117 |
| Santiago centro | −2.0 | −6.5 | 0.0 | +19.4 | 0.659 |
| Santiago Peñalolén | −1.8 | −6.4 | 0.0 | +13.7 | 0.650 |
| Talca | −2.9 | −5.8 | 0.0 | +45.8 | 0.637 |
| Concepción | −4.2 | −5.0 | −2.9 | +33.3 | 0.884 |
| Pucón | −0.9 | −3.8 | −4.4 | +2.8 | 0.369 |
| Valdivia | −2.9 | −3.9 | −5.6 | +55.9 | 0.619 |
| Puerto Montt | −2.9 | −4.6 | −5.8 | +18.2 | 0.433 |
| Hornopirén | +2.5 | −4.7 | −6.5 | +9.7 | 0.481 |
| Puerto Aysén | +0.4 | +0.6 | −11.8 | +1.0 | 0.371 |
| Punta Arenas | +20.4 | +48.7 | – | +19.7 | 0.059 |
| Puerto Williams | +2.2 | +51.6 | – | +2.2 | 0.098 |

Total over the 25 sites (min / median / max): PGA 475 −4.2 / −2.9 / +20.4 %; PGA 2475 −4.7 / −3.2 / +20.0 %; SA(0.2) 475 −4.8 / −3.2 / +18.0 %; SA(1.0) 475 −5.8 / −3.9 / +19.4 %. Without Punta Arenas the largest rise of the total is +2.5 % (Hornopirén, PGA 475) and +4.1 % (Puerto Williams, PGA 2475).

#### Every change above 1 % at a site, traced to an item of the list
**Interface, −3.0 to −6.6 % at the 22 sites from Arica to Hornopirén: item 26 (Allen–Hayes alone).**
- `haz-18` held its own row for it: Allen–Hayes against the 0.5 / 0.5 reference, −2.1 to −5.4 % on the interface at these sites (Huasco coast −5.3, Santiago centro −5.1, Concepción −4.2, Arica −3.0).
- The reference rows of the two runs (both from Mw 5.5) differ by −1.7 to −5.1 % (Huasco coast −5.0, Santiago centro −4.8, Concepción −3.9, Arica −2.7): the Allen–Hayes row plus about +0.3 % at every site. The +0.3 % is the rest of the list on the interface (convergence 6.7 cm/yr, item 12; catalogue, item 4); the interface fit moved by +0.1 % in N(≥ 5) and +0.4 % in N(≥ 7) (`stats-23` against `stats-18`).
- The tree falls 1.0 to 1.9 points more than its reference row (it stood 5.7 % above the reference at Huasco coast in `haz-18`, 4.0 % now). The rows that move the large magnitudes all shrank with Allen–Hayes: moment-constrained against seismic +7.1 % now, +10.0 % in `haz-18` (Huasco coast, interface); coupling ±2.8 against ±3.8 %; Mmax pad ±2 against ±3.5 %. My reading, not a separate run: with the smaller ruptures of Allen–Hayes a change in the rate of the great earthquakes moves the hazard less, so the tree's second branch adds less. It is the same item.
- **Outside the range of the 3 Dec trial.** The trial (`trials/interface_bridge/tree_scaling.csv`, interface, PGA 475 yr, coast) gave −0.7 to −3.8 % for Allen–Hayes alone against 0.5 / 0.5. Here the interface falls by −3.0 to −6.6 % (Huasco coast −6.5 against −3.8 in the trial, Arica −4.1 against −0.7, Concepción −5.0 against −2.4): about 1.7 times the trial at Huasco and more in the north. The trial was on the model of 3 Dec; the Allen–Hayes row of `haz-18` (the frozen model) already read −5.3 % at Huasco coast. On the total these 22 sites change by −4.2 % (Concepción) to +2.5 % (Hornopirén), which holds the in-slab and crustal changes too; the scaling alone, by `haz-18`'s own Allen–Hayes row, is −0.2 % (Calama) to −3.5 % (Concepción) of the total. [Corrected on 14 Dec: this line read "−1.3 to −4.2 %", which does not match the table above.]
- Puerto Aysén +0.6 %, Punta Arenas +48.7 % (0.014 g), Puerto Williams +51.6 % (0.002 g): items 6 and 17, the Antarctic plane rebuilt and its coupling from five events since 1960 (two since 1964 before; `if-12/run.yaml` against `if-10`). No effect on the total there but through Punta Arenas' 0.014 g.

**In-slab, −2.9 to −11.8 % at six southern sites, 0.0 ± 0.3 % at the other 17: item 9 (the tree from Mw 5.5).**
- In `haz-18` the in-slab tree had no magnitude floor in its job (its sources start at Mw 5.0) and its rows started at 5.5; now both start at 5.5.
- The reference rows of the two runs, both from 5.5, agree within 0.1 % at the six sites. In `haz-18` the tree stood above its reference by 3.6 % (Concepción), 5.0 (Pucón), 6.3 (Valdivia), 6.5 (Puerto Montt), 7.3 (Hornopirén) and 13.9 % (Puerto Aysén); now by 0.4 to 0.6 %. The difference is the change in the table.
- It shows only where the in-slab hazard is low (0.02 to 0.3 g) and at 475 yr: at 2475 yr the six sites change by −0.0 to −0.4 % (Puerto Aysén −2.1 %). Total effect: part of Concepción's −4.2 % and Puerto Montt's −2.9 %.
- The in-slab fits did not move (N(≥ 5) +0.1 %, intermediate and Jujuy 0.0 %).

**Crustal, +1 to +70 % (median +25 %); in the total it shows at Hornopirén (+2.5 %), where the crust leads (Punta Arenas is item 8, below): items 20 (kernel n = 3) and 21 (one hypocentre depth per class in place of 10 km).**
- Not the rates: the class fits of `cr-26` and `cr-25` are the same to four digits (forearc, arc, backarc, Patagonia), the fault rates near the cities are the same, and the smoothed background rate near the cities is 0.79 to 1.12 of `cr-25`'s (`cr-2x/tables/cities.csv`).
- The rise is largest where the crust is background only (Ovalle +70, Copiapó +62, Calama +60, Valdivia +56, Fray Jorge 24 km E +55 %) and smallest where faults carry the crust (Puerto Aysén +1.0, Valparaíso +1.4, Pucón +2.8, Mejillones +4.5 %).
- **Trial that splits the two items** (`trials/final_trace/depth.py`, `depth.log`; trial, not used; hazardlib on this machine, the background file of the reference path alone, the four crustal models at 1/4, PGA 475 yr): the file of `cr-25`, the file of `cr-26` with every hypocentre put back to 10 km, and the file of `cr-26` as built.

  | site | `cr-25` (g) | `cr-26` at 10 km (g) | `cr-26` (g) | kernel n = 3, buffers and catalogue | depth 10 km → class depth | both | crustal in `haz-22` against `haz-18` |
  |---|---|---|---|---|---|---|---|
  | Calama | 0.060 | 0.070 | 0.099 | +17 % | +41 % | +66 % | +59.5 % |
  | Copiapó | 0.080 | 0.095 | 0.129 | +20 % | +35 % | +62 % | +62.2 % |
  | Ovalle | 0.139 | 0.201 | 0.236 | +45 % | +17 % | +70 % | +70.1 % |
  | Santiago centro | 0.104 | 0.113 | 0.135 | +8 % | +20 % | +29 % | +19.4 % (with its faults) |

  The trial rebuilds the change of the run at the three sites with no fault near them (Calama differs by 6 points: the trial has no point-source approximation at distance, the jobs have).
- **Item 21 raises the background, it does not lower it.** The reference depth went from 10 km to 19.7 km (forearc), 12.3 (arc), 20.6 (backarc) and 16.2 (Patagonia). At a site tens of km from the sources the distance hardly changes; the ground-motion models themselves give more motion for a deeper rupture. That is my reading of the result (the four NGA-West2 models carry a depth term; I have not read in the papers how large each is): the trial measures the sum, +17 to +41 % at these four sites. The row `depth3` agrees with it: mixing 10, 19.7 and 26 km lowers the forearc by 6 to 7 % against 19.7 km alone, because the shallow third loses more than the deep third gains.
- **Item 20** (n = 3) concentrates the rate nearer the past events (median bandwidth forearc 44 → 32 km, arc 89 → 47 km): +8 to +45 % at the four sites, Ovalle the most.
- **The Liquiñe–Ofqui sites, not split further:** Hornopirén +9.7 % (reference row +4.1 %), Puerto Montt +18.2 % (background), Pucón +2.8 %, Puerto Aysén +1.0 %. Besides items 20 and 21 the list changes the region itself (item 22: the region cut whole, limit 37.8° S; item 11: the SHERIFS seed). At Hornopirén the tree stands 13.2 % under its reference row, 17.6 % in `haz-18`: the inversion half came 4 points closer to the SHERIFS half. I did not run a trial that separates items 11, 20, 21 and 22 there.
- **Punta Arenas, crustal +18 % on the reference path (0.0507 → 0.0599 g), total +20.4 %: the faults, item 8 (Magallanes–Fagnano rake 0° on the two Chilean sections, −45° before).** The row without faults is the same in the two runs (0.0371 and 0.0369 g, `tornado.csv`, row `no_faults`), so the background did not move there; the fault rates near the southern sites are the same within 2 % (`cities.csv`); the planes and the slip rate were kept. What is left is the rake, which the ground-motion models read as style of faulting (by elimination, no separate run; item 11, the SHERIFS seed, is in it too). The spread between the four crustal ground-motion models at Punta Arenas grew with it (Campbell–Bozorgnia alone +3 → +16 % of the total, Chiou–Youngs +1 → −9 %).
- Puerto Williams +2.2 % (0.1018 → 0.1039 g): the site moved (item 6) and the same rake; not split. Without faults 0.005 g in both runs.
- The second trial (`trials/final_trace/depth2.py`) did not give the fault part: plain hazardlib cannot run the multi-fault source outside the engine. The tables above answer it; the trial is left unfinished.

**The tornado row by row against `haz-18`** (`logs/final3/tornado_diff.py`, `.log`; PGA 475 yr, effect on the total). Rows gone: Allen–Hayes (now the tree). New: three depths. North of Punta Arenas no row moved by more than 4 points: Strasser +3.5 → +7.2 % and Thingbaijam +15.9 → +19.9 % at Concepción (now against Allen–Hayes alone); six master units −6.8 → −2.8 % at Chañaral (interface +5 → +12 % at Santiago centro; the units' rates are the same within 0.5 %, so it is the scaling change, by elimination); moment-constrained +8.0 → +5.3 % at Valdivia; the inversion rows at Hornopirén 2 to 4 points smaller. At Punta Arenas: CSN fault database +62.5 → +40.8 %, without faults −24.8 → −34.2 %, the ground-motion rows as above.

#### Found on the way, outside my part (reported, not touched)
- **The completeness change of items 19 and 19b did not move the fits as its trial said.** The trial on `cat-35` (REVIEW_STATS, 13 Dec) gave the margin's Mw 5.0 step in 1975 in place of 1990, and with it margin N(≥ 7) +4.9 %, forearc +11 %, backarc −14 %, Patagonia +11 %. In the final run (`stats-23`, catalogue `cat-41`) the step is still 1990 and the fits are those of `stats-18`: interface N(≥ 7) +0.4 %, in-slab −0.2 to 0.0 %, the four crustal classes 0.0 %; only the 37–32° S segment changed its steps (5.0 from 1964; N(≥ 7) +16 %, a tornado unit, not in the tree). The code does average five cutoffs (`stats/table.py`, `mc_bstab`; committed in `c49454f`) and the table below Mw 5 changed (the margin gained steps at 4.1, 4.6 and 4.7). On the final catalogue five windows that end between 1989.2 and 1990.5 give Mc 5.1 (`stats-23/mc_series.csv`), so the 1990 step is what the rule measures there. Why the trial's catalogue gave 1975 and the final one does not, I have not found: the catalogues differ by item 4. For REV_STATS to confirm.

#### How long step 4 takes (as the chain has it: one after the other)
| part | run | machine | earlier runs | expected |
|---|---|---|---|---|
| grid, 48 jobs, and its tables and maps | `haz-23` | rs28 | 8.4 h (`haz-09`), 13.7 h (`haz-16`, machine shared) | 9 to 14 h, plus about 1 h of tables |
| grid without faults, 1 job, beside the grid | `haz-24` | rs80 | 1.3 h (`haz-10`) | 1.5 h |
| disaggregation, 585 jobs, after the grid | `haz-25` | rs80 (two shares), rs1, rs28 | 13.9 h (`haz-15`); rs80 did a third in under 5 h | 9 to 14 h |

Together about 20 to 29 hours from the start: sent at 01:00 on 14 Dec, the grid is in between 11:00 and 16:00 and the disaggregation between 21:00 on 14 Dec and 06:00 on 15 Dec. rs1 and rs28 carry Pablo's other runs (load 60 to 70 of 128 and 115 to 130 of 192 at 23:54); rs80 was idle. The VPN has to be up when each part is sent and fetched; the jobs go on without it.

Before the start: this file and `src/psha9/hazard/figs.py` are changed since the tag `final-2026-12e`, so the start check refuses until a commit and a new tag; and I look at who uses the three machines and say it before anything is sent.

#### Outputs (run ids, paths)
- `runs/hazard/haz-22/` (tables `hazard.csv`, `tornado.csv`, `verdicts.csv`, `mmax.csv`, `shares.csv`, `single.csv`, `spread.csv`, `csn.csv`; figures `figs/`).
- `logs/final3/report3.py`, `report3b.py`, `report3c.py`, `report3d.py` and their logs, `report3e.log`: the numbers of this report.
- `trials/final_trace/depth.py`, `depth.log`, `depth2.py`, `depth2.log`, `cr26_at10.xml`: trial, not used.
- Not used: `if-11`, `haz-21` (stopped, nothing fetched), `haz-20` (stopped, 488 of 585 fetched, no table).

#### Figures to look at
- `runs/hazard/haz-22/figs/tornado/<site>.png` (25) and `figs/tornado_matrix.png`; compare with `runs/hazard/haz-18/figs/tornado/`: the interface scaling level now has Allen–Hayes at 0, Strasser and Thingbaijam above it.
- `runs/hazard/haz-22/figs/tornado_full/<site>.png`: every level, with "hypocentre depth" in the crust.

#### Decisions with Pablo (in his words)
- 14 Dec, on the in-slab ground-motion set chosen on Mw ≥ 6.5 (10 events) with Mw ≥ 6.0 (36 events) as the check: "Ok, déjalo como está." Nothing changes; in `gmm-07` the two subsets give the same two models (Parker 2020 and Zhao 2016).
- 14 Dec, on the axis label "source bottom, under moment-constrained (rule H), χ 0.8": "Cámbiala la etiqueta, no sé, pero hazla corta. ... regla H yo me la he preguntado 10 veces. ... No tengo idea qué significa." Done, below.

#### Defaults taken
- Two axis labels of the tornado figures renamed, in the drawing only (`hazard/figs.py`: `AX`, `name()`, three lines that write tick labels): "rule H upper end" → "characteristic Mw upper end"; "source bottom, under moment-constrained (rule H), χ 0.8" → "source bottom, moment-constrained". The tables keep their level names (`tornado.csv`, `verdicts.csv`, `figs/tornado_matrix.csv`), so nothing that reads by label changes. The figures of `haz-22` were drawn again with it at 00:22 (`logs/final3/figs_relabel.log`): this rewrote the figure files of a finished run, no table. `tests/test_hazard.py`: 18 passed, 1 skipped.
- The step-3 numbers at SA and 2475 yr are given as ranges; the per-site tables are in the logs named above.

#### Questions for Pablo
1. **The hypocentre depth of the crustal background (item 21) raises the crustal background by 17 to 41 % against the 10 km of the frozen model** (trial above), where the question put to the tornado was only one depth against three (−0.4 to +2.1 % of the total, "little"). The total moves little because the crust is a small part at those sites (Calama −0.3 %, Ovalle −3.0 % with the interface's fall in it). Recommendation: keep the class depths (they come from the events with the best depths, as decided) and state in the paper that the crustal ground-motion models give more motion for deeper ruptures, with the numbers of the trial.
2. **Does the night run wait for REV_STATS to confirm the completeness result** (above)? Recommendation: no. The fits of the final run are the frozen model's within 0.4 %, the code holds the rule as decided, and the 1990 step rests on five windows; the trial's 1975 is what needs explaining, not the run.

#### Requests for other sessions
- REV_STATS: confirm that the margin's Mw 5.0 step at 1990 on `cat-41` is right with five cutoffs (the trial on `cat-35` gave 1975), and correct the numbers of items 19 and 19b in the notes: the final fits did not move.
- Orchestrator: DECISIONS item 26 gives the trial's −0.7 to −3.8 %; the final run gives −3.0 to −6.6 % on the interface (on the total −4.2 to +2.5 % with the other changes in it; the scaling alone −0.2 to −3.5 %; corrected 14 Dec). `docs/methods/INTERFACE.md` and `HAZARD.md` still carry the frozen model's numbers and "rule H" in their text.
- REV_CR: the crustal background rose by 17 to 41 % through the hypocentre depth alone (trial); `CRUSTAL.md` should say so where it gives the depths.

#### Learnings (proposed lines)
- A tree and its rows must start at the same magnitude: in `haz-18` the in-slab tree ran from Mw 5.0 and its rows from 5.5, and the tree stood up to 14 % above its own reference row at the low-hazard sites.
- A deeper hypocentre does not lower the crustal hazard at a distance: the ground-motion models' depth terms outweigh the longer path (10 → 20 km: +17 to +41 % at four inland sites).
- A trial on an earlier catalogue is not the final number: both the scaling change (−3.8 % expected, −6.5 % found at Huasco coast) and the completeness step (1975 expected, 1990 found) came out different.
- Figure labels are text for Pablo too: no code name on an axis.

#### Left to do
- Step 4 after Pablo's word: commit and tag first (this file, `hazard/figs.py`), look at the machines, then `python -m psha9.pipeline --from haz_nofaults_start`.
- After the run: `INTERFACE.md` (the ten places listed above in this report), `HAZARD.md`, `GROUND_MOTION.md` to the final runs; `gmm-07` has no tag line and its rule keeps Kuehn 2020 too (decided: the three models stay).

### 14 Dec, 01:40: single faults back in the crustal tree (Pablo); prepared, nothing built or sent

#### Decisions with Pablo (in his words)
- On Pucón's crustal hazard (0.26 g; 0.54 g total in psha_chile7, 0.47 to 0.50 g in psha_chile8, 0.37 g now) and on the single-fault system being a tornado row only since 29 Nov: "Yeah, bring it back. Bring the single faults back. We're not... I mean, we're not sure on either model as well." It reverses decision 8 of 29 Nov (D-CR-11, the multi-fault system alone). For DECISIONS, by the orchestrator: a new item of "One final run".

#### Done (code and config, with tests; no model run)
- `config/model.yaml`, crustal tree: `system: options: [mf, seg]` (was `[mf]`), equal weights by the builder, 0.5 / 0.5.
- `src/psha9/crustal/build.py`, the tree block (REV_CR's file; 3 edits): with `seg` among the options the tree gets the paths of the row `segmented` as they stand (database A, psi 0.8, fault pad 0, the six single-fault MFD shapes, the background cut by the single-fault buffers), each a sixth of a half, and a branch set "single-fault MFD shape" that applies to `seg`. The multi-fault paths are unchanged at half their weight. The row `segmented` stays in the tornado, measured against the reference as before.
- Hazard side: no code change. The single-fault paths have no sections file, so they form a third job of the crustal tree (`tree_cr`, share 0.5, beside `tree_cr_A_t15` 0.25 and `tree_cr_A_t15_u3` 0.25); the family is the mixture by the shares, as for the two halves until now.
- Tests: `tests/test_crustal.py::test_run_tree_holds_the_two_fault_systems_at_a_half_each` (new); `tests/test_hazard.py::test_parts_rebuild_the_tree` now expects three parts. `tests/test_crustal.py`: 35 passed, 3 skipped (the ones that read the new run). `tests/test_hazard.py`, `test_pipeline.py`: 17 passed, 5 failed, all on files of `cr-27`, not built yet.
- The new tree block emulated on the manifests of `cr-26` (scratch script, nothing written): 18 paths, 0.5 and 0.5, every check of `build.check` holds, three jobs with shares 0.25 / 0.25 / 0.5.
- Run ids: `cr-27`; `haz-23` (25 sites), `haz-24` (grid), `haz-25` (grid without faults), `haz-26` (disaggregation). `--dry --from crustal`: every id free but `gmm-07`, which stays (the start goes crustal, tests, then `--from haz_sites`: `logs/final3/start4.sh`).

#### Preview from the jobs of `haz-22` (`logs/final3/seg_preview.py`, `.csv`; not a run)
The crustal tree as 0.5 of today's tree and 0.5 of the row `segmented`, mixed in probability, and the total with it (mean, the model's sets):

| site | crust now | single faults alone | crust with both | total now | total with both | change of the total, 475 yr | at 2475 yr |
|---|---|---|---|---|---|---|---|
| Pucón | 0.256 g | 0.443 g | 0.374 g | 0.369 g | 0.444 g | +20.5 % | +11.4 % |
| Hornopirén | 0.404 | 0.669 | 0.563 | 0.481 | 0.610 | +26.8 % | +18.3 % |
| Puerto Aysén | 0.363 | 0.556 | 0.470 | 0.371 | 0.475 | +27.9 % | +26.1 % |
| Punta Arenas | 0.058 | 0.061 | 0.060 | 0.059 | 0.061 | +2.9 % | +1.8 % |
| Puerto Williams | 0.098 | 0.095 | 0.096 | 0.098 | 0.096 | −1.6 % | −0.9 % |
| Puerto Montt | 0.150 | 0.161 | 0.156 | 0.433 | 0.433 | 0.0 % | 0.0 % |
| the other 19 sites | | | | | | 0.0 % | 0.0 % |

Only the sites of the two linked systems move: elsewhere the faults are single faults in both halves.

#### Defaults taken
- Weights 0.5 / 0.5, as the config says the tree had before `cr-18`.
- The single-fault half is the row `segmented` as it stands: the aseismic coefficient at 0.8 only, not 0.6 / 0.8 / 1.0 as under SHERIFS. A single-fault MFD is linear in the coefficient and 0.8 is the mean of the three, so the mean hazard is the same; the fractiles of the single-fault half are narrower than with three values.
- The six MFD shapes are six paths (the row's branches), not one averaged MFD.
- All 25-site jobs run again in `haz-23` (the interface and in-slab jobs are the same as in `haz-22`), as after item 26: one run under one tag.

#### Questions for Pablo
3. Stated, not a question: the single-fault system still fails the count test in the Liquiñe–Ofqui region (p 1e-5, more Mw ≥ 6 events than the catalogue); with it at 0.5 the tree carries that as one of two hypotheses. The paper has to say so.

#### Requests for other sessions
- Orchestrator: the new item in DECISIONS; `docs/methods/CRUSTAL.md`, `HAZARD.md` and MODEL (the tree, 12 → 18 crustal paths; three crustal jobs per site run, 36 on the grid).
- REV_CR: read the three edits in `crustal/build.py`.

#### Left to do
- Commit and tag (changed since `final-2026-12e`: `config/model.yaml`, `crustal.yaml`, `hazard.yaml`, `hazard_grid.yaml`, `hazard_nofaults.yaml`, `hazard_disagg.yaml`, `src/psha9/crustal/build.py`, `src/psha9/hazard/figs.py`, `tests/test_crustal.py`, `tests/test_hazard.py`, this file), then `bash logs/final3/start4.sh`: the crust about 36 min, the 25 sites about 2.5 h.

### 14 Dec, 01:20: the crustal tree stays as in `haz-22` (Pablo); the single-fault preparation undone and kept on file; step 4 next

#### Decisions with Pablo (in his words)
- "Keep the crustal tree as in haz-22 (multi-fault only); undo the 14 Dec 01:40 preparation for the single faults, but keep it on file so it can be applied later. Give me the commit and tag commands, then start step 4 (--from haz_nofaults_start)." So decision 8 of 29 Nov stands for the final run; the section above ("single faults back in the crustal tree") is a preparation that was not applied: its "Done" and "Left to do" are void, its preview stands as a preview.
- My reading, not his words: with the crust "as in haz-22" the hypocentre depths per class stay as built (`cr-26`); he did not answer the depth question separately. The heading of the section above says 01:40; by the clock it was written about 01:05.

#### Done
- Undone, by reversing each edit (no git): `config/model.yaml` (`system: options: [mf]` and its comment), `src/psha9/crustal/build.py` (the three edits of the tree block), `tests/test_crustal.py` (the new test out), `tests/test_hazard.py` (two parts), the run ids (`cr-26`; `haz-22`, `haz-23` grid, `haz-24` grid without faults, `haz-25` disaggregation). Against the tag `final-2026-12e` only this file and `src/psha9/hazard/figs.py` (the two axis labels) differ (`git status`, `git diff --stat`).
- Kept on file, `trials/single_faults_tree/` (trial, not used): `seg_tree.patch` (model.yaml, build.py and the two tests; `git apply --check` passes on the present tree), `run_ids.patch` (the ids as they were set then; to be set again to the next free ones when applied), `start4.sh`, `seg_preview.py` and `.csv`. To apply later: `git apply psha_chile9/trials/single_faults_tree/seg_tree.patch` from the repository root, new run ids, tests, commit and tag, the crust again.
- Tests after the undo: `tests/test_hazard.py`, `test_pipeline.py`, `test_crustal.py`: 59 passed, 1 skipped (`logs/final3/pytest_undo.log`). `--dry --from haz_nofaults_start`: `haz-23`, `haz-24`, `haz-25` free, nothing missing.

#### Can a later change of the crust alone rerun only the crustal jobs? (Pablo's question)
- **25 sites and grid: yes, done before.** FINAL_02 did it: `haz-18` and `haz-19` ran their crustal jobs only and took the interface and in-slab jobs of `haz-14` and `haz-16` (`logs/final2/combine.py`, overlays `config/hazard_sites2*.yaml`, `hazard_grid2*.yaml`). A job is taken only if, built again, it has the hash of the old one (job.ini, the two trees, the sites): 24 of 24 on the grid then. On the grid that is the 24 crustal chunks (36 with the single-fault half), about 2 machine-hours in `haz-19`, against 48 jobs and 9 to 14 h for the whole grid.
- **Disaggregation: the crustal jobs, yes; the interface and in-slab jobs only at the sites whose total does not change.** Each disaggregation job runs at the total ground motion of its site, and that number is in the job and in its hash. Where the crust moves the total (with the single faults: Pucón, Hornopirén, Puerto Aysén, Punta Arenas, Puerto Williams in the preview) every family's job of the site is a new job. Elsewhere the hash rule would take the old ones only if the totals come out the same to the digit; the preview shows 0.000 % at 19 sites, not the last digit. FINAL_02 ran the disaggregation again whole (`haz-20`), so the partial way is not tried.
- Both ways are outside the chain's one command: an overlay per run and the combine script, with the provenance in the hashes.

### 14 Dec, 02:13: step 4 started (Pablo's word); commit `ff57a3b`, tag `final-2026-12f`
- Pablo, 14 Dec: "puedes correr tú los comandos de git, commit y push." Commit `ff57a3b` (this file and `src/psha9/hazard/figs.py`) and tag `final-2026-12f` made by REV_HAZ. The push of the branch was refused by the session's permissions; not pushed (the command is `git -C /data/PyCharmProjects/psha_chile push origin psha9`).
- Machines looked at before sending (01:17, `logs/final3/who.py`): rs80 idle; rs1 load 62 of 128 (Pablo's account 54 cores, his vega runs; rsguest 2); rs28 load 87 of 192 (Pablo's account, his vega runs). No psha9 queue or job anywhere.
- `logs/final3/start5.sh` → `python -m psha9.pipeline --from haz_nofaults_start`, detached, started 02:12:44 by the watcher `logs/final3/arm5.sh` once HEAD was tagged and clean. Progress: `logs/final3/chain.log` (a line "step 4: chain finished" or "step 4: stopped at an error"), `logs/final3/pipeline.log`, the step logs in `logs/final/`.
- 02:12:49: the grid without faults `haz-24` sent to rs80 (step 17). The grid `haz-23` (rs28) is being built and sent; the disaggregation `haz-25` follows the grid's tables.
- 02:13:34: the grid `haz-23`, 48 jobs, pushed to rs28 and its queue started, no error (`logs/final/18_haz_grid.log`); the local chain waits for it. A background watcher of this session ends at the line "step 4: ..." of `logs/final3/chain.log`.
