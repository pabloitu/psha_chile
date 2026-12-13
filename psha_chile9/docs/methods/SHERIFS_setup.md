# SHERIFS: the original code and its environment

The multi-fault sources of the Liquiñe–Ofqui and Magallanes–Fagnano systems are computed with SHERIFS as published (Chartier et al. 2017, 2019; chartier_2019 pp. 1680–1682, read; chartier_2017 not read), run unchanged. The psha_chile8 ports (`multifault.partition`, `sherifs13.py`) are not SHERIFS and are not used (TRIED 72). State: METHODS_03, second pass (13 Dec 2026), the frozen model (`cr-25`). The method is in `docs/methods/CRUSTAL.md`; this note is the code, its environment, its input and what we inherit from it.

**Flags**
- Nothing in SHERIFS is changed. Three things inside it differ from the rest of the model and are left as published (Pablo, 11 Dec): its own forms of two scaling laws, its moment constant, and its unseeded sampling (below).
- Ours, approved on 13 Dec ("sí, está bien", the technical items): the increment `dsr` 0.005 mm/yr, `fit_quality` 10, and every setting we do not write, which is the Example file's.
- Post-freeze item (DECISIONS, "The model is frozen"): the seed. Size: the linked N(≥ 6) moves 0.6–1.1 % between builds, the tree at the sites at most 0.4 %; one tornado level (the jump distance) went from 8.6 to 10.6 % by it.

## Code
- Repository: github.com/tomchartier/SHERIFS, commit `4c12b37` (v1.3), cloned 26 Nov 2026 to `/data/PyCharmProjects/SHERIFS` (beside the model repository, not inside it).
- The pipeline copies `1_SHERIFS.py` and `lib/` into the run folder (`runs/crustal/<id>/sherifs/`) and runs there, one input per system, branch and run (`psha9.crustal.multifault`).
- The raw outputs stay in the run folder. A replay of them gives the same source files byte for byte; a fresh run does not (sampling, below).

## Environment
- conda `psha9_sherifs`: Python 3.10, numpy 1.23 (the code fails on numpy 2), scipy, matplotlib, shapely, geojson, toml, pandas, tk.
- Made with `conda create -n psha9_sherifs python=3.10 "numpy=1.23" scipy matplotlib shapely geojson toml pandas tk` (26 Nov 2026; numpy 1.23.5, scipy 1.15.2, matplotlib 3.10.9, shapely 2.1.2).
- Check: `python 1_SHERIFS.py input/Example/sherifs_in.toml` from a copy of the repository runs the Example in about 40 s.
- Run with `MPLBACKEND=Agg` and `OMP_NUM_THREADS=1`.

## Input layout (one run = one system, one scaling law)
Written by `multifault.write_run` into `sherifs/data/<name>/` and `sherifs/input/<name>/`:
- `sections.geojson`: one LineString per member: the traces of the system and, for the Liquiñe–Ofqui, the 22 other faults of the region as members that no scenario links. Fields `si` (index), `up_s_d` 0, `lo_s_d` (the thickness of the system, 15 km: the value of its class since 13 Dec), `dip`, `rake`, `oriented` "E", `Domain` "Active Shallow Crust", `shear_modulus` "30", `sr_min` = `sr_mean` = `sr_max` = the slip budget (ψ × slip rate, mm/yr), `model` "LOFS" or "FAG".
- `ruptures.txt`: `set set_1` then one line per multi-fault scenario with its member indices.
- `bg_seismicity.txt`, `bg.geojson`, `Background_properties.txt`: the background workaround (below).
- `LT.toml`: `Models`, `MFD_shape [["GR", b]]` (the b of the region), `Background`, `scenario_set`, `Scaling_Laws [[law, "Area", "m"]]`.
- `sherifs_in.toml`: from the Example file with `Run_Name`, the paths, `option_bg "zone"`, `dsr` 0.005, `Mmin` 6.0, `Mmax_range [0, 10]`, `nb_sample` 1, `Random_seed`, `fit_quality` 10, figures off (`config/crustal.yaml`, `multifault.sherifs`).

Output read: `<name>/ssm/lt_branches_id.txt` and `<name>/ssm/log_b_<id>/mfd_1.pkl` (fault MFDs, scenario MFDs, the unspent slip per member), rates per 0.1 bin from Mmin; `<name>/ssm/log_b_<id>/ruptures.txt` maps a scenario to its members.

## Workarounds, all in the input (none in the code)
- `option_bg "none"` crashes: a box zone around the traces is given instead, with the on-fault share set to 1 at every magnitude (Pablo, 28 Nov: R = 1; the share table of the Example, `BG_1`, was dropped, TRIED 82). SHERIFS builds no background; the join is ours (D-CR-13).
- `Mmax_range` stays at `[0, 10]`: a tighter range makes SHERIFS redraw the scaling coefficients until every rupture fits.
- One scaling law per run: `Sources_Logic_Tree_Creator.py` line 501 applies the last law of `LT.toml` to every branch.
- `Shaw2009mod` reads an undefined variable in this commit and is not used.

## What SHERIFS does its own way (left as published)
- **Scaling laws** (`lib/core/scalling_laws.py`, read). "Le2010" is Leonard (2010), Mw = log A + 3.983 for strike-slip; "WC1994" picks its regression by rake (every member here is strike-slip by its rule: 3.98 + 1.02 log A) and subtracts 0.13 on every single fault, nothing on linked scenarios; magnitudes are rounded to 0.1. The inversion and the single faults of the model use the OpenQuake forms (Leonard 2014, log A + 3.99; Wells and Coppersmith without the 0.13). Under "WC1994" a single trace is one 0.1 bin smaller in SHERIFS (a 100 km trace at 15 km: 7.1 against 7.2). Neither Leonard (2010), Wells and Coppersmith (1994) nor Hanks and Bakun (2008) is held as a PDF: the laws were checked against the code only.
- **Moment constant.** log M0 = 1.5 Mw + 9.1 in SHERIFS, 9.05 in our code and the inversion: 12 % in moment for the same slip budget.
- **Sampling.** `lib/file_writer/Source_Model.py` line 74 assigns the seed instead of calling the seeding function, so the seed is never applied. A branch is the mean of five runs on the same input (Pablo, 27 Nov: "Average 5 runs"); their spread is 1–2 % in N(≥ 6) on the tree branches and reached 12 % on one tornado row (`cr-25`, jump 10 km; 11 % in `cr-23`).

## Settings inherited from the Example file
We write only the keys listed above. Everything else in `sherifs_in.toml` is the Example's, among them the uniform spending of the slip, the resampling of the geometry and the rupture weightings (REVIEW_01, the list of values without a source). Our `dsr` 0.005 mm/yr is coarser than the Example's 0.0001 and was set for speed; its effect was not measured.
