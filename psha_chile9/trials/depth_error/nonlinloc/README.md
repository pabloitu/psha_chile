# NonLinLoc depth errors for the Potin catalogue (trial, not used)

Side result of CAT_04 (21–22 Nov 2026). The catalogue (`runs/catalog/cat-11`, classes `cat-12`) does not use it: Potin depths keep the D-CAT-14 table σ. Kept for the question to Sergio Ruiz (`note_sergio.md`).

## What it is
Potin's own picks (arrival-time release, `potin_arrivals/`, doi 10.5281/zenodo.13173435) relocated with NonLinLoc (Lomax et al. 2000) in Potin's own six 3D models (`tomo/`, doi 10.5281/zenodo.13146424), the depth error σ_z = √CovZZ of the location PDF (sippl_2018 p. 5; riedelhornig_2026 p. 3). NonLinLoc is not ours: github.com/alomax/NonLinLoc, commit 3eb0c1e (4 Nov 2026), v7.1.07, GNU GPL v3, built unchanged with cmake (`nll_src/`, `build_cmake.log`, `build_make.log`; binaries in `nll_src/src/bin`).

## Steps (in order)
1. `prep.py`: station grids and picks per model window (event in the window with the closest centre latitude; at least 4 picks), `nll/<window>/picks.obs`, `nll/potin_events.csv`; Grid2Time control files `nll/<window>/gt_P.in`, `gt_S.in` (time grids in `nll/<window>/time/`, about 12 GB; rerun Grid2Time after a move, the control files hold absolute paths).
2. `run_nll.sh <pass> <default|pick|ls2022> [yes|no]`: one NLLoc pass, chunks of 3000 events, 8 processes; control files by `nlloc_in.py`; `yes` adds the station corrections `nll/delays_<window>.txt`.
3. `delays.py <pass>`: station corrections (LOCDELAY) from a pass.
4. Passes run: p1 default (LOCGAU 0.2, LOCGAU2 0.02 0.05 2.0, NonLinLoc sample file), p2 = p1 + corrections, p3 pick errors only, p4 Lomax and Savvaidis 2022 setting (LOCGAU 0.05, LOCGAU2 0.02 0.02 1.0, Zenodo 13693145 control file) + corrections. p4 is the referenced one.
5. Other error methods tried, not used: `linear.py` (formal linearized covariance), `bootstrap.py` (picks resampled).
6. `compare.py`: every method scored against GCCEL, Riedel-Hornig and Sippl 2018 (`../sippl_2018/`): `compare_scores.csv`, `compare_matched.csv`, `sigmas.csv`.
7. `fig_note.py`: the figure of the note.

## Results
`../RESULTS.md` (all rounds), `potin_table_vs_nll.csv` (cat-11 Potin depths: table σ and NonLinLoc p4 σ), `note_sergio.md`.

## Limits
σ is the error of the NonLinLoc hypocentre (median 2–3 km deeper than Potin's in every depth range); the published tomography is labelled "version 2019" (catalogue 2024), not checked to be the final model; Riedel-Hornig is not independent (NonLinLoc on the same model).

## Not done
- Events in the 4° overlaps of neighbouring model windows located in both windows (each event is located only in the window whose centre is closest); it would show how much σ_z depends on that choice.

## Alternative catalogue (CAT_5, 26 Nov)
`potin_nll_events.py` writes `data/raw/catalog/potin_2026-11-26_events.csv` (p4 depths and σ); built as `runs/catalog/cat-24` / `cat-25` (final recipe, against `cat-22` / `cat-23`; a tornado row, Pablo 27 Nov) with `PSHA9_CATALOG_ALT=catalog_nll.yaml`; `cat-19` / `cat-21` (against `cat-18` / `cat-20`) superseded.
