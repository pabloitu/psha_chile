# AUDIT_FINAL: the methods and the science of the final model, read against papers, code and the final run

Session file. Brief, then the report below it.

## Brief AUDIT_01 (orchestrator, 14 Dec, Pablo: "a long session in the night that takes as long as it takes, that does the full audit of the methodological and science things that we're doing")

A **new** Claude Code session on pansito, unattended overnight. Pablo is not there: never stop to ask; take the simplest reading, write it down, go on. Stop only for a real blocker, written at the top of the report. Permissions: in the first ten minutes, run one example of every kind of command you will need (Python on a script in your folder, OpenQuake, SHERIFS, a web search and a page fetch) so that any permission prompt comes while Pablo is still there; after that, where a command would ask for permission, use one that does not (the allowlist in `.claude/settings.local.json`), and if none does, skip that step and write it in the report.

**The model under audit:** the final run `haz-22` (25 sites) and the runs it reads (`runs/hazard/haz-22/run.yaml`, `logs/final3/chain.log`); the grid of step 4 is running tonight and is not part of the audit.

**What you may do** (Pablo, 14 Dec: "this research session should be allowed to read code, deploy code, and read results"): read all code, configs, notes and every run's results; write and run your own code (scripts, SHERIFS reruns, OpenQuake jobs) in `runs/audit/audit-01/`, importing from `src/psha9` but never changing it. Jobs run locally on pansito, one at a time, at most half its cores (the grid's fetch and the waterfall session also use it); write each job's estimated time in the log before it starts. A model change you think is needed is written as a proposal in the report, tested in your folder if you can, never applied.

**Do not touch:** `config/`, `data/`, `src/`, `tests/`, every `runs/` folder but your own, the running chain (`logs/final3/`, the grid and disaggregation runs), rs1, rs28, rs80 (no jobs on the servers tonight). No git. Web search and reading web pages are allowed (Pablo, 14 Dec: "whatever is necessary"); no file is downloaded or saved into `refs/` (a paper read only on the web is cited with its link and marked "read on the web, not in refs/"). Write only in `runs/audit/audit-01/` and in this file. Other sessions (waterfall in `runs/compare/csn-02/`, REV_HAZ) may be working: read, never write their files.

**Read first:** `CLAUDE.md`; `orchestration/DECISIONS.md` (the "One final run" block, items 1–26, and the validation blocks); every note in `docs/methods/`; `docs/methods/TRIED_AND_DROPPED.md` (only to know what was dropped); `orchestration/FINAL.md` (the reports of 13–14 Dec).

### Part 1. Methods against their papers and the code
For every method in `docs/methods/` (catalogue, magnitudes, classification, statistics, interface, in-slab, crustal and faults, ground motion, hazard):
1. The paper it cites, read in `refs/` at the page cited. Does the code (`src/psha9/...`) do what the paper says? Give the file and line, the paper and page, and the difference if any.
2. Every choice without a published reference: list it. Pablo's definition of "made up": "an unreferenced method (flag those I approved), or hidden calculation you made to please me". For each: who decided (DECISIONS item and Pablo's words, or "session default"), and whether a published reference exists for it (search `refs/`, the notes and the web).
3. Every parameter value in the code or config that a note does not explain (a number with no source): list it with its file and line.
4. Where a note and the code disagree, or a note and DECISIONS disagree: list it.

### Part 2. Numbers: every number in the notes against the final run
The model changed many times; notes quote numbers from older runs as if current. For every quantitative statement in `docs/methods/*.md` and in DECISIONS items 1–26 (hazard values, shares, tornado percentages, ratios to the CSN, rates, counts):
- the run it came from (if stated), the `haz-22` (or the final catalogue / stats / source runs) value, and one word: **holds** (within 5 % or the same direction and rank), **moved** (give both), **reversed**, or **cannot check**.
- Output: `runs/audit/audit-01/numbers.csv` (note, line, claim, old value, old run, new value, new run, verdict) and the reversed and moved ones in the report.
- Known examples to include: the in-slab shares at Santiago and Calama (66 % and 95 % before); the coast's controlling family with our GMMs and with the CSN's (`haz-22/tables/shares.csv`: interface 59–61 % at Huasco and Fray Jorge with ours, in-slab 60–69 % with the CSN's); the shallow in-slab's weight (−9 to −10 % of the total at Huasco and Fray Jorge when removed, `crop_from50`, against −17 to −20 % quoted from 3–4 Dec runs); the scaling change (−0.7 to −3.8 % expected, −3.0 to −6.6 % found).

### Part 3. Internal consistency of the final model
Check, with numbers from the final runs:
- every tree and its tornado rows start at the same magnitude (interface and in-slab 5.5, crust 5.0);
- branch weights add to 1 in every tree; the crustal mixture by shares;
- families add in rate space to the total of `hazard.csv` at every site;
- the reference branch of each family against the tree mean (the tornado base 1.44 g against the tree mean 1.48 g at Huasco coast: why, and is it the same at every site);
- each source family against the catalogue it came from: N(≥ 6), N(≥ 7), N(≥ 8) per region, model against observed, with the record check already in the notes.

### Part 4. Faults: what the inversion loses and what SHERIFS leaves unused
From the existing crustal runs of the final model (`cr-26` and the runs `haz-22` reads; no new runs):
1. Per fault, the slip rate SHERIFS could not place in ruptures, as a share of the geological rate; where it concentrates (Liquiñe–Ofqui, Magallanes–Fagnano, the faults near Pucón, Hornopirén, Puerto Aysén).
2. By region: moment rate released by the faults, against the geological rate, against what the regional catalogue fit supports (Mw ≥ 6).
3. The magnitude distributions, single fault (row `segmented`, psi 0.8; row `single_fitted`, c 0.12) against multi-fault, on the faults that control Pucón, Hornopirén and Puerto Aysén; and the count test of each against the catalogue (FINAL.md gives p 1e-5 for the single-fault system in the Liquiñe–Ofqui region).
4. The UCERF3-style inversion (`u3`): faults it starves, ruptures it cannot reach, its misfit to the slip rates and to the target.
5. At Pucón, Hornopirén and Puerto Aysén, from the `haz-22` tornado: how much of the difference between single and multi-fault is the moment and how much is how it is spent (rows `single_as_u3`, `single_as_sherifs`, `segmented`, `single_fitted`).
6. **The coupling the seismicity needs** (Pablo, 14 Dec: "a rigorous way of getting the hazard right and also linking whatever results come out of the model, either the consistent coupling needed to match seismicity, either to understand what's the unspent slip, or anything else that the inversion gives out"). Per region (Liquiñe–Ofqui, the arc north of it, forearc, backarc, Patagonia, Magallanes–Fagnano): the seismic coupling (share of the geological moment released in earthquakes) at which faults plus background match the regional catalogue at Mw ≥ 6, with an interval from the uncertainty of the catalogue count (the fit's own uncertainty and the count's, as STATS gives them), for single faults and for the multi-fault systems. Put beside it: the effective coupling the inversion ends with, the unspent slip, and the published coupling ranges cited in the notes. The question is whether one number per region (the coupling consistent with the catalogue) explains both the unspent slip and the hazard difference between the fault models.
7. **How rigorous the inversion itself is** (Pablo: "the inversion also should be as rigorous as possible"). Against the SHERIFS papers (Chartier et al., in `refs/`) and the UCERF3 inversion papers (Field et al. 2014, Page et al. 2014, if in `refs/`): the target and its weight, the misfit to the slip rates and to the target, convergence, the stopping rule, the five seeds (805 + i) and their spread (is five enough: how much do the rates of the ruptures that control Pucón, Hornopirén and Puerto Aysén change between seeds), the rupture set and its rules (jump distance, Coulomb filter, thickness), and any setting taken from a default without a reason. Reruns of SHERIFS and test hazard jobs in your own folder are allowed under the rules above.

Write it as the input for a literature review Pablo will run next: plain numbers; where the numbers point to a more rigorous procedure (for example a likelihood of the catalogue under each fault model, or more seeds), describe it with its published reference and its cost, and run it in your folder if it fits tonight under the rules above.

### Part 5. Science: does the model make sense
- Our largest values (Huasco coast, Fray Jorge coast, 1.4–1.5 g at 475 yr; 2.7–2.8 g at 2475 yr): the controlling scenarios (from the tornado and the existing disaggregation `haz-15`), and their ε; compared with the largest recorded intraslab PGAs found on 14 Dec (about 1.0–1.4 g, mostly three-component vector sums, Mw 6.8–7.3 at 55–110 km; Tarapacá 2005 at Pica 0.72 g horizontal), stated as a comparison, not a test.
- Anything in the model a reviewer would call physically odd (for example a rate, depth, magnitude or distance the data do not support): list it with the evidence.

### Report
Below, as `## Report AUDIT_01`. At the top, one page in plain words: the ten most important findings, ranked, each with its evidence and one line on what it would take to fix (no fixes made). Then the usual sections (Done, Outputs, Defaults taken, Questions for Pablo, Left to do), and the full lists of parts 1–5 in `runs/audit/audit-01/`. No acronym without its meaning. Every claim with its file and line, or paper and page; anything not read in full marked as such.

**Takes long:** all of it; there is no deadline. Write the report as you go (part by part), so a stop in the night leaves what is done readable.

## Report AUDIT_01

Session of 14 Dec, from 01:20, pansito, unattended. The full lists of parts 1–5 are in `runs/audit/audit-01/` (`part1/` to `part5/`, `numbers.csv`); every claim below carries its file and line, or paper and page, there.

### The ten findings that matter most (ranked; no fix made)

Words: PGA peak ground acceleration; SA(T) spectral acceleration at period T; 475 / 2475 yr the return periods of 10 % and
2 % in 50 years; Mw moment magnitude (Ms, mb: surface- and body-wave magnitudes); N(>= 6) yearly number of earthquakes
of Mw 6 or more; psi the share of a fault's slip rate declared seismic (0.6 / 0.8 / 1.0 in the tree); coupling c the
share of the geological slip rate that ends in earthquakes; SHERIFS the fault-system code of Chartier et al.; "the
inversion" our form of the grand inversion of UCERF3 (third Uniform California Earthquake Rupture Forecast, Field et al.
2014, Page et al. 2014); unspent slip what SHERIFS cannot place in earthquakes; ε how many standard deviations a ground
motion lies above the model's median; WC1994 the Wells and Coppersmith 1994 scaling law; CSN Centro Sismológico Nacional.

1. **Near the Liquiñe–Ofqui, most of the fault-model spread is one unchecked number, the coupling.** The region's record
   (3.8 events of Mw >= 6 since 1976; the 1960 Mw 7.7) rejects single faults at any coupling (likelihood 1.6e-6 of the
   best multi-fault branch at psi 0.8; 0.007 at the coupling that fits the count, as single faults cannot make an
   Mw 7.7) and cannot tell the multi-fault branches apart (within a factor 2.4). Held to the region's rate, both
   multi-fault methods need c = 0.26 (SHERIFS at psi 0.44: 0.256; inversion: 0.255; regional moment over geological
   moment: 0.26). Crustal PGA 475 yr at Pucón / Hornopirén / Puerto Aysén then: single 0.205 / 0.325 / 0.320 g,
   SHERIFS 0.228 / 0.370 / 0.344 (run tonight), inversion 0.253 / 0.375 / 0.353; total -10 / -15 / -12 % against the
   reference path (SHERIFS psi 0.8, 1.86 times the region's fit). *Evidence:* `part4/PART4.md` 4.3–4.6. *Fix:* psi
   calibrated on the regional rate (0.20 / 0.44 / 0.75) or fault models weighted by the record; one crustal rebuild.
2. **The year from which the margin is complete at Mw 5.0 depends on the random seed.** The step (1990) comes from one
   window; 20 seed sets give 1990 nine times, 1964 eight, 1974 three; with 1964 the interface N(>= 7) is +9 % and
   N(>= 8) +17 %. 30 bootstrap samples and 250-event windows are below what Woessner and Wiemer 2005 (p. 690, read by
   the STATS reader, not by me) find stable. *Evidence:* STATS reader, `work/stats/mc_seeds.log` (script and log read by me). *Fix:* >= 200 samples and a step rule one
   window cannot set; rerun statistics and sources.
3. **The approved ground-motion rule picks four interface models on the final catalogue; the model runs three.** Kuehn
   2020 passes at all five seeds (0.065–0.086 against 0.05) after one more event (the Mw 7.0 of 1 April 2014); the
   choice of three, made after seeing it, is in no note and D-GMM-06 still reads "the same sets". The in-slab pair
   passes its bias test at SA(1.0) by 0.003 ln. *Evidence:* `gmm-07/tables/sets.csv`, FINAL.md step 3. *Fix:* write
   it as chosen after a result; measure Kuehn as a row.
4. **The method notes describe the model before the final run.** Of 2 516 numbers checked, 401 moved and 20 reversed;
   method statements contradict the code (crustal kernel n 5 → 3, 10 km hypocentres → one depth per class, the DECISIONS
   block that "wins" still 0.5 / 0.5 scaling, trees from Mw 5.0 → 5.5, Ms converted "before 1964" → before 1976).
   *Evidence:* `numbers.csv`, `part1/*.md` section 4. *Fix:* one pass over the notes from `numbers.csv`.
5. **A double count in the crustal tables makes Patagonia 5.8 times its fit; it is 3.4.** `crustal/build.py:155-160`
   adds every Magallanes–Fagnano rate twice to Patagonia. DECISIONS item 24 was accepted on 5.8; the multi-fault count
   test fails (p 0.021) only because of it (about 0.15 corrected). The hazard files are right. *Evidence:* `part3/PART3.md`
   section 5. *Fix:* count a unit once; restate item 24.
6. **The interface scaling is used beyond its published range.** Allen and Hayes 2017 hold for 7.1 <= Mw <= 9.5 and areas
   <= 137 000 km² (p. 1245, rechecked); our lists run 5.5–9.7 (bins above 9.5: about 2 % of the coast's total), and
   Strasser still sets the moment-constrained Gaussian's σ and cap. Item 26 lowered the coast's interface 3.0–6.6 %,
   1.7 times the trial. *Fix:* state the range and Strasser's remaining role; decide the upper end.
7. **The tornado's base is not the model's value.** The interface tree is 1.7–5.6 % above its reference path, the crustal
   tree 8–13 % below it at the Liquiñe–Ofqui sites; total from -8.7 % (Hornopirén) to +3.5 % (Concepción); Huasco coast
   1.44 g base, 1.48 g tree. *Evidence:* `part3/reference_vs_tree.csv`. *Fix:* say so in HAZARD.md, or rows against the tree.
8. **Our fractiles use another quantile rule than OpenQuake, while the code says they agree.** Cumulative weight minus half
   (`hazard/combine.py:79`) against OpenQuake 3.26's cumulative weight (`hazardlib/stats.py:213`) (rechecked): family
   quantiles up to +29 %, the total median up to +6.5 % (La Serena); means unchanged. *Fix:* choose one, state it.
9. **The two fault methods against their papers.** The inversion follows Page et al. in weights, water level, cooling and
   the ten-run mean, but scales every slip rate by the implied coupling (an option UCERF3 gave zero weight, field_2014
   p. 1149), solves for 10 km ruptures at 15 km thickness (Page et al. only for ruptures longer than the thickness,
   p. 1184; our Mw 6.0 bin is unreachable), returns its last state not its best, and its WC1994 branches cannot meet
   their target. SHERIFS leaves 41–47 % of the slip unspent (Chartier et al. 2019 p. 1682: review above 30–40 %), up to
   96 % on short traces; a 50 times finer slip increment changes it only to 43 %. Five seeds: the 475-yr PGA at the three
   sites moves 2.4–3.3 % per run, 0.8–1.6 % for the five-run mean. *Fix:* Questions 1 and 6; 25 seeds (minutes).
10. **Patagonia and the inland forearc do not match their own record.** Patagonia's fit expects 0.11 events of Mw >= 7
    since 1905 against 1.40 observed and passes only by the cluster dispersion and the half-event tolerance; the
    Fagnano then adds 2.9 times the region's N(>= 6) and still only 0.4 of its Mw >= 7 rate. The inland forearc's fit is
    twice its record at Mw >= 6 (7.0 expected since 1976, 3.3 observed). *Fix:* a characteristic shape for the Fagnano;
    a look at the inland forearc's rate.

No real blocker. Everything the brief asked was done, with the limits written under "Left to do".

### Done
- Permission checks in the first minutes (01:20–01:23): Python on a script in my folder, OpenQuake (`oq --version`,
  `--lhc`), the SHERIFS environment, a web search and a page fetch; none asked. `oq` is not on the PATH, so the full
  path of the `psha9` environment was used; jobs ran through `python -m openquake.commands` (allowed).
- **Parts 1 and 2** by eight reader sessions, one per note group (catalogue; classification and data; statistics;
  interface and segmentation; in-slab; crust and SHERIFS set-up; ground motion; hazard, CSN comparison and DECISIONS
  items 1–26), each with the same written brief (`runs/audit/audit-01/AGENT_BRIEF.md`: read only, write only in the audit
  folder, no git, no servers, papers read at the page or "not read"). I rechecked every reader claim that went into the
  top ten (marked "rechecked" in `part1/PART1_SUMMARY.md`).
- **Parts 3, 4 and 5** myself, from the final runs, with my own reruns in `runs/audit/audit-01/work/`: 80 SHERIFS runs for
  the seeds, 20 for the control and the three coupling branches, 7 for the slip increment; the inversion's saved
  solution re-read in a copy; 4 local OpenQuake jobs (calcs 818–821 in `~/oqdata`, 4–5 min each on 8 cores, one at a
  time, times written in `logs/audit.log` before each start).
- Nothing written outside `runs/audit/audit-01/` and this file. No git, nothing on rs1 / rs28 / rs80, no downloads.

### Part 1 (methods against papers and code) in short
`runs/audit/audit-01/part1/` (nine files, one per note group, and `PART1_SUMMARY.md`). 215 choices without a published
reference (each with who decided: the DECISIONS item and Pablo's words, or "session default", and whether a reference
was found in `refs/`, the notes or the web), 188 parameter values no note explains, 201 disagreements of note against
code or DECISIONS. Besides the top ten: Ms of the Centennial catalogue converted with Di Giacomo et al. up to 1975, not
"before 1964" (`config/catalog.yaml:184`); no paper held puts the local magnitude before mb; the reference Mw uses the
9.1 constant of GCMT (the Global Centroid Moment Tensor project), not 9.05; Haynie et al.'s class scores summed as
probabilities while the paper assigns one class and calls its intraslab score without "a logical framework"
(haynie_etal_2026 pp. 1192, 1194); three classification effects chosen after a result are larger on the final
catalogue than the note says; `refs/weichert_1985.pdf` is Weichert 1980; the in-slab "below the 90 % interval"
shortfall is inside a properly resampled interval (about its 10th percentile); Strasser still sets the
moment-constrained Gaussian's σ; SHERIFS's 9.1 moment constant differs from its own paper's 9.05; the in-slab
ground-motion pair passes its bias test by 0.003 ln.

### Part 2 (numbers of the notes against the final run) in short
`runs/audit/audit-01/numbers.csv` (2 516 rows: note, line, claim, old value, old run, new value, new run, verdict,
evidence): 1 628 hold, 401 moved, 20 reversed, 467 cannot be checked (mostly trial numbers with no final
counterpart). The known examples of the brief:
| claim | before | final (`haz-22`) | verdict |
|---|---|---|---|
| in-slab share, Santiago centro / Calama (PGA 475) | 66 % / 95 % | 69.3 % (Peñalolén 68.0) / 95.2 % | holds (Santiago at the 5 % edge) |
| coast's leading family, our ground-motion models | interface 62–64 % (HAZARD.md:93, haz-15) | interface 60.7 % Huasco, 58.7 % Fray Jorge | moved |
| coast's leading family, the CSN's models | not stated | in-slab 59.6 % Huasco, 69.3 % Fray Jorge | reversed (the order flips with the set) |
| in-slab from 50 km (`crop_from50`), total | -17 to -20 % (3–4 Dec, D-HAZ-13, CSN_COMPARISON) | -8.9 % Huasco, -9.6 % Fray Jorge | moved |
| Allen–Hayes alone (item 26), interface, coast | -0.7 to -3.8 % expected | -3.0 to -6.6 % | moved (1.7 times) |
The 20 reversed: Kuehn 2020 now in by the rule (7 rows); the nearest-neighbour margin row now passes its Mw >= 8 check in
the tapered shape (4 rows; same 8.5 against 14.0, the band changed); the 6 Dec "wins" block's 0.5 / 0.5 scaling; the
in-slab shortfall interval; the backarc check under the old cut (12.45 against 10.91 now, 4.2 before); the crustal
spatial pattern now under the 10 % line; the interface scaling level now disagrees with the line (by item 26); the
`hg` row's N(>= 8) (+1.2 % to -5.5 %); the `cut` row's high end (+0.8 to -0.2 %); the controlling family with the CSN's
set. Full list: `numbers.csv` with verdict "reversed".

### Part 3 (internal consistency) in short
`runs/audit/audit-01/part3/PART3.md`. Holds: every one of the 93 jobs starts at 5.5 / 5.5 / 5.0; all 186 branch sets sum
to 1; the total of `hazard.csv` equals the families added in rate space (ratio 0.999995–1.000004), shares sum to 100 %.
Does not hold as stated: the tornado base against the tree (finding 7); the Patagonia double count (finding 5).
Counts against the record: interface Mw >= 7 56.0 expected / 57.8 observed and Mw >= 8 11.3 / 14.6; in-slab
intermediate Mw >= 7 6.9 / 10.7 (in band); Patagonia and the inland forearc as in finding 10.

### Part 4 (faults) in short
`runs/audit/audit-01/part4/PART4.md` with its tables and figure. Findings 1 and 9. In addition: the unspent slip
concentrates on short traces (60 % on traces under 15 km, 22 % above 60 km) and on the 23 regional faults outside the
system (61 %); near the sites: Caburgua 006o 73 % (Pucón), Cascajal 66 % (Hornopirén), Río Blanco 62 % (Puerto Aysén);
the Magallanes–Fagnano spends nearly all (6 %). The inversion starves no fault (every trace at the same c 0.255, slip
rates met within 0.2 %); it cannot reach Mw 6.0. Moment against geology: the regional fit supports 26 % of the
geological moment in the Liquiñe–Ofqui region and the inland forearc, 76–77 % in the arc north and the backarc, 0.3 %
in Patagonia (the background keeps 99 % of it). Single against multi-fault at the three sites: half the difference is
the moment (psi 0.8 against c 0.47), half how SHERIFS spends it.

### Part 5 (does the model make sense) in short
`runs/audit/audit-01/part5/PART5.md`. Huasco coast 1.48 g and Fray Jorge coast 1.40 g at 475 yr (2.82 and 2.66 g at
2475 yr), interface about 60 % and in-slab about 40 %. In the last disaggregation (`haz-15`, the frozen model): interface
mean Mw 8.7 at 26 km, in-slab Mw 7.2 at 46 km, mean ε 1.5–1.7 at 475 yr and 2.0 at 2475 yr; 81 % of the rate from
ε > 1 at 475 yr, half from ε > 2 at 2475 yr. Against the largest recorded in-slab motions: 1.0 g at 55–110 km is
1.2–2.0 σ above our in-slab medians (before converting the vector sums); Tarapacá 2005 at Pica 0.8–0.9 σ; the 475-yr
coast value equals an in-slab Mw 7.2 at 46 km at 1.2–1.6 σ. Odd to a reviewer (section 5.2): Patagonia's fit and the
Fagnano's shape; the inland forearc's fit; the Antarctic rate set at the upper end of its count; crustal events below
the crustal sources (38 of 67 forearc events below 30 km); interface ruptures to Mw 9.7; the Liquiñe–Ofqui reference at
1.86 times its rate; the in-slab pattern shift under Huasco and Fray Jorge.

### Outputs (run ids, paths)
- `runs/audit/audit-01/numbers.csv` (Part 2, all notes); `part1/` (nine files and `PART1_SUMMARY.md`); `part2/` (eleven
  CSV, one per note and DECISIONS); `part3/PART3.md` and its tables (`jobs_mmin.csv`, `jobs_weights.csv`,
  `rate_space.csv`, `reference_vs_tree.csv`, `fit_record_checks.csv`); `part4/PART4.md` and its tables
  (`faults_unspent_psi0.8_Le2010.csv`, `regions_coupling.csv`, `regions_coupling_mf.csv`, `fault_mfds_three_sites.csv`,
  `lofs_likelihood.csv`, `seeds_proxy.csv`, `seeds_proxy_summary.csv`, `u3_runs_proxy.csv`, `u3_slip_misfit.csv`,
  `dsr_test.csv`, `jobs_results.csv`, `jobs_totals.csv`, `seeds_runs.npz`); `part5/PART5.md`, `gmm_scenarios.csv`.
- Scripts `runs/audit/audit-01/scripts/` (`p3_*`, `p4_*`, `p5_*`, `merge_numbers.py`); readers' scripts in `work/<name>/`.
- My runs: `work/sherifs/` (SHERIFS runs), `work/nrml/` (the multi-fault files of psi 0.8, 0.4424, 0.2030, 0.7525),
  `work/job_cr_lofs_psi*/` (jobs; OpenQuake calcs 818 control, 819 psi 0.4424, 820 psi 0.2030, 821 psi 0.7525, in
  `~/oqdata`), `work/u3copy/` (copy of the inversion's reference solution). Log: `logs/audit.log`.

### Figures to look at
- `runs/audit/audit-01/part4/fault_mfds_three_sites.png`: the faults next to Pucón, Hornopirén and Puerto Aysén under
  the four fault models; compare with `runs/crustal/cr-26/figs/mf_arc_sherifs.png` and `coupling.png` (the run's own
  coupling figure, which already shows the psi that meets the fit).

### Decisions with Pablo (in his words)
None tonight (unattended).

### Defaults taken
- "The final run" read as `haz-22` and the runs in its `run.yaml`: data-12, cat-40 / cat-41 (twins 42–45), stats-23 (rows
  24–27), if-12, is-09, cr-26, gmm-07.
- Parts 1 and 2 split over eight reader sessions with one brief; their files kept as they wrote them; I rechecked only
  the claims in the top ten.
- "Holds" = within 5 % or the same direction and rank; a percentage whose size moved by more than 5 % with the same sign
  is "moved" (the readers' reading, stated in each file).
- `numbers.csv` keeps the brief's columns and adds `evidence` and `source_file`.
- Part 5 uses the disaggregation `haz-15` (frozen model): the final one (`haz-25`) is step 4 of tonight's chain.
- The record PGAs of 14 Dec taken from the brief's figures; I did not see the records.
- Part 5 scenario ground motions on geometries set by hand (rupture distance = the disaggregation's distance; depths
  assumed); a check of order, not of decimals.
- Seed and increment effects on the hazard measured by a proxy (Boore et al. 2014 alone, PGA, Joyner-Boore distance
  to the trace), not by jobs; the coupling's effect measured by real jobs.
- The coupling jobs change psi only for the Liquiñe–Ofqui SHERIFS run; the Magallanes–Fagnano and the other faults stay
  at the reference psi 0.8; five southern sites only.
- Totals of the coupling jobs with the interface and in-slab at their tree means (the tornado uses their reference
  paths; its totals are 1–2 % lower).
- The Patagonia "true" ratio: the double count is exactly a factor 2 on the Fagnano rates, so the tree-mean fault rate
  is halved.

### Questions for Pablo (science; each with my recommendation)
1. **Coupling of the Liquiñe–Ofqui faults.** Should psi under SHERIFS be calibrated on the region's rate (psi 0.44 with
   the fit's interval 0.20 / 0.75, effective coupling 0.26 with 0.12–0.44) instead of 0.6 / 0.8 / 1.0? It lowers the
   total at 475 yr by about 10 % at Pucón, 15 % at Hornopirén, 12 % at Puerto Aysén for the central branch and makes
   both fault methods agree within 1–11 %. Recommendation: yes, and keep 0.6 / 0.8 / 1.0 as a tornado row, stating that
   the database slip rates and the record disagree by about a factor 4.
2. **Completeness of the margin.** Rebuild the completeness table with at least 200 bootstrap samples per window and a
   step rule that one window cannot set? It may move the interface N(>= 7) by up to +9 % on the coast's leading family.
   Recommendation: yes, before the paper; measure first with the STATS reader's script (`work/stats/mc_seeds.py`).
3. **Kuehn 2020.** The rule picks it on the final catalogue. Recommendation: measure it as a tornado row on the final
   model and write the choice of three as chosen after a result in D-GMM-06 and the note.
4. **Quantiles.** OpenQuake's convention or ours? Recommendation: OpenQuake's (cumulative weight), since the model will be
   compared with OpenQuake models; it changes only the fractiles.
5. **The Magallanes–Fagnano.** Its record has only Mw 7.6–7.7 events; the Gutenberg–Richter target puts most of its
   moment in Mw 6–7. Recommendation: a tornado row with a characteristic shape on the Fagnano (and the Patagonia fit's
   Mw >= 7 failure stated).
6. **The inversion as UCERF3 ran it.** Recommendation: keep the implied coupling in the tree (it agrees with SHERIFS at
   the fitted psi) but state that UCERF3 gave this option zero weight, and drop ruptures shorter than the seismogenic
   thickness with the target reduced below them, as Page et al. did (one crustal rebuild).

### Requests for other sessions
- REV_CR: `crustal/build.py:155-160` counts a unit that is both class and region twice; fix, rewrite the tables of the
  crust (no hazard change), restate DECISIONS item 24 (3.4, not 5.8) and the Patagonia count test.
- REV_STATS: the completeness seed test (Question 2); the corner-lowering branch still in `geodetic.py:96-97`.
- REV_HAZ: the quantile rule (Question 4); state in HAZARD.md that the tornado base is the reference path, not the tree;
  the final disaggregation (`haz-25`) to refresh Part 5's scenarios.
- Whoever owns the notes: one pass over the notes from `numbers.csv` (moved and reversed rows) and the disagreements of
  `part1/*.md` section 4; DECISIONS' 6 Dec block (scaling 0.5 / 0.5) and D-GMM-06 are out of date.
- GMM session: D-GMM-06 and the Kuehn row (Question 3).

### Learnings (proposed lines)
- A crustal unit that is a class and a region at once must be counted once (`mf_cls`).
- A completeness step set by one bootstrapped window is a seed draw: test several seed sets before quoting a step.
- SHERIFS runs take about 12 s: tens of seeds and a finer slip increment cost minutes, not hours.
- After every final run, refresh the notes' numbers from the runs (a table like `numbers.csv` finds them).
- In a job with several tectonic regions, name every region in `minimum_magnitude` (FINAL.md already proposes it);
  OpenQuake's `oq` is not on the PATH on pansito: use the environment's full path.

### Left to do
- The final disaggregation is not run yet (`haz-25`, step 4): Part 5's scenarios are those of the frozen model.
- 467 numbers "cannot check" (trial numbers with no counterpart in the final run, older-run comparisons); not rerun.
- Papers not read, listed in each `part1/*.md` (among them abe_1982, Albarello 2001, Kostrov 1974, Hicks 2011, Bird 2002
  poles, Leonard 2010, Wells and Coppersmith 1994, Hanks and Bakun 2008, Frohlich 2006, and the ground-motion model
  papers other than Parker 2020).
- The coupling jobs ran at five southern sites; the 25 sites and the grid would need the servers.
- No published crustal coupling range found for Chile in the notes or in one web search. Two candidates for the review,
  not read (search results only): Scientific Reports 2021 papers on the Liquiñe–Ofqui's Holocene and Quaternary slip
  (https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7966773/, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8007613/), whose
  summaries give 12–25 mm/yr on single strands against the database's 3 mm/yr; with such rates the coupling the
  record allows would be a few per cent (`part4/PART4.md`, 4.6).

