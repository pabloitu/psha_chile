# SHERIFS: the original code and its environment

The multi-fault sources of the Liquiñe–Ofqui and Magallanes–Fagnano systems are computed with the SHERIFS code (Chartier et al. 2017, 2019; chartier_2019 pp. 1680–1682, read; chartier_2017 read by the audit of 14 Dec, not by this session), run unchanged. The psha_chile8 ports (`multifault.partition`, `sherifs13.py`) are not SHERIFS and are not used (TRIED 72). State: FIXES_01 (14 Dec 2026), the final run (`cr-26`); numbers of `cr-25` are named as such. The method is in `docs/methods/CRUSTAL.md`; this note is the code, its environment, its input and what we inherit from it.

**Flags**
- Nothing in SHERIFS is changed. Two things inside it differ from the rest of the model and are left as the code has them (Pablo, 11 Dec): its own forms of two scaling laws and its moment constant (below). By the audit's reading the 9.1 of the moment constant is the code's, not the paper's (chartier_2017 p. 1860).
- The seed: the code never applies its own; since `cr-26` our wrapper seeds every run from outside the code (DECISIONS item 11), so a build repeats bit for bit (below).
- Ours, approved on 13 Dec ("sí, está bien", the technical items): the increment `dsr` 0.005 mm/yr and every setting we do not write, which is the Example file's. `fit_quality` 10 is the Example's own value, not ours.
- Ours, not asked: the sections are whole traces (chartier_2019 p. 1680 suggests sections of about the seismogenic depth, by the audit's reading).
- Before the seed (`cr-25` and earlier): the linked N(≥ 6) moved 0.6–1.1 % between builds, the tree at the sites at most 0.4 %; the jump-distance level of the tornado went from 8.6 to 10.6 % by it (the second in `haz-18`). In `haz-22` that level is 9.1 % (Pucón).

## Code
- Repository: github.com/tomchartier/SHERIFS, commit `4c12b37` (v1.3), cloned 26 Nov 2026 to `/data/PyCharmProjects/SHERIFS` (beside the model repository, not inside it).
- The pipeline copies `1_SHERIFS.py` and `lib/` into the run folder (`runs/crustal/<id>/sherifs/`) and runs there, one input per system, branch and run (`psha9.crustal.multifault`).
- The raw outputs stay in the run folder. A replay of them gives the same source files byte for byte; since `cr-26` a fresh run does too (the seed, below; a test builds one branch twice). To `cr-25` it did not.

## Environment
- conda `psha9_sherifs`: Python 3.10, numpy 1.23 (the code fails on numpy 2), scipy, matplotlib, shapely, geojson, toml, pandas, tk.
- Made with `conda create -n psha9_sherifs python=3.10 "numpy=1.23" scipy matplotlib shapely geojson toml pandas tk` (26 Nov 2026; numpy 1.23.5, scipy 1.15.2, matplotlib 3.10.9, shapely 2.1.2).
- Check: `python 1_SHERIFS.py input/Example/sherifs_in.toml` from a copy of the repository runs the Example in about 40 s.
- Run with `MPLBACKEND=Agg` and `OMP_NUM_THREADS=1`.

## Input layout (one run = one system, one scaling law)
Written by `multifault.write_run` into `sherifs/data/<name>/` and `sherifs/input/<name>/`:
- `sections.geojson`: one LineString per member: the traces of the system and, for the Liquiñe–Ofqui, the 23 other faults of the region (22 to `cr-25`) as members that no scenario links. Fields `si` (index), `up_s_d` 0, `lo_s_d` (the thickness of the system, 15 km: the value of its class since 13 Dec), `dip`, `rake`, `oriented` "E", `Domain` "Active Shallow Crust", `shear_modulus` "30", `sr_min` = `sr_mean` = `sr_max` = the slip budget (ψ × slip rate, mm/yr), `model` "LOFS" or "FAG".
- `ruptures.txt`: `set set_1` then one line per multi-fault scenario with its member indices.
- `bg_seismicity.txt`, `bg.geojson`, `Background_properties.txt`: the background workaround (below).
- `LT.toml`: `Models`, `MFD_shape [["GR", b]]` (the b of the region), `Background`, `scenario_set`, `Scaling_Laws [[law, "Area", "m"]]`.
- `sherifs_in.toml`: from the Example file with `Run_Name`, the paths, `option_bg "zone"`, `dsr` 0.005, `Mmin` 6.0, `Mmax_range [0, 10]`, `nb_sample` 1, `Random_seed` 805 (the Example's value; the code does not apply it, the wrapper's seed acts), `fit_quality` 10 (the Example's value), figures off (`config/crustal.yaml`, `multifault.sherifs`).

Output read: `<name>/ssm/lt_branches_id.txt` and `<name>/ssm/log_b_<id>/mfd_1.pkl` (fault MFDs, scenario MFDs, the unspent slip per member), rates per 0.1 bin from Mmin; `<name>/ssm/log_b_<id>/ruptures.txt` maps a scenario to its members.

## Workarounds, all in the input (none in the code)
- `option_bg "none"` crashes: a box zone around the traces is given instead, with the on-fault share set to 1 at every magnitude (Pablo, 28 Nov: R = 1; the share table of the Example, `BG_1`, was dropped, TRIED 82). SHERIFS builds no background; the join is ours (D-CR-13).
- `Mmax_range` stays at `[0, 10]`: a tighter range makes SHERIFS redraw the scaling coefficients until every rupture fits.
- One scaling law per run: `Sources_Logic_Tree_Creator.py` line 501 applies the last law of `LT.toml` to every branch.
- `Shaw2009mod` reads an undefined variable in this commit and is not used.

## What SHERIFS does its own way (left as the code has it)
- **Scaling laws** (`lib/core/scalling_laws.py`, read). "Le2010" is Leonard (2010), Mw = log A + 3.983 for strike-slip; "WC1994" picks its regression by rake (every member here is strike-slip by its rule: 3.98 + 1.02 log A) and subtracts 0.13 on every single fault, nothing on linked scenarios; magnitudes are rounded to 0.1. The inversion and the single faults of the model use the OpenQuake forms (Leonard 2014, log A + 3.99; Wells and Coppersmith without the 0.13). Under "WC1994" a single trace is one 0.1 bin smaller in SHERIFS (a 100 km trace at 15 km: 7.1 against 7.2). Neither Leonard (2010), Wells and Coppersmith (1994) nor Hanks and Bakun (2008) is held as a PDF: the laws were checked against the code only.
- **Moment constant.** log M0 = 1.5 Mw + 9.1 in the SHERIFS code (`lib/core/seismic_moment.py`, line 13), 9.05 in our code and the inversion: 12 % in moment for the same slip budget. The 9.1 is the code's; by the audit's reading it is not the paper's (chartier_2017 p. 1860).
- **Sampling.** `lib/file_writer/Source_Model.py` line 74 assigns the seed instead of calling the seeding function, so the code never applies it. Since `cr-26` the wrapper starts each run through a small launcher that seeds Python's and NumPy's generators with 805 + i (i the run number) and sets the hash seed to 0, then runs `1_SHERIFS.py` unchanged (`multifault.run`; `config/crustal.yaml` `sherifs.seed`). A branch is the mean of five runs on the same input (Pablo, 27 Nov: "Average 5 runs"); the five differ from each other by 0.5–1.8 % in N(≥ 6) on the tree branches and 9.7 % on one tornado row (`cr-26`, jump 10 km; 1–2 % and 12 % in `cr-25`, 11 % in `cr-23`).

## Settings inherited from the Example file
We write only the keys listed above. Everything else in `sherifs_in.toml` is the Example's, among them the uniform spending of the slip, the resampling of the geometry and the rupture weightings (REVIEW_01, the list of values without a source). Our `dsr` 0.005 mm/yr is coarser than the Example's 0.0001 and was set for speed. We did not measure its effect; the audit of 14 Dec did, on the unspent slip (41–47 % in `cr-26`): an increment 50 times finer changes it only to 43 % (`orchestration/AUDIT_FINAL.md`, finding 9). Chartier et al. (2019, p. 1682, read by the audit) ask for a review of the input when more than 30–40 % of the slip is left unspent.
