# GROUND_MOTION: records, residuals, the choice rule and the ground-motion sets

Method note for the ground-motion stage, in line with the reviewed code and DECISIONS on 13 Dec 2026 (METHODS_03), with the numbers of the final run.
- **Runs behind the numbers:** `runs/gmm/gmm-06` (11 Dec, the final run, on the catalogue `cat-35`); hazard numbers from `haz-14` (25 sites) and `haz-16` (grid). `gmm-06` holds the same records, scores and sets as `gmm-05` (every column that stays is equal; the EDR columns are gone), and the same sets as `gmm-04`, the first run with the rule in code. Numbers of trials keep their trial path and date.
- **Rules:** D-GMM-01 to 06 and the ground-motion parts of D-LT-04, D-LT-07, D-LT-09, D-HAZ-01, and the top blocks of `orchestration/DECISIONS.md` (they win over the entries below them).
- **Settings:** `config/gmm.yaml` (records, candidates, scores, the rule), `config/model.yaml` `gmm` (sets, weights, truncation), `config/hazard.yaml` (`gmm_union`, `gmm_rows`).
- **Code:** `src/psha9/gmm/` (`records.py`, `residuals.py`, `decomp.py`, `scores.py`, `select.py`, `run.py`, `gsims.py`, `sets.py`, `oqrun.py`). The run stops if the rule's sets differ from those of `config/model.yaml`.
- **Reports:** `orchestration/GMM.md` (GMM_01 to GMM_03), `orchestration/REVIEW_HAZ.md` (REVIEW_01 to 03).
- **Origin of every method.** Each rule of the table in section 2 carries one tag:
  - *published*: a paper, with key and page, and whether this session read the page;
  - *ours, approved*: our choice, with Pablo's words and date;
  - *ours, not approved*: our choice with no words of Pablo. These are listed first among the flags.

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

What the decomposition shows (`gmm-06` `stats.csv`; the three interface models of the set, PGA, SA 0.2, SA 1.0):
- Interface, all events: data σ 0.84–0.92 against model σ 0.67–0.86. The excess is in τ.
- Interface, Mw ≥ 6.5: data σ 0.68–0.80, about equal to the models' 0.67–0.85 (z standard deviation 0.9–1.1).
- About 90 % of the events are Mw 5–6.5, where the data's σ is 20–35 % above the models'. Mw ≥ 6.5 drives the hazard, and there the two agree.
- Near the source (< 60 km) on the interface, every model predicts too high at SA 1.0 s (−0.17 to −0.75; every set about −0.35 to −0.40). Because every model shares it, this is a limitation, not a selector.

### Scores
Two scores per model, class and subset (all events, Mw ≥ 6.0, Mw ≥ 6.5):
- the log-likelihood LLH, −(1/N) Σ log2 g(x_i) (scherbaum_2009 eq. 1, p. 3235; read);
- |c|, the size of the bias.

The Euclidean distance-based ranking EDR of Kale and Akkar (kale_2013), with its κ and MDE, is no longer computed: it left the rule on 11 Dec (Pablo, below) and the code in the review (REVIEW_03). `scores.csv` and `model_table.csv` hold no EDR column from `gmm-06` on.

Each score is ranked at PGA, SA 0.2 s and SA 1.0 s (the mapped periods), and the six ranks are averaged into a mean rank. Neither score paper combines scores this way; the mean rank is ours. 1 000 resamples of whole events give the interval of the mean rank. p_best is the share of resamples in which a model's mean rank is at least as good as the best model's.

### The choice rule (D-GMM-01)
One rule for every subduction zone, with no free choice of the set size:
- **R1 (screen).** The following are out before ranking:
  - models superseded by a later model of the same group (Montalva 2016, Zhao 2006, Abrahamson 2015);
  - the global version where the South America version is kept;
  - papers not peer reviewed.

  These are criteria 2 ("not published in an international peer-reviewed journal") and 4 ("superseded by more recent publications") of Cotton et al. (cotton_2006 p. 139), as the CSN also applies them (bravo_2026 p. 88).
- **R2 (scores).** On Mw ≥ 6.5, rank the screened models by LLH and |bias| at PGA, SA 0.2 and SA 1.0, average the six ranks, and keep the models with p_best ≥ 0.05. EDR was a third score until 11 Dec (Pablo: "remove kale and akkar criteria. It is not cited too much and doesnt sounds a standard criterion in practice"); the sets are the same with and without it. In `gmm-06` (`tables/select_boot.csv`): interface p_best Parker 1.00, AG20 0.27, Zhao 0.20, Kuehn 0.04, Montalva 0.04; in-slab Parker 1.00, Zhao 0.23 (on Mw ≥ 6.0 Zhao 1.00, Parker 0.30).
- **R3 (bias).** The equal-weight set's 90 % bias interval must hold zero on Mw ≥ 6.5 and on its Mw bands, at PGA, SA 0.2 and SA 1.0. If the set fails, drop the kept model with the lowest p_best and test again. Near-source bins are reported, not used to choose.

Mw ≥ 6.5 chooses because those events drive the hazard and there the data's σ matches the models'. The rule is the same on Mw ≥ 6.0 for the in-slab (36 events against 10); the extra step of R3 was added for that case.

Result (`gmm-06`: `tables/select_boot.csv`, `select_steps.csv`, `sets.csv`; biases from `stats.csv`; 37 interface and 10 in-slab events of Mw ≥ 6.5):

| zone | model | p_best, Mw ≥ 6.5 | bias PGA / SA 0.2 / SA 1.0, Mw ≥ 6.5 |
|---|---|---|---|
| interface | Parker 2020 SA (SA_S) | 1.00 | +0.05 / +0.06 / −0.16 |
| interface | Abrahamson–Gülerce 2020 SAM | 0.27 | +0.07 / +0.06 / −0.03 |
| interface | Zhao 2016 | 0.20 | +0.02 / −0.17 / +0.20 |
| interface, out | Kuehn 2020 SAM | 0.04 | +0.18 / +0.24 / −0.01 |
| interface, out | Montalva 2017 | 0.04 | −0.33 / −0.29 / −0.36 |
| interface, out | Youngs 1997 | 0.01 | −0.38 / −0.32 / −0.42 |
| in-slab | Parker 2020 SA (SA_S) | 1.00 | +0.03 / −0.08 / −0.16 |
| in-slab | Zhao 2016 | 0.23 | +0.02 / −0.10 / −0.18 |
| in-slab, out | Montalva 2017 | 0.04 | +0.20 / +0.20 / +0.11 |
| in-slab, out | Abrahamson–Gülerce 2020 SAM | 0.00 | +0.37 / +0.29 / −0.19 |

Set bias on Mw ≥ 6.5 (90 % interval, `select_steps.csv`):
- interface set: +0.05 ± 0.13 / −0.02 ± 0.14 / 0.00 ± 0.10; its bands Mw 6.5–7.5 (27 events) and ≥ 7.5 (10 events) hold zero too;
- in-slab set: +0.03 ± 0.16 / −0.09 ± 0.16 / −0.17 ± 0.18. At SA 1.0 s it holds zero by 0.01.

On Mw ≥ 6.0 (36 in-slab events) the rank step keeps Zhao 2016 (p_best 1.00) and Parker SA (0.30); Idini 2017 is at 0.01 and stays out. The set passes R3 (+0.09 / −0.02 / +0.02), so the in-slab set is the same on either subset (`sets.csv`, row `check`). With EDR still in the mean rank (before 11 Dec) Idini passed the rank step there and the set failed R3 at SA 0.2 s (−0.15 ± 0.12); the drop step of R3 was written for that case.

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

OpenQuake jobs that use it run through `python -m psha9.gmm.oqrun job.ini`, which registers the model in the workers; `hazard/remote.py` does this. Its residuals in `gmm-06`: 15th of the 17 candidates on interface Mw ≥ 6.5 (−0.36 / −0.51 / −0.19). The code has no magnitude limit; the paper's regressions stop at Mw 8.8 (interface) and 7.8 (in-slab). Contreras & Boroschek beyond its data is a point for the co-authors; it is in no set of ours (Pablo, 11 Dec).

### Arteta et al. 2023 (flag)
Arteta 2023, the CSN's crustal model, gives a crustal PGA at 475 yr of 0.36–0.61 g at Concepción, Valdivia, Pucón, Puerto Montt, Punta Arenas and Puerto Williams, where the four NGA-West2 models give 0.04–0.28 g (`haz-14`, `tables/hazard_models.csv`; 0.57–0.82 g against 0.05–0.33 g on the crustal sources of 5 Dec, the numbers D-GMM-03 quotes). At Punta Arenas and Puerto Williams it gives the same value, 0.55 g, though the first is 27 % and the second 95 % controlled by the faults with the model's set: with this model the hazard there is a plateau that does not depend on the distance to the fault system. In the OpenQuake implementation three properties add up:
- σ 0.88, against 0.63–0.65 for ASK14;
- no magnitude saturation: at M 8.5 and 5 km, 0.66 g against 0.43 g;
- slow decay at large magnitude: at M 8 and 100 km, 0.13 g against 0.06 g; at 200 km, 0.07 g against 0.02 g.

The long southern fault sources (Liquiñe–Ofqui, Magallanes) bring out all three, far from the traces. Our crustal records (Mw ≤ 7) cannot test this; on them Arteta 2023 is unbiased (+0.12 / +0.06 / −0.04). The paper (arteta_2023, not in REFERENCES) is not read, so its stated magnitude and distance range is not checked.

Arteta 2023 is never in our tree. It stays in `csn_exact`, flagged "out of range for long ruptures". The CSN comparison is shown twice: as published, and with the NGA-West2 crustal models (set `csn_nga`).

One consequence seen in the final run: a local change of a source becomes a regional change of the hazard with this model. Taking one section out of the Magallanes–Fagnano system (CL-056d, rates −10 %) lowers the crustal hazard by 1.4 to 3.1 % at Puerto Williams with the model's set, and by 13 to 15 % (475 yr) at Puerto Williams and at Punta Arenas with `csn_exact` (`haz-14` against `haz-08`, `orchestration/FINAL.md`).

### σ and truncation
Each model's own σ is used. The ground motion is truncated at 3σ (`gmm.truncation`) until the co-authors set it (D-GMM-05).

### How the hazard runs read the sets
The trees run every model of `gmm_union` (`proposed`, `csn_exact`, `csn_nga`) once. Each set is then read out of the realizations with its own weights (`hazard/post.py:pick`, `gmm.sets.weights`), and the families are combined in rate space (D-LT-03).

Ground-motion tornado rows against `proposed` (D-LT-09; `config/hazard.yaml` `gmm_rows`):
- the CSN's subduction models with NGA-West2 crustal (`csn_nga`);
- the old fitted set (`fit`), for the record;
- each model of `proposed` alone (`hazard/tables.py`, read from the tree's realizations).

`csn_nga` and `fit` have rows for the interface and the in-slab only: their crustal models are the model's. The "GEM" row is out (Pablo, 11 Dec; the model is compared with GEM's current model directly, Q-66): its models came from a psha_chile8 report and are not those of the GEM document.

Size of these levels in `haz-14` (largest spread of the total, PGA 475 yr, with the site):

| family | each model of `proposed` alone | `csn_nga` | `fit` |
|---|---|---|---|
| interface | 21.0 % (Puerto Montt) | 55.9 % (Concepción) | 53.2 % (Concepción) |
| in-slab | 39.7 % (La Serena) | 57.0 % (Fray Jorge coast) | 58.1 % (Fray Jorge coast) |
| crustal | 17.4 % (Puerto Williams) | – | – |

### Effect
The model's values in the final run (`haz-14`, PGA 475 yr, set `proposed`): Fray Jorge coast 1.45 g, Huasco coast 1.54 g, La Serena 1.27 g, Calama 0.94 g, Arica 0.69 g, Santiago centro 0.67 g. The total with `csn_nga` is 0.65 to 1.06 × the model's at the 25 sites (median 0.88); with `csn_exact` it is 11 × at Punta Arenas and 5.7 × at Puerto Williams, through Arteta 2023.

The change that the rule made, when it was made: PGA 475 yr, the old set `fit` → `proposed`, read from `haz-07` with the full trees of 5 Dec (`trials/gmm_sets/haz07_proposed.csv`):

| site | fit | proposed |
|---|---|---|
| Fray Jorge coast | 1.61 g | 1.49 g |
| Huasco coast | 1.47 g | 1.51 g |
| La Serena | 1.03 g | 1.22 g |
| Calama | 0.60 g | 0.92 g |
| Arica | 0.51 g | 0.67 g |
| Santiago centro | 0.50 g | 0.67 g |

The interface family changes by −5 to +7 %. The inland rises come from the in-slab family, where Parker SA replaces Abrahamson 2015 and Youngs 1997. Over the 25 sites, the median ratio to `fit` is 1.10 at PGA, 1.14 at SA 0.2 s and 1.03 at SA 1.0 s (local single-branch jobs, `hazard_ratios.csv`).

### Residuals by distance (`gmm-06`; first in `gmm-04`, GMM_03 task 7)
`tables/resid_distance.csv`, `figs/resid_distance_<class>.png`: δWS and c + δB + δWS of each model of `proposed` (terms of the all-event decomposition) in Rrup bins 0–30, 30–45, 45–70, 70–120, 120–200, > 200 km, at PGA, SA 0.2, SA 1.0, for all events, Mw ≥ 6.5 and Mw ≥ 7, with event-bootstrap standard errors.
- **Interface.** Within 45 km, Mw ≥ 6.5 (14 events, 49 records), the crossed bias of each model (PGA / SA 0.2 / SA 1.0, 90 %): Parker −0.01 ± 0.22 / −0.07 ± 0.26 / −0.33 ± 0.13; AG20 −0.24 ± 0.23 / −0.21 ± 0.26 / −0.28 ± 0.17; Zhao 2016 −0.52 ± 0.19 / −0.75 ± 0.29 / −0.37 ± 0.20; the set −0.26 ± 0.21 / −0.34 ± 0.26 / −0.30 ± 0.17. Zhao predicts about 1.7–2.1 × too high near the source at PGA and SA 0.2; Parker fits at short periods. At SA 1.0 every model predicts too high there (the limitation already stated). Within-event δWS shows Zhao's shape: −0.16 to −0.17 under 45 km, +0.3 beyond 200 km (Mw ≥ 6.5, total).
- **In-slab.** Under 45 km there are 8 records on 7 events, all below Mw 6.5 (set −0.96 ± 0.66 at PGA); at Mw ≥ 6.5 the nearest records are 45–70 km (2 events). The data cannot choose between Parker and Zhao at the distances of the coastal in-slab hazard.
- **The rule** has no distance band, so the sets stand. A band Rrup < 45 km in R3 would drop Zhao 2016 from the interface set at PGA and SA 0.2 (it is the lowest p_best of the three); at SA 1.0 no set passes there. Pablo (11 Dec): "Keep the rule"; without Zhao on the interface the coastal hot spots would fall by 3–4 % and inland sites rise by up to 7 % (`trials/gmm_sets/without_zhao.*`). The near-source over-prediction is stated as a limitation.

### Stated in the paper
- The choice is made on Mw ≥ 6.5; the ranking on all events is shown beside it (Pablo, 11 Dec: "el paper debiese mostrar todos los eventos de todas maneras").
- Kuehn 2020 SAM is borderline on the interface: p_best 0.041–0.051 over five bootstrap seeds (`gmm-06` `tables/stability.csv`); the seed is fixed at 2 (Pablo, 11 Dec). In the set it would add about 8 % to the coastal interface hazard; it is shown as a bracket.
- Under 45 km on Mw ≥ 6.5 the interface set predicts too high (−0.26 / −0.34 / −0.30), Zhao 2016 most (`gmm-06`); the rule tests magnitude bands, not distance.
- The data's σ exceeds the models' below Mw 6.5. Above it they agree, and the models' σ is used.
- Near the source, every interface model predicts too high at SA 1.0 s.
- The crustal set rests on the literature, not on Chilean records.
- Arteta 2023 is outside its data for the long southern ruptures.
- Contreras & Boroschek counts as soil at Vs30 800.

### Chosen after a result
A record, not a defence: where a value, a rule or a criterion was set or kept after a result had been seen (REVIEW_02 (c), REVIEW_AUDIT C 2 and E). Each is a stated rule applied to every model.
1. **Mw ≥ 6.5 instead of all events.** Seen: the grid of 2 Dec ("insanely high", D-HAZ-11) and `haz-07`, where Montalva 2017 alone gave 1.87 g in-slab at Fray Jorge coast. With today's rule on all events and all 17 candidates, Montalva 2017 is first on the interface (p_best 1.00) and Parker SA ninth (0.00); on Mw ≥ 6.5 Parker is first in both families and Montalva 2017 is out. Chosen on 5 Dec: Mw ≥ 6.5 (Pablo: "I guess we're choosing MW 6.5"; on the in-slab check: "see if … Montalva would appear again in the mix, which is actually what we don't want"). Reason on record: those events drive the hazard and there the data's σ matches the models'. Size: Fray Jorge coast 1.61 → 1.49 g, Calama 0.60 → 0.92 g, Santiago centro 0.50 → 0.67 g.
2. **The cut p_best ≥ 0.05.** Written on 5 Dec with the set. Kuehn 2020 SAM sits at 0.04 and Montalva 2017 at 0.04 on the interface. Nobody chose 0.05 against 0.04.
3. **The bootstrap seed fixed at 2.** Seen: the scan of five seeds, with Kuehn in at one of them (0.051). Chosen: the seed fixed (Pablo, 11 Dec: "Yes, fix the seed"), Kuehn stated as borderline.
4. **EDR out of the rule.** Seen on 11 Dec: the code's κ was fitted the wrong way round, and with the paper's κ Kuehn 2020 SAM passes the rank step (p_best 0.11; the coastal interface hazard about +8 %, Huasco coast 1.16 → 1.25 g in a trial job). Chosen the same day: EDR out, for its standing as a criterion (Pablo's words above). Without EDR the sets are what they were.
5. **A bias limit per model, tried and withdrawn** (2 Dec; TRIED_AND_DROPPED 97). Seen: per model, one model passes per case (interface Mw ≥ 6.5: Abrahamson–Gülerce alone; Parker and Zhao 2016 would not pass). Chosen on 5 Dec: the test on the equal-weight set (R3), which the chosen sets pass (in-slab SA 1.0 s by 0.01). Pablo's "Keep the rule" (11 Dec) is on the rule as it stands.
6. **|bias| as a score beside the likelihood.** Its effect on the top four was computed before it was recommended. With the likelihood alone (mean rank of LLH at the three periods, screened models, Mw ≥ 6.5, `gmm-06` `model_table.csv`): interface Parker 1.33, Abrahamson–Gülerce 3.33, Zhao 2016 4.00, then Kuehn and Montalva 2017 tied at 4.67; in-slab Parker 1.67, Zhao 2016 2.00, Abrahamson–Gülerce 3.00, Kuehn 3.33. Read by mean rank alone (no bootstrap was run for this), a likelihood-only rule would bring Montalva 2017 back to the edge of the interface set, and Abrahamson–Gülerce and Kuehn toward the in-slab set. Pablo, 2 Dec: "LLH is not sufficient to choose. Also residual and lack of bias is needed".
7. **The successor screen.** It removes Zhao 2006, first among the unscreened models on the interface, hours after the session had recommended taking it, and on criteria of Cotton et al. that were then "not read" (read on 11 Dec, p. 139).
8. **Trends and near-source bins left out of the rule.** Seen in `gmm-02` and `gmm-03`: nearly every model fails them (interface event terms rise with depth; every interface model predicts too high within 60 km at SA 1.0 s). Chosen: shown, not scored.
9. **No distance band in the bias test.** Seen on 11 Dec: Zhao 2016 about 1.7–2.1 × too high under 45 km; a band would drop it (coast −3 to −4 %, inland up to +7 %). Chosen: "Keep the rule"; stated as a limitation.
10. **The drop step of R3.** Added when the in-slab check on Mw ≥ 6.0 let Idini 2017 in (with EDR). No effect on the model's set.
11. **Split-weight events kept.** Seen in `gmm-01`: on the events of weight 1 alone the interface top four is the same and Abrahamson–Gülerce takes fourth place in-slab. Chosen: the default kept.
12. **Arteta 2023 out, NGA-West2 unranked.** Decided after its southern values were seen. The reasons are in "Arteta et al. 2023"; the paper is not read.
13. **Truncation at 3σ kept.** Seen: at Fray Jorge coast about 19 % of the interface hazard comes from ε between 2 and 3. Chosen: nothing changed (Pablo, 9 Dec: "Truncation at 3sigma").
14. **The 20 % tolerance of the Contreras & Boroschek tests.** Seen: Fig. 9 reads 10–20 % above eq. 1 near the source. Chosen: the interface tests read Fig. 6, within 20 %. It changes no model value.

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
- 105a: EDR as a score of the rule (added 13 Dec).
- 105b: a distance band in the bias test (added 13 Dec).
- 105c: a backbone for the interface ground motion (added 13 Dec).
- 105d: epistemic σμ branches inside each model (added 13 Dec).
- 105e: the "GEM" set as a tornado row (added 13 Dec).

## 2. Rules

### Flags
**Ours, not approved** (no words of Pablo; the list he reviews first; rows of the table in brackets)
1. How the records are chosen: the match windows, the drop of events whose two Mw differ by 0.5 or more (213 records), Mw ≥ 5.0, Rrup ≤ 300 km (row 1). Inherited from psha_chile8.
2. The class of a record by its event's largest class weight, split events kept: 4 731 of the 10 643 records are on split events (row 3).
3. The rupture geometry built from the catalogue: default dip and rake for 168 of 965 events, the hypocentre at mid-width for 10 318 records (row 4).
4. Idini's soil class from the station's H/V period and Vs30, written "from memory" in psha_chile8 and never checked (idini_2017 is not held); Idini as rock at Vs30 800 in the hazard (row 5).
5. Scores on the records every candidate can evaluate (row 6).
6. The split into bias, event, station and within-event terms by our own EM, without the covariance between event and station terms (row 9). The papers give the terms, not this algorithm.
7. The trends and the near-source bias as diagnostics, with the 60 km cut (row 10).
8. The screen of the global version where the South America version is a candidate (row 13). Not one of Cotton's criteria; it changes no set.

**Approved rule, numbers inside it without words of Pablo**
- R2: the cut 0.05, the 1 000 resamples, the mean of ranks. R3: the band edges and the 90 % level. They came with the rule on 5 Dec (rows 14, 15).

**Note, code and DECISIONS disagree**
1. D-GMM-06 names `gmm-04` on `cat-27`; the final run is `gmm-06` on `cat-35` (the same sets).
2. D-GMM-03 quotes Arteta 2023 at 0.57–0.82 g against 0.05–0.33 g in the south (the sources of 5 Dec); `haz-14` gives 0.36–0.61 g against 0.04–0.28 g.
3. D-GMM-01 gives the effect of the rule on `haz-07` (Fray Jorge coast 1.61 → 1.49 g). The final values are other (1.45 g in `haz-14`) because the sources changed since; both are in "Effect".
4. Two quotes of Pablo of 5 Dec stand only in this note (rows 14 and 19: "I guess we're choosing MW 6.5"; "Montalva would appear again in the mix…"), not in `orchestration/GMM.md` or DECISIONS (REVIEW_AUDIT F).
5. Closed: the rule is in code (`gmm/select.py`, since `gmm-04`); the bands are in `config/gmm.yaml` `select`; κ of the EDR (fitted the wrong way round) is gone with the EDR.

**Citations**
- Read by this session: cotton_2006 p. 139; scherbaum_2009 eq. 1 p. 3235 and eq. 14 p. 3244; abrahamson_1992 pp. 505–507; al_atik_2010 eq. 19 p. 799; contreras_boroschek_2015 pp. 4, 7, 8; parker_2020 pp. 26, 31–32; bravo_2026 pp. 88, 105; bastias_2026 p. 13 only; kale_2013 pp. 1073–1075 (no longer used).
- Not read: Arteta et al. 2023 (not in REFERENCES), so its range of validity is not checked; the model papers of Montalva 2017, Idini 2017, Youngs 1997, Zhao 2016, Kuehn 2020, Abrahamson–Gülerce 2020 and NGA-West2 (descriptions come from the OpenQuake implementations); Campbell 2020 (Parker's sub-region boundary); Akkar and Bommer (2006), behind the usable period.
- The standard error of the bias (section "Residuals") is not in abrahamson_1992; it is ours.

### Table
One origin tag per rule. "Read" means read by this session.

| # | id | rule | why | origin | whose call | implemented in | effect |
|---|---|---|---|---|---|---|---|
| 1 | (none) | Records: two-pass match (90 s / 150 km; 330 s / 50 km / ΔMw 0.3), one entry per station, drop events with \|ΔMw\| ≥ 0.5 at Mw ≥ 5.5, Mw ≥ 5.0, Rrup ≤ 300 km | the catalogue sets class and Mw | ours, not approved | inherited (psha_chile8 GM1) | `config/gmm.yaml` `match`, `screen`; `gmm/records.py:match`, `build` | 213 records dropped by the Mw check |
| 2 | (none) | A spectral ordinate is used up to 1 / (1.25 f_lc) | filtered periods are not data | published: bastias_2026 p. 13 (read), after Akkar and Bommer (2006) (not read) | the flatfiles' own rule | `gmm/records.py:build` | `selection_counts.csv` |
| 3 | (none) | Class of a record = its event's largest class weight; split events kept | the catalogue's classes | ours, not approved | session default (GMM_01) | `gmm/records.py:class_of` | 4 731 of 10 643 records on split events |
| 4 | (none) | Rupture geometry from the catalogue mechanism, default dip and rake, width by scaling relation, hypocentre at mid-width; crustal rx, ry0 from a plane through the hypocentre | the flatfiles hold no geometry | ours, not approved | inherited (GM1); crustal rx, ry0 session default (GMM_02) | `config/gmm.yaml` `<class>.mech0`, `msr`; `gmm/records.py:mechanism`, `width`, `rx_ry0` | not measured |
| 5 | (none) | Idini 2017: soil class from the station's H/V period and Vs30; rock (sI) at Vs30 800 in the hazard | the model needs a class | ours, not approved (written "from memory", idini_2017 not held) | inherited (GM1); HAZ_01 default | `gmm/records.py:idini_soil`; `config/hazard.yaml` `site.soiltype` | Idini's scores; in `csn_exact` and `csn_nga` only |
| 6 | (none) | Scores on the records every candidate can evaluate | the same records for every model | ours, not approved | inherited (GM1) | `gmm/run.py:common` | 16 records lost through Idini's soil class |
| 7 | (none) | Residual ln(observed / predicted) of each candidate through OpenQuake 3.26 | the engine's implementations | published: the OpenQuake implementations; of the model papers only contreras_boroschek_2015 and parker_2020 read | session | `gmm/residuals.py:evaluate`, `residuals` | — |
| 8 | (none) | Event and within-event residuals with the model's τ and φ; the bias as the mean of a random-intercept model | bias with its standard error | published: abrahamson_1992 eq. 10 p. 507, pp. 505–507 (read); the standard-error formula is ours | session | `gmm/residuals.py:split`, `mixed`, `bias` | `stats.csv` |
| 9 | (none) | Crossed random effects by EM: c ± se, δB, δS2S, δWS, τ, φS2S, φSS | event and station terms apart | ours, not approved (terms: al_atik_2010 eq. 19 p. 799, read; the algorithm is ours) | session default (GMM_02, brief) | `gmm/decomp.py:crossed`, `decompose` | `stats.csv` |
| 10 | (none) | Trends of the terms; bias of the records nearer than 60 km | diagnostics | ours, not approved | orchestrator (brief GMM_02) | `gmm/decomp.py:trends`, `near` | not used to choose |
| 11 | (none) | LLH, the negative average log2-likelihood | a published score | published: scherbaum_2009 eq. 1 p. 3235 (read) | inherited (GM1) | `gmm/scores.py:llh` | `scores.csv` |
| 12 | D-GMM-01 (R1) | Screen: superseded models and papers not peer reviewed | criteria 2 and 4 of Cotton et al., as the CSN applies them | published: cotton_2006 p. 139 (read); bravo_2026 p. 88 (read). Which model supersedes which is our reading | session (GMM_02 Part D), taken with the set | `config/gmm.yaml` flags; `gmm/select.py:screen` | Zhao 2006 (first on interface Mw ≥ 6.5) and Montalva 2016 out |
| 13 | D-GMM-01 (R1) | Screen: the global version where the South America version is a candidate | one version per model | ours, not approved | taken with the set | `gmm/select.py:screen` | changes no set |
| 14 | D-GMM-01 (R2) | On Mw ≥ 6.5: mean rank of LLH and \|bias\| at PGA, SA 0.2, SA 1.0; 1 000 event resamples; keep p_best ≥ 0.05 | rank alone keeps biased models | ours, approved. Pablo, 2 Dec: "LLH is not sufficient to choose. Also residual and lack of bias is needed"; 5 Dec: "I guess we're choosing MW 6.5"; 11 Dec: "remove kale and akkar criteria. It is not cited too much and doesnt sounds a standard criterion in practice"; 11 Dec: "no tiene ningún sentido elegir con todos los eventos porque no importan en el hazard" | Pablo | `config/gmm.yaml` `rank`, `select`; `gmm/decomp.py:boot`; `gmm/select.py:choose` | `fit` interface bias −0.16 / −0.18 / −0.15 → `proposed` +0.05 / −0.02 / 0.00 |
| 15 | D-GMM-01 (R3), D-GMM-06 | The equal-weight set's 90 % bias interval holds zero on Mw ≥ 6.5 and its bands, else drop the lowest p_best | a set can be biased though each rank is good | ours, approved. Pablo, 5 Dec: "Podemos hacer el fit por log-likelihood y cuál fitea más, pero al mismo tiempo hay que revisar los residuales, hay que revisar los bias, hay que revisarlo todo"; 11 Dec: "Keep the rule" | Pablo | `gmm/select.py:set_bias`, `choose` | both sets pass at step 0 (`select_steps.csv`) |
| 16 | D-GMM-06 | The bootstrap seed fixed at 2 | Kuehn 2020 SAM is in at one seed of five | ours, approved. Pablo, 11 Dec: "Yes, fix the seed" | Pablo | `config/gmm.yaml` `rank.boot_seed`; `gmm/select.py:stability` | Kuehn in the set: about +8 % on the coastal interface |
| 17 | D-GMM-06 | Residuals of the sets per distance bin, reported, not used to choose | to see whether the sets change | ours, approved. Pablo, 11 Dec: "We can get the residuals binned, its okay" | Pablo | `gmm/select.py:resid_distance` | `tables/resid_distance.csv` |
| 18 | D-GMM-01, D-LT-04 | Set `proposed`: interface Parker SA (SA_S), Abrahamson–Gülerce SAM, Zhao 2016 at 1/3; in-slab Parker SA (SA_S), Zhao 2016 at 1/2 | the result of R1–R3; equal weights | ours, approved. Pablo, 5 Dec: "this is more reasonable, way more reasonable"; 9 Dec: "Equal weights, exactly" | Pablo | `config/model.yaml` `gmm.model`, `sets.proposed` | PGA 475 yr Fray Jorge coast 1.61 → 1.49 g, Calama 0.60 → 0.92, Santiago centro 0.50 → 0.67 (`haz-07`) |
| 19 | D-GMM-01 | In-slab set checked on Mw ≥ 6.0: the same set | 10 events at Mw ≥ 6.5 only | ours, approved. Pablo, 5 Dec: "maybe we can count inslab events above 6 … see if … Montalva would appear again in the mix, which is actually what we don't want" | Pablo | `config/gmm.yaml` `select.inslab.m60`; `sets.csv` row `check` | the same set |
| 20 | D-GMM-01, D-GMM-04 | Out of our sets: Montalva 2017 (both families), Idini 2017, Abrahamson 2015, Montalva 2016, Zhao 2006, Youngs 1997, Contreras & Boroschek, Kuehn 2020 | screened out, or p_best below 0.05 | ours, approved (follows rows 12, 14; Pablo, 11 Dec: "Que Kun quedara fuera del set está bien") | Pablo | `config/model.yaml` `sets.proposed` | Montalva 2017: old set without it −15 % at Fray Jorge coast (`haz-07`) |
| 21 | D-GMM-01 | Parker 2020 at SA_S on the whole margin | Chile is the southern sub-region | published: parker_2020 pp. 26, 31–32 (read) | Pablo, 5 Dec: "Can you not try to get the Parker paper yourself? … please let's check" | `config/model.yaml` `saturation_region: SA_S` | SA_N would halve in-slab PGA (× 1/2.1–2.3) |
| 22 | D-GMM-02 | Crustal ASK14, BSSA14, CB14, CY14 at 1/4; Patagonia active crust; no ranking | 5 crustal events of Mw ≥ 6.5, none within 60 km | ours, approved. Pablo, 9 Dec: "Crustal as NGA" | Pablo | `config/model.yaml` `sets.proposed.crustal` | NGA-West2 too low at SA 0.2 s on small events (+0.33 to +0.56) |
| 23 | D-GMM-03 | `csn_exact`: Table 27 with its weights, a comparison, not a branch | the CSN's model, reproduced | published: bravo_2026 p. 105 (read); the OpenQuake versions are our pick. Pablo, 5 Dec: "We can set up on giving these proposed models, and then also use the CSN exact models" | Pablo | `config/model.yaml` `sets.csn_exact` (`weights`); `gmm/sets.py:weights`; `hazard/post.py:pick` | CSN interface set bias −0.34 / −0.41 / −0.21 on Mw ≥ 6.5 |
| 24 | D-GMM-03 | Contreras & Boroschek 2015 as a local model; Vs30 800 is soil by its own rule, stated, not changed | the CSN uses it; our Vs30 is 800 | published: contreras_boroschek_2015 pp. 4, 7, 8 (read; all 280 coefficients equal). One difference: no magnitude limit. Pablo, 5 Dec: "independiente si está en referencia o no" | Pablo | `gmm/gsims.py`; `gmm/oqrun.py`; `hazard/remote.py` | × 1.6–2.2 on its median |
| 25 | D-GMM-03, D-LT-09 | Arteta 2023 flagged "out of range for long ruptures"; never in our tree; the CSN comparison shown as published and with NGA-West2 crustal (`csn_nga`) | no saturation, σ 0.88, slow decay at large Mw | ours, approved. Pablo, 2 Dec: "Keep Arteta, with note"; 5 Dec: "the A23 model is horrible because of the decay … creates huge hazard very far away of the faults" | Pablo | `config/hazard.yaml` `gmm_union`, `gmm_rows`; `config/model.yaml` `sets.csn_nga` | 0.36–0.61 g against 0.04–0.28 g in the south; CSN total 11 × `proposed` at Punta Arenas, 5.7 × at Puerto Williams (`haz-14`) |
| 26 | D-GMM-05 | Truncation 3σ | until the co-authors set it | ours, approved. Pablo, 9 Dec: "Truncation at 3sigma"; 6 Dec: "mantén 3σ … Pondré las referencias para saber porqué" (the references are still to come) | Pablo | `config/model.yaml` `gmm.truncation` | not measured |
| 27 | D-LT-09 | Tornado rows `csn_nga` and `fit` (interface, in-slab) and each model of `proposed` alone; no "GEM" row | sets against the model | ours, approved. Pablo, 6 Dec (the rows); 11 Dec (the GEM row out) | Pablo | `config/hazard.yaml` `gmm_rows`; `hazard/tables.py` | the table in "How the hazard runs read the sets" |

Count by origin: published 8 (rows 2, 7, 8, 11, 12, 21, 23, 24); ours, approved 11 (rows 14–20, 22, 25–27); ours, not approved 8 (rows 1, 3–6, 9, 10, 13).

## 3. Review with Pablo
