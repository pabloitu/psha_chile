# GROUND_MOTION: records, residuals, the choice rule and the ground-motion sets

Method note for the residual run `runs/gmm/gmm-04` (11 Dec 2026, on the final catalogue `cat-27`; the rule in code, `src/psha9/gmm/select.py`; `gmm-03` on `cat-23` before it gave the same records and sets) and the sets of `config/model.yaml` `gmm` (`proposed`, the model; `csn_exact`, the comparison) used from `haz-08`. Rules: D-GMM-01 to 05 and the ground-motion parts of D-LT-07, D-LT-09, D-HAZ-01 in `orchestration/DECISIONS.md`. Settings: `config/gmm.yaml` (records, candidates, scores), `config/model.yaml` `gmm` (sets, weights, truncation), `config/hazard.yaml` (`gmm_union`, `gmm_rows`). Code: `src/psha9/gmm/` (`records.py`, `residuals.py`, `decomp.py`, `scores.py`, `run.py`, `gsims.py`, `sets.py`, `oqrun.py`). Reports: `orchestration/GMM.md`, Reports GMM_01 (2 Dec) and GMM_02 (5 Dec) with their addenda.

## 1. Method

### Records
The records are the Chilean strong-motion flatfiles of Bastías et al. (bastias_2026; PDF held, not read by this session): 6 679 events and 43 050 records, RotD50 spectra. Each flatfile event is matched to our catalogue in two passes: the nearest catalogue event within 90 s and 150 km; for the rest, within 330 s, 50 km and |ΔMw| ≤ 0.3. Magnitude, hypocentre, mechanism and class come from the catalogue; distances, spectra, Vs30 and the station's H/V data from the flatfiles. Where the flatfile holds the same station twice for one event, the entry closest in time is kept. An event whose flatfile and catalogue Mw differ by 0.5 or more, with either at 5.5 or above, is dropped.

The class of a record is the class of its event's largest class weight in the catalogue. Events with split weights are kept: they carry 3 887 of the 5 292 interface records. Records are kept from Mw 5.0 and Rrup ≤ 300 km. A spectral ordinate is used only up to the period 1 / (1.25 f_lc), where f_lc is the record's low-cut filter. What remains (`selection_counts.csv`):

| class | events | records | events Mw ≥ 6.0 | events Mw ≥ 6.5 |
|---|---|---|---|---|
| interface | 529 | 5 292 | – | 37 |
| in-slab | 384 | 4 968 | 36 | 10 |
| crustal | 52 | 383 | – | 5 |

The flatfiles do not give rupture geometry, so it is built from the catalogue:
- the mechanism's plane, or else a default dip and rake (interface 20°/90°, in-slab 45°/−90°, crustal 90°/0°);
- the width from a scaling relation (Thingbaijam interface, Strasser intraslab, Wells–Coppersmith 1994 crustal);
- crustal rx and ry0 from a planar surface through the hypocentre with the mechanism's strike (rx = −rjb and ry0 = rjb without a strike).

Site terms:
- Idini 2017 takes its soil class from the station's H/V peak and Vs30;
- the backarc flag comes from the arc polygon (`data/raw/shapes/crustal_classes.geojson`);
- Z1.0 and Z2.5 are left to each model's default (−999).

Scores use only the records that every candidate can evaluate.

### Candidates
17 models per subduction class, run through OpenQuake 3.26:
- Abrahamson–Gülerce 2020 (global, SAM);
- Parker et al. 2020 (global, SA with saturation region SA_S);
- Kuehn et al. 2020 (global, SAM);
- Montalva 2016 and 2017;
- Idini 2017;
- Youngs 1997;
- Zhao 2006 and 2016;
- Abrahamson et al. 2015;
- Si et al. 2020;
- Arteta et al. 2021;
- Atkinson–Boore 2003;
- Contreras & Boroschek 2015.

Crustal: the four NGA-West2 models (ASK14, BSSA14, CB14, CY14), Arteta et al. 2023 (`ArtetaEtAl2023_Vs30`), Akkar et al. 2014 and Bindi et al. 2014. Flags in `config/gmm.yaml`, carried as columns only:
- superseded by a later model of the same group (Montalva 2016, Zhao 2006, Abrahamson 2015);
- congress paper, not peer reviewed (Contreras & Boroschek).

None of the candidate papers was read except contreras_boroschek_2015 and parker_2020 (pp. 26, 31–32). All other model descriptions here are of the OpenQuake implementations.

### Residuals
The residual is r = ln(observed / predicted), at PGA and SA 0.1, 0.2, 0.5, 1.0 and 2.0 s. A negative bias means the model predicts too high. For every model, class and period, r is split with crossed random effects (Abrahamson and Youngs 1992, no PDF; Al Atik et al. 2010, not in REFERENCES): r = c + δB + δS2S + δWS.
- c is the overall bias.
- δB is the event term, δS2S the station term (stations repeat across events) and δWS the within-event rest.
- The fit is by EM with conditional variances. The standard error of c is 1/√Σ nₑ/(φS2S² + φSS² + nₑτ²).
- The data's τ, φS2S and φSS are compared with the model's own σ.

Trends checked:
- c + δB per Mw band;
- δB against depth;
- δWS against Rrup and Rhypo per Mw band, and against Vs30;
- z = r/σ against N(0, 1).

What the decomposition shows (`stats.csv`):
- Interface, all events: data σ 0.84–0.92 against model σ 0.66–0.88. The excess is in τ.
- Interface, Mw ≥ 6.5: data σ 0.70–0.78, about equal to the models' (z standard deviation 0.9–1.1).
- About 90 % of the events are Mw 5–6.5, where the data's σ is 20–35 % above the models'. Mw ≥ 6.5 drives the hazard, and there the two agree.
- Near the source (< 60 km) on the interface, every model predicts too high at SA 1.0 s (−0.17 to −0.75; every set about −0.35 to −0.40). Because every model shares it, this is a limitation, not a selector.

### Scores
Three scores per model, class and subset (all events, Mw ≥ 6.0, Mw ≥ 6.5):
- the log-likelihood LLH, −(1/N) Σ log2 g(x_i) (scherbaum_2009 eq. 1, p. 3235);
- the Euclidean distance-based ranking EDR (kale_2013 eq. 11, p. 1075), computed but not used in the rule (Pablo, 11 Dec; see below);
- |c|.

Each score is ranked at PGA, SA 0.2 s and SA 1.0 s (the mapped periods), and the ranks are averaged into a mean rank. 1 000 resamples of whole events give the interval of the mean rank. p_best is the share of resamples in which a model's mean rank is at least as good as the best model's.

### The choice rule (D-GMM-01)
One rule for every subduction zone, with no free choice of the set size:
- **R1 (screen).** The following are out before ranking:
  - models superseded by a later model of the same group (Montalva 2016, Zhao 2006, Abrahamson 2015);
  - the global version where the South America version is kept;
  - papers not peer reviewed.

  These are criteria 2 ("not published in an international peer-reviewed journal") and 4 ("superseded by more recent publications") of Cotton et al. (cotton_2006 p. 139), as the CSN also applies them (bravo_2026 p. 88).
- **R2 (scores).** On Mw ≥ 6.5, rank the screened models by LLH and |bias| at PGA, SA 0.2 and SA 1.0, average the six ranks, and keep the models with p_best ≥ 0.05. EDR was dropped (Pablo, 11 Dec: "remove kale and akkar criteria. It is not cited too much and doesnt sounds a standard criterion in practice"); the sets do not change (`trials/gmm_sets/no_edr.py`): interface p_best Parker 1.00, AG20 0.27, Zhao 0.20, Kuehn 0.04, Montalva 0.04; in-slab Parker 1.00, Zhao 0.23 (on Mw ≥ 6.0 Zhao 1.00, Parker 0.30).
- **R3 (bias).** The equal-weight set's 90 % bias interval must hold zero on Mw ≥ 6.5 and on its Mw bands, at PGA, SA 0.2 and SA 1.0. If the set fails, drop the kept model with the lowest p_best and test again. Near-source bins are reported, not used to choose.

Mw ≥ 6.5 chooses because those events drive the hazard and there the data's σ matches the models'. The rule is the same on Mw ≥ 6.0 for the in-slab (36 events against 10); the extra step of R3 was added for that case.

Result (`trials/gmm_sets/screened_boot.csv`, `set_bias.csv`):

| zone | model | p_best, Mw ≥ 6.5 | bias PGA / SA 0.2 / SA 1.0, Mw ≥ 6.5 |
|---|---|---|---|
| interface | Parker 2020 SA (SA_S) | 1.00 | +0.05 / +0.06 / −0.16 |
| interface | Abrahamson–Gülerce 2020 SAM | 0.14 | +0.07 / +0.06 / −0.03 |
| interface | Zhao 2016 | 0.25 | +0.02 / −0.17 / +0.20 |
| interface, out | Kuehn 2020 SAM | 0.03 | +0.18 / +0.24 / −0.01 |
| interface, out | Montalva 2017 | 0.04 | −0.33 / −0.29 / −0.36 |
| interface, out | Youngs 1997 | 0.03 | −0.38 / −0.32 / −0.42 |
| in-slab | Parker 2020 SA (SA_S) | 1.00 | +0.03 / −0.08 / −0.16 |
| in-slab | Zhao 2016 | 0.17 | +0.02 / −0.10 / −0.18 |
| in-slab, out | Abrahamson–Gülerce 2020 SAM | 0.00 | +0.37 / +0.29 / −0.19 |
| in-slab, out | Montalva 2017 | 0.01 | +0.20 / +0.20 / +0.11 |

Set bias on Mw ≥ 6.5 (90 % interval):
- interface set: +0.05 ± 0.13 / −0.02 ± 0.14 / 0.00 ± 0.10;
- in-slab set: +0.03 ± 0.16 / −0.09 ± 0.16 / −0.17 ± 0.18.

On Mw ≥ 6.0 the in-slab rank step keeps Zhao 2016, Parker SA and Idini 2017. That set fails R3 at SA 0.2 s (−0.15 ± 0.12). Without Idini it passes (+0.10 / −0.01 / +0.02), so the in-slab set is the same either way.

### Montalva 2017
Montalva 2017 is out of both families.
- **Interface.** It predicts too high on Mw ≥ 6.5 (−0.33 / −0.29 / −0.36; 9th; p_best 0.04).
- **In-slab.** On the 29 events recorded within 60 km, its PGA bias is −0.63 ± 0.20, about 1.9 × too high. Youngs 1997 (−0.01), Zhao 2016 (+0.06) and Idini 2017 (−0.17) fit within one standard error.
  - Within 100 km it fits (−0.07 ± 0.08).
  - At Fray Jorge coast, Montalva 2017 alone gives 1.87 g in-slab PGA at 475 yr. 89 % of that comes from hypocentral distances under 50 km, where no in-slab record lies (the closest is 31 km).
  - In `haz-07` it raises the total there by 37 % alone.

### Parker 2020, South America
OpenQuake's Parker 2020 has two South America saturation regions. The paper sets a southern constant for intraslab earthquakes in "the southern part of South America, namely, Chile", with larger short-period motions than in the north (parker_2020 p. 31). The interface constant of the south rests on 13 events (p. 32). The magnitude breaks are interface 8.5 / 8.6 and intraslab 7.30 / 7.25 for SA_N / SA_S (Table 4.1, p. 26).

Chile is therefore SA_S along the whole margin. SA_S over SA_N is 2.1–2.3 × in-slab at PGA and 1.00–1.01 on the interface. Our in-slab residuals support SA_S: with SA_N the bias would be about +0.8. The exact boundary follows Campbell 2020, which is not read; it does not matter here, since the whole model lies in Chile.

### The sets (D-GMM-01 to 04)
`proposed` is the model:

| family | models | weights |
|---|---|---|
| interface | Parker 2020 SA (SA_S), Abrahamson–Gülerce 2020 SAM, Zhao 2016 | 1/3 each |
| in-slab | Parker 2020 SA (SA_S), Zhao 2016 | 1/2 each |
| crustal | ASK14, BSSA14, CB14, CY14 | 1/4 each |

The weights are equal (D-LT-04): nothing in the scores asks for others.

The crustal set is not ranked. Our crustal records (52 events, 5 of Mw ≥ 6.5, none within 60 km) cannot test the distances that set the crustal hazard. On them the NGA-West2 models predict too low at SA 0.2 s: ASK14 +0.32 / +0.45 / −0.04, BSSA14 +0.49 / +0.56 / +0.10, CB14 +0.20 / +0.42 / −0.08, CY14 +0.17 / +0.33 / −0.07. Patagonia is active crust.

`csn_exact` is the CSN's Table 27 exactly (bravo_2026 p. 105):
- interface: Contreras & Boroschek 2015, Idini 2017, Montalva 2017, Youngs 1997, Zhao 2016 at 0.2 each;
- in-slab: Contreras & Boroschek 2015, Montalva 2017, Youngs 1997 at 0.34 / 0.34 / 0.32;
- crustal: Arteta et al. 2023 at 1.0.

It is a comparison, not a branch (D-GMM-03). Its interface set's bias on Mw ≥ 6.5 is −0.34 / −0.41 / −0.21, so it predicts too high. The report gives no model versions; OpenQuake defaults were taken. The weights are written in the set (`weights:`), and `sets.weights` checks their count and sum.

### Contreras & Boroschek 2015 as a local model
The model is not in OpenQuake, so it is coded as a local model in `src/psha9/gmm/gsims.py`, in two classes (interface, in-slab).
- **Equation:** eq. 1 (contreras_boroschek_2015 p. 7), log10 Y = C1 + C2 Mw + C3 H + C4 R − g log10 R + C5 Z, with R = √(Rrup² + Δ²), Δ = C6·10^(C7 Mw) and g = C8 + C9 Mw.
- **Distance:** Rrup for Mw ≥ 6 and Rhypo below (p. 4).
- **Coefficients:** separate sets above and below Mw 6.5 (Tables 1–4, p. 8). σ is the published total, converted to ln.
- **Periods:** PGA and 0.04–2 s, interpolated in log period. Outside that range the code raises an error.
- **Tests** (`tests/test_gsims.py`): eq. 1 by hand; readings of Fig. 6 and Fig. 9 within 20 %.
- **Paper inconsistency:** the interface curve of Fig. 9 reads 10–20 % above eq. 1 near the source. The tests use Fig. 6, which matches eq. 1.

Its site term is Z = 0 (rock) for Vs30 ≥ 900, else soil (D.S. 61, p. 7). At our Vs30 800 (D-HAZ-01) it therefore counts as soil, which raises its median by 10^C5, about × 1.6–2.2, against the CSN's 900 (rock). This is stated, not changed. Under its own rule 84–89 % of the records are soil.

OpenQuake jobs that use it run through `python -m psha9.gmm.oqrun job.ini`, which registers the model in the workers; `hazard/remote.py` does this. Its residuals in `gmm-03`: 13th on interface Mw ≥ 6.5 (−0.36 / −0.51 / −0.19).

### Arteta et al. 2023 (flag)
Arteta 2023, the CSN's crustal model, gives 0.57–0.82 g PGA at 475 yr at Concepción, Valdivia, Pucón, Puerto Montt, Punta Arenas and Puerto Williams, where the NGA-West2 models give 0.05–0.33 g. In the OpenQuake implementation three properties add up:
- σ 0.88, against 0.63–0.65 for ASK14;
- no magnitude saturation: at M 8.5 and 5 km, 0.66 g against 0.43 g;
- slow decay at large magnitude: at M 8 and 100 km, 0.13 g against 0.06 g; at 200 km, 0.07 g against 0.02 g.

The long southern fault sources (Liquiñe–Ofqui, Magallanes) bring out all three, far from the traces. Our crustal records (Mw ≤ 7) cannot test this; on them Arteta 2023 is unbiased (+0.12 / +0.06 / −0.04). The paper (arteta_2023, not in REFERENCES) is not read, so its stated magnitude and distance range is not checked.

Arteta 2023 is never in our tree. It stays in `csn_exact`, flagged "out of range for long ruptures". The CSN comparison is shown twice: as published, and with the NGA-West2 crustal models (set `csn_nga`).

### σ and truncation
Each model's own σ is used. The ground motion is truncated at 3σ (`gmm.truncation`) until the co-authors set it (D-GMM-05).

### How the hazard runs read the sets
The trees run every model of `gmm_union` (`proposed`, `csn_exact`, `csn_nga`) once. Each set is then read out of the realizations with its own weights (`hazard/post.py:pick`, `gmm.sets.weights`), and the families are combined in rate space (D-LT-03).

Ground-motion tornado rows against `proposed` (D-LT-09):
- the CSN's subduction models with NGA-West2 crustal (`csn_nga`);
- the GEM South America set;
- the old fitted set, for the record;
- each model of `proposed` alone (`hazard/tables.py`, read from the tree's realizations).

### Effect
PGA 475 yr, the old set `fit` → `proposed`, read from `haz-07` with the full trees (`trials/gmm_sets/haz07_proposed.csv`):

| site | fit | proposed |
|---|---|---|
| Fray Jorge coast | 1.61 g | 1.49 g |
| Huasco coast | 1.47 g | 1.51 g |
| La Serena | 1.03 g | 1.22 g |
| Calama | 0.60 g | 0.92 g |
| Arica | 0.51 g | 0.67 g |
| Santiago centro | 0.50 g | 0.67 g |

The interface family changes by −5 to +7 %. The inland rises come from the in-slab family, where Parker SA replaces Abrahamson 2015 and Youngs 1997. Over the 25 sites, the median ratio to `fit` is 1.10 at PGA, 1.14 at SA 0.2 s and 1.03 at SA 1.0 s (local single-branch jobs, `hazard_ratios.csv`).

### Residuals by distance (`gmm-04`, GMM_03 task 7)
`tables/resid_distance.csv`, `figs/resid_distance_<class>.png`: δWS and c + δB + δWS of each model of `proposed` (terms of the all-event decomposition) in Rrup bins 0–30, 30–45, 45–70, 70–120, 120–200, > 200 km, at PGA, SA 0.2, SA 1.0, for all events, Mw ≥ 6.5 and Mw ≥ 7, with event-bootstrap standard errors.
- **Interface.** Within 45 km, Mw ≥ 6.5 (14 events, 49 records), the crossed bias of each model (PGA / SA 0.2 / SA 1.0, 90 %): Parker −0.01 ± 0.22 / −0.07 ± 0.26 / −0.33 ± 0.13; AG20 −0.24 ± 0.23 / −0.21 ± 0.26 / −0.28 ± 0.17; Zhao 2016 −0.52 ± 0.19 / −0.75 ± 0.29 / −0.37 ± 0.20; the set −0.26 ± 0.21 / −0.34 ± 0.26 / −0.30 ± 0.17. Zhao predicts about 1.7–2.1 × too high near the source at PGA and SA 0.2; Parker fits at short periods. At SA 1.0 every model predicts too high there (the limitation already stated). Within-event δWS shows Zhao's shape: −0.16 to −0.17 under 45 km, +0.3 beyond 200 km (Mw ≥ 6.5, total).
- **In-slab.** Under 45 km there are 8 records on 7 events, all below Mw 6.5 (set −0.96 ± 0.66 at PGA); at Mw ≥ 6.5 the nearest records are 45–70 km (2 events). The data cannot choose between Parker and Zhao at the distances of the coastal in-slab hazard.
- **The rule** has no distance band, so the sets stand. A band Rrup < 45 km in R3 would drop Zhao 2016 from the interface set at PGA and SA 0.2 (it is the lowest p_best of the three); at SA 1.0 no set passes there. Pablo (11 Dec): "Keep the rule"; without Zhao on the interface the coastal hot spots would fall by 3–4 % and inland sites rise by up to 7 % (`trials/gmm_sets/without_zhao.*`). The near-source over-prediction is stated as a limitation.

### Stated in the paper
- Kuehn 2020 SAM is borderline on the interface: p_best 0.041–0.051 over five bootstrap seeds (`gmm-04` `tables/stability.csv`); the seed is fixed at 2 (Pablo, 11 Dec). In the set it would add about 8 % to the coastal interface hazard.
- Under 45 km on Mw ≥ 6.5 the interface set predicts too high (−0.26 / −0.34 / −0.30), Zhao 2016 most (`gmm-04`); the rule tests magnitude bands, not distance.
- The data's σ exceeds the models' below Mw 6.5. Above it they agree, and the models' σ is used.
- Near the source, every interface model predicts too high at SA 1.0 s.
- The crustal set rests on the literature, not on Chilean records.
- Arteta 2023 is outside its data for the long southern ruptures.
- Contreras & Boroschek counts as soil at Vs30 800.

## Tried and not used
Entries in `docs/methods/TRIED_AND_DROPPED.md`:
- 95: the equal-weight "1R" set chosen without residuals.
- 96: Arteta et al. 2023 as the crustal model.
- 97: a bias limit on each model.
- 98: superseded and congress-paper models in the sets.
- 99: the old fitted set, ranked on all events by LLH and EDR.
- 100: the fit-6.5 set, ranked on Mw ≥ 6.5 without a bias score.
- 101: Montalva 2017 in the subduction sets.
- 102: the in-slab set chosen on Mw ≥ 6.0, with Idini 2017.
- 103: Parker 2020 with the SA_N constants.
- 104: the CSN's set as the model's set.
- 105: ranking the crustal models on Chilean records.

## 2. Rules

### Flags
**Description and code disagree**
1. Closed (`gmm-04`): R1–R3 are coded in `gmm/select.py` (`screen`, `choose`, `set_bias`), settings `config/gmm.yaml` `select`; outputs `tables/select_boot.csv`, `select_steps.csv`, `sets.csv` (column `same_as_model`).
2. Closed (`gmm-04`): on `cat-27` the 10 643 records, their event match, class, Mw, depth and split flag are identical to `gmm-03` on `cat-23`.
3. Closed: the bands are set in `config/gmm.yaml` `select` (interface Mw ≥ 6.5, 6.5–7.5, ≥ 7.5; in-slab Mw ≥ 6.5, check on Mw ≥ 6.0 with 6.0–6.5 and ≥ 6.5).
4. κ of the EDR is fitted the wrong way round (moot since EDR left the rule, 11 Dec). Kale and Akkar correct the medians with the line of the predictions Y regressed on the observations a (kale_2013 eq. 9–10, p. 1075: "Y_fit,i is the predicted value from the regression of Y_i on a_i"); `gmm/scores.py:kappa` and `gmm/decomp.py:boot` regress the observations on the predictions. With the paper's κ (`trials/gmm_sets/edr_paper.py`, Mw ≥ 6.5), the interface p_best becomes Parker 1.00, AG20 0.47, Zhao 0.38, Kuehn 2020 SAM 0.11, Montalva 0.01: Kuehn passes R2, and the set {Parker, AG20, Zhao, Kuehn} passes R3 (+0.08 ± 0.13 / +0.05 ± 0.14 / 0.00 ± 0.10; 6.5–7.5 and ≥ 7.5 hold zero). In-slab is unchanged ({Parker, Zhao}, also on Mw ≥ 6.0, where Idini falls below 0.05). A fix is a code change and a new run (`gmm-04`).

**Numbers in DECISIONS that the runs do not reproduce**
- None found. Checked:
  - D-GMM-01: the biases, "about 1.9 × too high" (exp 0.63), and Fray Jorge 1.61 → 1.49, Calama 0.60 → 0.92, Santiago centro 0.50 → 0.67;
  - D-GMM-03: × 1.6–2.2 and 0.57–0.82 g against 0.05–0.33 g.
- Not checked: whether `haz-08` reproduces the `haz-07` readout (not read by this session).

**Claims resting on citations not read or without a PDF**
- cotton_2006: read (11 Dec); the screen criteria checked against p. 139.
- abrahamson_1992 and al_atik_2010: the decomposition (PDFs held, not read).
- scherbaum_2009 and kale_2013: read for the score definitions (LLH eq. 1 p. 3235; EDR eq. 6–11 pp. 1073–1075; flag 4). Neither combines scores across methods; Scherbaum et al. turn LLH into weights (eq. 14, p. 3244) and say expert judgment is still needed when data are few. The merged mean rank of LLH, EDR and |bias| has no source.
- Arteta et al. 2023 (not in REFERENCES): its validity range.
- The model papers of Montalva 2017, Idini 2017, Youngs 1997, Zhao 2016, Kuehn 2020, Abrahamson–Gülerce 2020 and NGA-West2: descriptions come from the OpenQuake implementations.
- Campbell 2020: Parker's sub-region boundary.
- bastias_2026: PDF held, not read by this session.

### Table
Rows in review order: first the rules that are not Pablo's (1–9), then his (10–17).

| # | id | rule | why | whose call | implemented in | effect |
|---|---|---|---|---|---|---|
| 1 | (none) | Records: two-pass match (90 s / 150 km; 330 s / 50 km / ΔMw 0.3), one entry per station, drop events with \|ΔMw\| ≥ 0.5 at Mw ≥ 5.5, class from the largest weight (split events kept), Mw ≥ 5.0, Rrup ≤ 300 km, periods up to 1 / (1.25 f_lc) | the catalogue sets class and Mw; filtered periods are not data | inherited (psha_chile8 GM1); split events kept, session default (GMM_01) | `config/gmm.yaml` `match`, `screen`; `gmm/records.py:match`, `class_of`, `build` | 742 records on 85 split events came in against GM1 (GMM_01) |
| 2 | (none) | Rupture geometry from the catalogue mechanism, default dip and rake, width by scaling relation; crustal rx, ry0 from a plane through the hypocentre | the flatfiles hold no geometry | inherited (GM1); crustal rx, ry0 session default (GMM_02) | `config/gmm.yaml` `<class>.mech0`, `msr`; `gmm/records.py:mechanism`, `width`, `rx_ry0` | not measured |
| 3 | (none) | Scores on the records every candidate can evaluate | the same records for every model | inherited (GM1) | `gmm/run.py:common` | not measured |
| 4 | (none) | Crossed random effects by EM: c ± se, δB, δS2S, δWS, τ, φS2S, φSS | bias, event and station terms apart | session default (GMM_02, brief) | `gmm/decomp.py:crossed`, `decompose` | `stats.csv` |
| 5 | (none) | Scores LLH, EDR, \|c\| at PGA, SA 0.2, SA 1.0; mean rank; 1 000 event resamples; p_best | ranks with their uncertainty | session default (GMM_02); LLH and EDR inherited | `config/gmm.yaml` `rank`; `gmm/scores.py`; `gmm/decomp.py:boot` | `boot.csv`, `model_table.csv` |
| 6 | D-GMM-01 (R1) | Screen: superseded models, global versions where the regional is kept, papers not peer reviewed | criteria 2 and 4 of cotton_2006 p. 139, as the CSN applies them (bravo_2026 p. 88) | session default (GMM_02 Part D), taken with the set | flags in `config/gmm.yaml`; applied in `trials/gmm_sets/rule.py` (flag 1) | Zhao 2006 (first on interface Mw ≥ 6.5) and Montalva 2016 out |
| 7 | D-GMM-03 | Contreras & Boroschek 2015 as a local model; Vs30 800 is soil by its own rule, stated, not changed | the CSN uses it; our Vs30 is 800 | session default (GMM_02 Part B) | `gmm/gsims.py`; `gmm/oqrun.py`; `hazard/remote.py` | × 1.6–2.2 on its median; residual bias PGA −0.81 (all interface) against −0.24 if all rock |
| 8 | D-GMM-05 | Truncation 3σ | until the co-authors set it | orchestrator | `config/model.yaml` `gmm.truncation` | not measured |
| 9 | D-GMM-04 | Not in our set: Idini 2017, Abrahamson 2015, Montalva 2016 and 2017, Zhao 2006, Youngs 1997, Contreras & Boroschek | screened out or failed R2 | orchestrator, from GMM_02 | `config/model.yaml` `proposed` | see the choice table |
| 10 | D-GMM-01 (R2, R3) | Rank on Mw ≥ 6.5, keep p_best ≥ 0.05; the equal-weight set's 90 % bias interval holds zero on Mw ≥ 6.5 and its bands, else drop the lowest p_best | rank alone keeps biased models | Pablo, 2 Dec: "LLH is not sufficient to choose. Also residual and lack of bias is needed"; 5 Dec: "Podemos hacer el fit por log-likelihood y cuál fitea más, pero al mismo tiempo hay que revisar los residuales, hay que revisar los bias, hay que revisarlo todo"; "I guess we're choosing MW 6.5" | `trials/gmm_sets/rule.py`, `sets.py` (flag 1) | `fit` interface bias −0.16 / −0.18 / −0.15 → `proposed` +0.05 / −0.02 / 0.00 |
| 11 | D-GMM-01 | Set `proposed`: interface Parker SA (SA_S), Abrahamson–Gülerce SAM, Zhao 2016 at 1/3; in-slab Parker SA (SA_S), Zhao 2016 at 1/2 | the result of R1–R3 | Pablo, 5 Dec: "this is more reasonable, way more reasonable" | `config/model.yaml` `gmm.model`, `sets.proposed` | PGA 475 yr Fray Jorge coast 1.61 → 1.49 g, Calama 0.60 → 0.92, Santiago centro 0.50 → 0.67 |
| 12 | D-GMM-01 | In-slab set checked on Mw ≥ 6.0: the same set | 10 events at Mw ≥ 6.5 only | Pablo, 5 Dec: "maybe we can count inslab events above 6 … see if … Montalva would appear again in the mix, which is actually what we don't want" | `trials/gmm_sets/inslab_m60.py` | same set; R3 gained the drop step (Idini out at SA 0.2) |
| 13 | D-GMM-01 | Montalva 2017 out of both families | interface −0.33 on Mw ≥ 6.5; in-slab about 1.9 × too high within 60 km | Pablo, 5 Dec (row 12), with the rule | `config/model.yaml` `sets.proposed` | old set without it −15 % at Fray Jorge coast (`haz-07`) |
| 14 | D-GMM-01 | Parker 2020 at SA_S on the whole margin | Chile is the southern sub-region (parker_2020 p. 31) | Pablo, 5 Dec: "Can you not try to get the Parker paper yourself? … please let's check" (checked; resolved by the paper) | `config/model.yaml` `saturation_region: SA_S` | SA_N would halve in-slab PGA (× 1/2.1–2.3) |
| 15 | D-GMM-02 | Crustal ASK14, BSSA14, CB14, CY14 at 1/4; Patagonia active crust; no ranking | 5 crustal events of Mw ≥ 6.5, none within 60 km | Pablo, 2 Dec: "consider crustal models too" (answered by the count) | `config/model.yaml` `sets.proposed.crustal` | NGA-West2 too low at SA 0.2 s on small events (+0.33 to +0.56) |
| 16 | D-GMM-03 | `csn_exact`: Table 27 exactly with its weights, a comparison, not a branch | the CSN's model, reproduced | Pablo, 5 Dec: "We can set up on giving these proposed models, and then also use the CSN exact models"; Contreras & Boroschek "independiente si está en referencia o no" | `config/model.yaml` `sets.csn_exact` (`weights`); `gmm/sets.py:weights`; `hazard/post.py:pick` | CSN interface set bias −0.34 / −0.41 / −0.21 on Mw ≥ 6.5 |
| 17 | D-GMM-03, D-LT-09 | Arteta 2023 flagged "out of range for long ruptures"; never in our tree; the CSN comparison shown as published and with NGA-West2 crustal (`csn_nga`) | no saturation, σ 0.88, slow decay at large Mw | Pablo, HAZ_01 answers (30 Nov–1 Dec): "Flag it, but also check why this model is wrong. It looks like a horrible GMM right?"; 2 Dec (CSN map): "Keep Arteta, with note"; 5 Dec: "the A23 model is horrible because of the decay … creates huge hazard very far away of the faults" | `config/hazard.yaml` `gmm_union`, `gmm_rows`; `config/model.yaml` `sets.csn_nga` | 0.57–0.82 g against 0.05–0.33 g in the south; CSN total up to 13–19 × `proposed` at Punta Arenas and Puerto Williams |

## 3. Review with Pablo
