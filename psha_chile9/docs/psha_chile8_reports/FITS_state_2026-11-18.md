# FITS state, 18 Nov: for the next FITS session

(Copy of the claude.ai project doc `psha_chile8_reports/FITS_state_2026-11-18.md`, placed here on 20 Nov so sessions can read it. Paths are psha_chile8 paths.)

B15 part 2 (the final run on 17g) is not run. Everything below was checked on catalogue 2026-11-17g through `drafts/fits/trial.py` (date "trial", outputs in `drafts/fits/trial/`, marked "trial, not used"). Decisions: DECISIONS, Statistics and Figures, lines tagged "(Pablo, 17 Nov, FITS)" and "(Pablo, 18 Nov, FITS)". Method and reasons: `fits/FITS.md` (sections 2, 4, 6, 10). Log: WORKLOG entries of 17–18 Nov "FITS".

## Done
- **Catalogue:** `gr.CAT = gr.current()` reads the row "frozen catalogue (final)" of `CURRENT.md`: `catalog/frozen/2026-11-17g/catalog_2026-11-17g.csv`.
- **`nn_family` check** against Zaliapin and Ben-Zion (2013): two fixes (seconds in the event times; no parent at t_ij ≤ 0). `fits/DECLUSTER.md` section 12.
- **Bootstrap:** whole `nn_family` clusters (`gr.fit(cl=)`, `run.clusters()`); large-event check with a negative binomial band (`gr.dispersion`, `gr.band`). Intervals of the interface units 1.3–2.9 times wider than with the event bootstrap; the (a, b) branches of IF will widen with them.
- **Completeness (instrumental), measured:** `table.auto` gives Mc(t) of the margin and of each segment (`table.SEG`: north 15–26° S, central-north 26–32° S, central 32–37° S, south 37–46° S; windows of 250 events, step 50, bootstrap 30), steps by the last-window rule with fix 1. On 17g, from Mw 5.0: margin and every class 5.0 from 1981, 5.1 from 1964; 26–17.6° S 5.0 from 1964; 32–26° S 5.0 from 1976, 5.2 from 1964; 37–32° S 5.0 from 1964; 45.6–37° S 5.0 from 1999, 5.2 from 1964. Written in `run.TABLE` and `run.SEG_INST` (`run.SEG_MC` maps units to series); `run.py` stops if the measurement differs.
- **Completeness (historical):** 7.0 from 1905, 7.5 from 1830, 8.5 from 1550, margin-wide. Checks by Hakimhashemi and Grünthal (2012) and Albarello et al. (2001) in `table.checks`, written by every run. Refs in `refs/catalogs/` (`albarello_2001.pdf`, `hakimhashemi_gruntal_2012.pdf`).
- **Fit floor:** Mw 5.0 for every unit; the crustal classes keep only the steps from 1976 on (`since=1976`; their table becomes 5.0 from 1981, 5.1 from 1976).
- **Declustering algorithms** (`fits/decluster.py`, ref `refs/catalogs/vanstiphout_2012_corssa.pdf`): `gk_family`, `gk_gruenthal_family`, `gk_uhrhammer_family`, `nn_family` (b of the catalogue 1.037, d_f 1.6); comparison only `gk`, `nn`, `nn_depth`. Reasenberg removed.
- **Interface fits on 17g (trial):** margin b 0.942 ± 0.024, N(≥ 8) 0.0369; 26–17.6° S 0.916, 32–26° S 0.920, 37–32° S 0.958, 45.6–37° S 0.947 ± 0.116; every check passes (`fits/FITS.md` section 4).
- **Figures** (style in DECISIONS, Figures; paper and support figures in `fits/FIGURES/<kind>/`, rows in FIGURES.md): `completeness/mc_time`, `historical`, `mc_maps`; `fits/fmd_interface_segments`, `fmd_classes`; `declustering/interface_margin_declustered`, `interface_segments_declustered`. Copied from the trial of 18 Nov (03:22); the final run rewrites them. `mc_maps` still needs a tidy layout (crowded longitude labels; the domain reaches 56° S where no node is measured). `run_declustered.py` no longer reads completeness tables on the declustered catalogues (fits them on the tables of the full catalogue). Test and exploration figures stay in `drafts/fits/` (not committed).

## Left, in order
1. **In-slab and crustal fits** on the new tables and the new style. Start from `fits/FIGURES/fits/fmd_classes.png` (drawn by the trial, not reviewed with Pablo). Open there: intermediate in-slab fails the large-event check (old magnitudes before 1964); the in-slab b bends below Mw 5.8 (CAT, 18 Nov: not magnitudes; FITS: not weights); Jujuy nest b 1.16 on 17g (1.23 on 17f); crustal own b against family b (forearc 0.92 and arc 1.05 could hold their own; backarc, Patagonia cannot); the crustal table now starts at 1981 for Mw 5.0.
   - **Method to try first (Pablo, 18 Nov):** b by penalized maximum likelihood with the b of a tectonic super-zone as prior, as in ESHM13 (Woessner et al. 2015) and ESHM20 (Danciu et al.), after Johnston et al. (1994) / EPRI CEUS-SSC (2012); to check in the papers. Super-zones: the crustal family for the four crustal classes (replaces the fixed family b), the in-slab family for shallow, intermediate and the nest, the margin for the four interface segments. Prior width from the scatter of b within the super-zone, as ESHM does (to confirm). Other methods tried on the margin (trial, `drafts/fits/alt_methods/`): b = 1 fixed, penalized ML with a trial prior 1.0 ± 0.1, two-branch line (ΔAIC +0.8); Kijko–Sellevoll (1989, 1992) not tried, the candidate for the in-slab excess of large events before 1964. Trap: profile lnL over b with the magnitude-error weight held at one b (`bw`).
2. **Declustered fits** of all units with the four algorithms (`run_declustered.py`), and the scoring for the co-authors (b against b-positive, Poisson test, great mainshocks kept).
3. **Pad tables** (`run_pad.py`).
4. **The final run (B15 part 2) and the CURRENT and DATA lines:** fits, declustered fits, table, pad, declustered catalogues, "catalogue the fits and models are built on" → 17g; DATA rows; WORKLOG with b, N(≥ 6), N(≥ 7), Mmax, corner per unit against 16f; note for IF, IS and CR.
5. **B16** focal mechanisms and class shares per cell on the final catalogue (`model/mechanisms/npd.py`).
6. **C16** in-slab depth cells on the final catalogue with the C15 class-weight method (`model/inslab/depth.py`, `run.py`, `options.py`).

## For IF, IS and CR (after the final run)
- **IF:** interface fits change through the measured tables and the cluster bootstrap: (a, b) branches wider; segment b 0.916–0.958; the south segment's Mw 5.0 from 1999. The fitted recurrence of Mw ≥ 9 on 45.6–37° S (about 1 150 years) is far longer than the paleoseismic interval of 1960-type events (about 300 years, Cisternas et al. 2005, to check): a case for the geodetic branch. Arica 1868 stays outside every segment.
- **IS:** in-slab refit pending (item 1); the nest b moved with CAT's deep-event conversion.
- **CR:** crustal refit pending (item 1); the crustal table now 5.0 from 1981; family b about 1.00 on 17g.

## Addendum, 18 Nov (later): in-slab and crustal reviewed, figures consolidated
- Item 1 of "Left" done: in-slab classes fitted from 1964 (DECISIONS, Statistics; FITS.md section 5); crustal classes keep the family b (DECISIONS). Interface unchanged.
- Class figure (`fmd_classes`) final style (`fits/FIGURE_STYLE_fmd.md`): domain maps read `data/class_domains_2026-11-18.geojson` (`fits/domains.py`).
- Still left: items 2–6 (declustered fits and scoring, pad tables, final run; B16; C16). Notes sent: `2026-11-18_FITS_to_IS.md`, `2026-11-18_FITS_to_CR.md` (events outside the source grids).
