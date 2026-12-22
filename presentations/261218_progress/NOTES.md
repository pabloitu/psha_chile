# 261218 deck: progress and papers, for my supervisor

Preamble copied from `../261215_bravo/pres.tex` (foot line now: Model, Results, Proposal). 8 main slides, 3 backup. Numbers and paths in the `\note{}` of each slide.

- Compile from this folder: `pdflatex pres.tex` twice.
- Figures in `figures/` are JPEG copies (quality 88) of the final runs, unchanged except `crustal_faults_top.jpg` (top two panels of `haz-27/figs/crustal_faults.png` with its site labels):
  - catalogue: `cat-46/figs/map_mw`, `mw_relations`; `cat-47/figs/sections/section_30.30S`; `stats-28/figs/mc_time`
  - model: `stats-28/figs/fmd_classes`, `if-13/figs/geometry`, `is-10/figs/pattern_nn`, `gmm-08/figs/ranks_inslab`, `haz-27/figs/tornado_matrix`, `cr-28/figs/mf_map`
  - results: `haz-28/figs/grid/proposed_PGA_475`, `haz-27/figs/shares/contribution_proposed` and `contribution_csn_exact`, `haz-29/figs/disagg/huasco_coast_PGA_475` and `calama_PGA_475`, `haz-27/figs/curves/proposed/`
  - `fig3_bridge.png` and `logo_gfz.png` copied from `../261215_bravo/figures/` (csn-02 on haz-22).

Changes (18 Dec, later):
- `figs/deck_figs.py` draws `haz_map_pga475.png` (the deck reads its JPEG copy `haz_map.jpg`; colour scale ends at the largest value, 1.49 g), `paperB_south.png` and `csn_sites.png`, from haz-27 / haz-28 tables, `trials/fixes_haz/faults_in_maps/with_without_haz28.csv` and the gray basemap. Run from this folder: `python figs/deck_figs.py`.
- `cascade_huasco.png`: left panel of `../261215_bravo/figures/site_Huasco_coast.png`.

## Ground-motion figures (18 Dec): `figures/gm_*.png`

Drawn by `figs/gm_figs.py` (`python figs/gm_figs.py`, psha9 environment), all from the stored files of `gmm-08`; the run folder is only read. PNG, 200 dpi, 13.33 in wide, no text below 18 pt, in the style of the earlier decks' ground-motion figures. Not yet in `pres.tex`; `gm_ranks.jpg` and `gm_inslab_montalva.png` are the deck's own and untouched.

Models shown: the ones the rule keeps on Mw ≥ 6.5 (interface Parker 2020, Abrahamson & Gülerce 2020, Zhao 2016, and Kuehn 2020 marked `*`: kept by the rule, in the hazard only as a sensitivity row; in-slab Parker 2020, Zhao 2016) and one model not kept per class: interface Idini 2017, the last of the ranking on Mw ≥ 6.5; in-slab Montalva 2017 (Pablo, 18 Dec; p_best 0.04, just under the threshold). The ranking shows the ten screened models; the crustal check all seven candidates. Name in colour: in the model. Positive residual: the model predicts too low.

| File | Its one message | Run |
|---|---|---|
| `gm_data.png` | The records: interface 530 events / 5298 records, in-slab 384 / 4968, crustal 52 / 383; of Mw ≥ 6.5 only 38, 10 and 5 events, and almost nothing nearer than 30 km. | `gmm-08` (`records.csv`) |
| `gm_rank.png` | On Mw ≥ 6.5 four interface models (p_best 1.00, 0.27, 0.18, 0.07) and two in-slab models (1.00, 0.23) pass the 0.05 threshold; everything else is at 0.04 or below. | `gmm-08` (`tables/select_boot.csv`) |
| `gm_bias.png` | On Mw ≥ 6.5 the kept models sit within about 0.2 of zero at the three periods; Idini 2017 predicts the interface too high (−0.70 / −0.78 / −0.34); Montalva 2017 in-slab is +0.20 / +0.20 / +0.11 with wide intervals. | `gmm-08` (`model_table.csv`, `terms_*.csv.gz`) |
| `gm_between_within.png` | The summary at PGA: the bias is a between-event matter and a small-event matter. All events: Parker +0.41 / +0.47 (interface / in-slab), Zhao −0.08 / −0.43; on Mw ≥ 6.5 the kept models are within 0.03 of zero (Kuehn +0.15), Idini −0.70, Montalva in-slab +0.20. Within an event the scatter is the same for every model (sd 0.56–0.64). | `gmm-08` (`terms_*.csv.gz`; bias from `model_table.csv`); event means and record minus event mean computed here |
| `gm_between_within_trends.png` | The same two parts against their variable: bias per Mw band, and within-event residual against distance on Mw ≥ 6.5 (panels 1 and 3 of `gm_trends_*`, both classes in one figure). | `gmm-08` (`trends_bins.csv`) |
| `gm_llh.png` | The other score of the ranking: LLH of the kept models 1.4 to 1.9 at every period; Idini up to 2.4 on the interface; Montalva in-slab 1.80 to 1.87 against 1.40 to 1.61 for the two kept. | `gmm-08` (`model_table.csv`) |
| `gm_set.png` | The model's sets are unbiased within the 90 % interval in every magnitude band: interface +0.01 / −0.07 / −0.06 on 38 events; in-slab +0.03 / −0.09 / −0.17 on 10 events (SA 1.0 just holds), +0.09 / −0.02 / +0.02 on Mw ≥ 6.0. | `gmm-08` residuals, computed here with `select.set_bias`; the rule's own sets reproduce `tables/select_steps.csv` exactly |
| `gm_dist_interface.png` | Interface, PGA against rupture distance: on Mw ≥ 6.5 Parker is flat beyond 30 km and the other kept models rise from −0.2 to −0.5 at 30–45 km to +0.2 to +0.4 beyond 200 km; under 30 km all predict too high (Parker −0.20, Abrahamson & Gülerce −0.44, Kuehn −0.47, Zhao −0.72), the stated limitation. Idini drifts from −0.35 to −0.92 with distance. The all-events lines differ from the Mw ≥ 6.5 ones: the small events drive them. | `gmm-08` (`terms_interface.csv.gz`), bias per bin computed here with `residuals.bias` |
| `gm_dist_inslab.png` | In-slab, PGA against hypocentral distance: on Mw ≥ 6.5 Parker and Zhao are within 0.15 of zero beyond 100 km and too low at 80–100 km (+0.38, +0.91); no Mw ≥ 6.5 bin under 80 km (fewer than three events). Montalva on Mw ≥ 6.5 is +0.71 at 80–100 km and +0.02 to +0.40 beyond. All events: Zhao falls to −0.72 at 200–300 km, Parker stays +0.3 to +0.8, Montalva is −0.63 at 30–60 km (predicts about 1.9 times too high near the source) and within 0.2 of zero beyond 80 km. | `gmm-08` (`terms_inslab.csv.gz`), bias per bin computed here |
| `gm_trends_interface.png`, `gm_trends_interface_sa10.png` | Interface trends at PGA and SA(1.0). At PGA the misfit of Parker, Abrahamson & Gülerce and Kuehn is below Mw 6.5 (+0.3 to +0.6) and gone above Mw 7; Idini is −0.6 to −0.85 at all magnitudes; the event term rises with depth for the models without a depth term (+0.63 at 40–60 km). | `gmm-08` (`trends_bins.csv`); site term per Vs30 bin computed here from the stored station terms |
| `gm_trends_inslab.png`, `gm_trends_inslab_sa10.png` | In-slab trends: Parker and Zhao approach zero bias toward Mw 6.5 from opposite sides (+0.5 and −0.5 at Mw 5); Montalva is within 0.25 of zero at every magnitude at PGA. | `gmm-08` (`trends_bins.csv`); site term computed here |
| `gm_sigma.png` | Variability at PGA, all events: the data's total σ (0.83–0.92) is above the model's (0.66–0.83) for every model but Montalva 2017 in-slab (0.83 against 0.84). | `gmm-08` (`model_table.csv`) |
| `gm_z_interface.png`, `gm_z_inslab.png` | Normalised residuals on Mw ≥ 6.5: the kept models follow N(0, 1) (sd 0.91–1.11 interface, 0.77–0.97 in-slab); Idini is shifted by −0.5 to −0.95, Montalva in-slab by +0.2 to +0.4. | `gmm-08` (`terms_*.csv.gz`, `model_table.csv`) |
| `gm_scaling.png` | Where there are no records: median PGA at 25 km against Mw. At Mw 9 the models span 0.70 g (Abrahamson & Gülerce) to 1.26 g (Kuehn), Idini 0.41 g; ten records of six events lie nearer than 30 km. | `gmm-08` settings and records; medians computed here with `residuals.evaluate` (the run's scaling scenario) |
| `gm_crustal.png` | Crust: a bias check only, 52 events (5 of Mw ≥ 6.5), no ranking. At PGA the four models of the set predict low by +0.17 to +0.49; Akkar 2014 and Bindi 2014 by +0.7 to +0.8; Arteta 2023 +0.12. | `gmm-08` (`model_table.csv`, `terms_crustal.csv.gz`) |
