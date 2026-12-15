# GROUND_MOTION: records, residuals, the choice rule and the ground-motion sets

Method note for the ground-motion stage, in line with the reviewed code and DECISIONS on 13 Dec 2026 (METHODS_03), with the numbers of the final run. The numbers were brought to the final run on 14 Dec (audit `runs/audit/audit-01`).
- **Runs behind the numbers:** `runs/gmm/gmm-07` (13 Dec, the final run, on the catalogue `cat-41`); hazard numbers from `haz-22` (25 sites). `gmm-07` holds one event more than `gmm-06` (11 Dec, on `cat-35`): the Mw 7.0 aftershock of 1 April 2014, with 6 interface records. `gmm-06` holds the same records, scores and sets as `gmm-05` (every column that stays is equal; the EDR columns are gone), and the same sets as `gmm-04`, the first run with the rule in code. Numbers of earlier runs and of trials keep their run or trial path and date.
- **Rules:** D-GMM-01 to 06 and the ground-motion parts of D-LT-04, D-LT-07, D-LT-09, D-HAZ-01, and the top blocks of `orchestration/DECISIONS.md` (they win over the entries below them).
- **Settings:** `config/gmm.yaml` (records, candidates, scores, the rule), `config/model.yaml` `gmm` (sets, weights, truncation), `config/hazard.yaml` (`gmm_union`, `gmm_rows`).
- **Code:** `src/psha9/gmm/` (`records.py`, `residuals.py`, `decomp.py`, `scores.py`, `select.py`, `run.py`, `gsims.py`, `sets.py`, `oqrun.py`). The run stops if the rule's sets differ from those of `config/model.yaml`. `gmm-07` stopped there, with its tables written: on the final catalogue the rule keeps four interface models and the model has three (section "The choice rule").
- **Reports:** `orchestration/GMM.md` (GMM_01 to GMM_03), `orchestration/REVIEW_HAZ.md` (REVIEW_01 to 03).
- **Origin of every method.** Each rule of the table in section 2 carries one tag:
  - *published*: a paper, with key and page, and whether this session read the page;
  - *ours, approved*: our choice, with Pablo's words and date;
  - *ours, not approved*: our choice with no words of Pablo. These are listed first among the flags.

## 1. Method

### Records
The records are the Chilean strong-motion flatfiles of Bastías et al. (bastias_2026; PDF held, not read by this session): 6 679 events and 43 050 records, RotD50 spectra. Each flatfile event is matched to our catalogue in two passes: the nearest catalogue event within 90 s and 150 km; for the rest, within 330 s, 50 km and |ΔMw| ≤ 0.3. Magnitude, hypocentre, mechanism and class come from the catalogue; distances, spectra, Vs30 and the station's H/V data from the flatfiles. Where the flatfile holds the same station twice for one event, the entry closest in time is kept. An event whose flatfile and catalogue Mw differ by 0.5 or more, with either at 5.5 or above, is dropped.

The class of a record is the class of its event's largest class weight in the catalogue. Events with split weights are kept: they carry 3 893 of the 5 298 interface records. Records are kept from Mw 5.0 and Rrup ≤ 300 km. A spectral ordinate is used only up to the period 1 / (1.25 f_lc), where f_lc is the record's low-cut filter. What remains (`selection_counts.csv`):

| class | events | records | events Mw ≥ 6.0 | events Mw ≥ 6.5 |
|---|---|---|---|---|
| interface | 530 | 5 298 | – | 38 |
| in-slab | 384 | 4 968 | 36 | 10 |
| crustal | 52 | 383 | – | 5 |

The flatfiles do not give rupture geometry, so it is built from the catalogue:
- the mechanism's plane, or else a default dip and rake (interface 20°/90°, in-slab 45°/−90°, crustal 90°/0°);
- the width from a scaling relation (Thingbaijam interface, Strasser intraslab, Wells–Coppersmith 1994 crustal). The hazard model's interface relation is Allen–Hayes 2017 since 13 Dec (DECISIONS, "One final run", item 26); the records still use Thingbaijam, and the effect on the residuals is not measured;
- crustal rx and ry0 from a planar surface through the hypocentre with the mechanism's strike, of aspect ratio 1 and the Wells–Coppersmith area (rx = −rjb and ry0 = rjb without a strike).

Site terms:
- Idini 2017 takes its soil class from the station's H/V peak and Vs30; the code's classes differ from the paper's Table 2 in three points (flag 4 of "Ours, not approved");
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

None of the candidate papers was read except contreras_boroschek_2015, parker_2020 (pp. 26, 31–32) and, for its site classes only, idini_2017 (pp. 1860–1861). All other model descriptions here are of the OpenQuake implementations.

### Residuals
The residual is r = ln(observed / predicted), at PGA and SA 0.1, 0.2, 0.5, 1.0 and 2.0 s. A negative bias means the model predicts too high. For every model, class and period, r is split with crossed random effects (abrahamson_1992 pp. 505–508; al_atik_2010 eq. 19 p. 799; both PDFs are in `refs/` and both keys in REFERENCES): r = c + δB + δS2S + δWS.
- c is the overall bias.
- δB is the event term, δS2S the station term (stations repeat across events) and δWS the within-event rest.
- The fit is by EM with conditional variances. The standard error of c is 1/√Σ nₑ/(φS2S² + φSS² + nₑτ²).
- Abrahamson and Youngs warn that an EM fit of this kind can give wrong results when its start is far from the solution, and prefer to maximise the likelihood directly; with reasonable starts the two agree (abrahamson_1992 pp. 506, 508; read). A direct fit of the same split moves c by at most 0.007 on the cases of the bias test R3 (audit, `runs/audit/audit-01/work/gmm/t4_crossed_ml.csv`). It changes one outcome, the in-slab set at SA 1.0 s (section "The choice rule").
- The data's τ, φS2S and φSS are compared with the model's own σ.

Trends checked:
- c + δB per Mw band;
- δB against depth;
- δWS against Rrup and Rhypo per Mw band, and against Vs30;
- z = r/σ against N(0, 1).

What the decomposition shows (`gmm-07` `stats.csv`; the three interface models of the set, PGA, SA 0.2, SA 1.0):
- Interface, all events: data σ 0.84–0.92 against model σ 0.67–0.86. The excess is in τ.
- Interface, Mw ≥ 6.5: data σ 0.73–0.85, about equal to the models' 0.67–0.85 (z standard deviation 0.9–1.1). In `gmm-06` the data σ was 0.68–0.80; the added event has a large negative event term, which raises τ.
- About 90 % of the events are Mw 5–6.5, where the data's σ is 5–26 % above the models' (split on the events below Mw 6.5; audit, `runs/audit/audit-01/work/gmm/t9_misc.out`). Mw ≥ 6.5 drives the hazard, and there the two agree.
- Near the source (< 60 km) on the interface, 15 of the 17 candidates predict too high at SA 1.0 s (−0.07 to −0.75); Arteta 2021 (+0.74) and Atkinson–Boore 2003 (+1.01) predict too low. Every set predicts too high (−0.41 to −0.45). Because every model of the sets shares it, this is a limitation, not a selector.

### Scores
Two scores per model, class and subset (all events, Mw ≥ 6.0, Mw ≥ 6.5):
- the log-likelihood LLH, −(1/N) Σ log2 g(x_i) (scherbaum_2009 eq. 1, p. 3235; read);
- |bias|, the size of the bias. In the ranking it is not the crossed c of `stats.csv`: it is the mean residual weighted per event, 1/(φ² + nₑτ²), with the data's τ and φ of the full sample held fixed in every resample (`gmm/decomp.py:boot`). The two differ by up to 0.06 (interface, Mw ≥ 6.5), and the PGA order of Parker, Abrahamson–Gülerce and Zhao 2016 changes (audit, `runs/audit/audit-01/work/gmm/t5_pbest.out`).

The Euclidean distance-based ranking EDR of Kale and Akkar (kale_2013), with its κ and MDE, is no longer computed: it left the rule on 11 Dec (Pablo, below) and the code in the review (REVIEW_03). `scores.csv` and `model_table.csv` hold no EDR column from `gmm-06` on.

Each score is ranked at PGA, SA 0.2 s and SA 1.0 s (the mapped periods), and the six ranks are averaged into a mean rank. Neither score paper combines scores this way; the mean rank is ours. 1 000 resamples of whole events give the interval of the mean rank. p_best is the share of resamples in which a model's mean rank is at least as good as the best model's.

### The choice rule (D-GMM-01)
One rule for every subduction zone, with no free choice of the set size. On the final catalogue the interface set is no longer the rule's result: the rule keeps four models and the model keeps three, by decision (see the result below). The rule:
- **R1 (screen).** The following are out before ranking:
  - models superseded by a later model of the same group (Montalva 2016, Zhao 2006, Abrahamson 2015);
  - the global version where the South America version is kept;
  - papers not peer reviewed.

  These are criteria 2 ("not published in an international peer-reviewed journal") and 4 ("superseded by more recent publications") of Cotton et al. (cotton_2006 p. 139). The CSN lists the same criteria (bravo_2026 p. 88) but keeps Contreras & Boroschek 2015, a congress paper, among its selected models and in its final set (pp. 88, 105).
- **R2 (scores).** On Mw ≥ 6.5, rank the screened models by LLH and |bias| at PGA, SA 0.2 and SA 1.0, average the six ranks, and keep the models with p_best ≥ 0.05. EDR was a third score until 11 Dec (Pablo: "remove kale and akkar criteria. It is not cited too much and doesnt sounds a standard criterion in practice"); the sets were the same with and without it when it was taken out. In `gmm-07` (`tables/select_boot.csv`): interface p_best Parker 1.00, AG20 0.27, Zhao 0.18, Kuehn 0.065, Montalva 0.021 (in `gmm-06`: 1.00, 0.27, 0.20, 0.04, 0.04); in-slab Parker 1.00, Zhao 0.23 (on Mw ≥ 6.0 Zhao 1.00, Parker 0.30).
- **R3 (bias).** The equal-weight set's 90 % bias interval must hold zero on the choosing subset and on its Mw bands, at PGA, SA 0.2 and SA 1.0. The bands are Mw 6.5–7.5 and ≥ 7.5 for the interface, and Mw 6.0–6.5 and ≥ 6.5 for the in-slab check on Mw ≥ 6.0; the in-slab subset Mw ≥ 6.5 has no bands (`config/gmm.yaml` `select`). If the set fails, drop the kept model with the lowest p_best and test again; if every step fails, the set is empty. Near-source bins are reported, not used to choose.

Mw ≥ 6.5 chooses because those events drive the hazard and there the data's σ matches the models'. The rule is the same on Mw ≥ 6.0 for the in-slab (36 events against 10); the extra step of R3 was added for that case.

Result (`gmm-07`: `tables/select_boot.csv`, `select_steps.csv`, `sets.csv`; biases from `stats.csv`; 38 interface and 10 in-slab events of Mw ≥ 6.5):

| zone | model | p_best, Mw ≥ 6.5 | bias PGA / SA 0.2 / SA 1.0, Mw ≥ 6.5 |
|---|---|---|---|
| interface | Parker 2020 SA (SA_S) | 1.00 | +0.01 / +0.01 / −0.22 |
| interface | Abrahamson–Gülerce 2020 SAM | 0.27 | +0.03 / +0.01 / −0.09 |
| interface | Zhao 2016 | 0.18 | −0.02 / −0.22 / +0.13 |
| interface, kept by the rule, not in the model | Kuehn 2020 SAM | 0.065 | +0.15 / +0.20 / −0.06 |
| interface, out | Montalva 2017 | 0.021 | −0.38 / −0.35 / −0.43 |
| interface, out | Youngs 1997 | 0.004 | −0.42 / −0.38 / −0.47 |
| in-slab | Parker 2020 SA (SA_S) | 1.00 | +0.03 / −0.08 / −0.16 |
| in-slab | Zhao 2016 | 0.23 | +0.02 / −0.10 / −0.18 |
| in-slab, out | Montalva 2017 | 0.04 | +0.20 / +0.20 / +0.11 |
| in-slab, out | Abrahamson–Gülerce 2020 SAM | 0.00 | +0.37 / +0.29 / −0.19 |

**The rule keeps four interface models; the model keeps three.** On the final catalogue the rule keeps Parker 2020, Abrahamson–Gülerce 2020, Zhao 2016 and also Kuehn 2020 in its South America version (K20_SAM). Kuehn's p_best is 0.065 (0.065 to 0.086 over five seeds, `tables/stability.csv`), above the limit 0.05; in `gmm-06` it was 0.04 (0.041 to 0.051). The cause is one more event of Mw ≥ 6.5 among the matched records, the Mw 7.0 aftershock of 1 April 2014 with 6 records: 38 events and 736 records against 37 and 730. The four-model set passes the bias test R3 with no drop. The in-slab set is the same as before. The model keeps the three interface models it had (Parker 2020, Abrahamson–Gülerce 2020, Zhao 2016). Pablo decided this on 13 Dec, after seeing the result: "No, none more hazard from the ground motions." DECISIONS ("One final run", item 28, 14 Dec) records it as chosen after a result, with Kuehn 2020 as a tornado row only (Pablo, 14 Dec: "Row only"). Its effect on the hazard is to be measured as the tornado row `gmm_kuehn`.

Set bias on Mw ≥ 6.5 (90 % interval):
- interface, the model's three: +0.01 ± 0.14 / −0.07 ± 0.16 / −0.06 ± 0.13 (audit, `runs/audit/audit-01/work/gmm/t2_compute.out`; `select_steps.csv` of `gmm-07` holds the rule's four only); its bands Mw 6.5–7.5 (28 events) and ≥ 7.5 (10 events) hold zero too. In `gmm-06` the three gave +0.05 ± 0.13 / −0.02 ± 0.14 / 0.00 ± 0.10;
- interface, the rule's four: +0.04 ± 0.14 / 0.00 ± 0.15 / −0.06 ± 0.13 (`select_steps.csv`); the two bands hold zero too;
- in-slab set: +0.03 ± 0.16 / −0.09 ± 0.16 / −0.17 ± 0.18 (`select_steps.csv`). At SA 1.0 s it holds zero by 0.003 (−0.1728 ± 0.1754). With the split fitted by direct maximum likelihood instead of EM it fails, by 0.001 (−0.1777 ± 0.1768; audit, `t4_crossed_ml.csv`).

On Mw ≥ 6.0 (36 in-slab events) the rank step keeps Zhao 2016 (p_best 1.00) and Parker SA (0.30); Idini 2017 is at 0.01 and stays out. The set passes R3 (+0.09 / −0.02 / +0.02), so the in-slab set is the same on either subset (`sets.csv`, row `check`). With EDR still in the mean rank (before 11 Dec) Idini passed the rank step there and the set failed R3 at SA 0.2 s (−0.15 ± 0.12); the drop step of R3 was written for that case.

### Montalva 2017
Montalva 2017 is out of both families.
- **Interface.** It predicts too high on Mw ≥ 6.5 (−0.38 / −0.35 / −0.43; 8th of the 10 screened models; p_best 0.021; `gmm-07`).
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

It is a comparison, not a branch (D-GMM-03). Its interface set's bias on Mw ≥ 6.5 is −0.38 / −0.46 / −0.26 (`gmm-07` records; audit, `t2_compute.out`), so it predicts too high. The report gives no model versions; OpenQuake defaults were taken. The weights are written in the set (`weights:`), and `sets.weights` checks their count and sum.

### Contreras & Boroschek 2015 as a local model
The model is not in OpenQuake, so it is coded as a local model in `src/psha9/gmm/gsims.py`, in two classes (interface, in-slab).
- **Equation:** eq. 1 (contreras_boroschek_2015 p. 7), log10 Y = C1 + C2 Mw + C3 H + C4 R − g log10 R + C5 Z, with R = √(Rrup² + Δ²), Δ = C6·10^(C7 Mw) and g = C8 + C9 Mw.
- **Distance:** Rrup for Mw ≥ 6 and Rhypo below (p. 4).
- **Coefficients:** separate sets above and below Mw 6.5 (Tables 1–4, p. 8). σ is the published total, converted to ln.
- **Periods:** PGA and 0.04–2 s, interpolated in log period. Outside that range the code raises an error.
- **Tests** (`tests/test_gsims.py`): eq. 1 by hand; readings of Fig. 6 and Fig. 9 within 20 %.
- **Paper inconsistency:** the interface curve of Fig. 9 reads 10–20 % above eq. 1 near the source. The tests use Fig. 6, which matches eq. 1.

Its site term is Z = 0 (rock) for Vs30 ≥ 900, else soil (D.S. 61, p. 7). At our Vs30 800 (D-HAZ-01) it therefore counts as soil, which raises its median by 10^C5, about × 1.6–2.2, against the CSN's 900 (rock). This is stated, not changed. Under its own rule 84–89 % of the records are soil.

OpenQuake jobs that use it run through `python -m psha9.gmm.oqrun job.ini`, which registers the model in the workers; `hazard/remote.py` does this. Its residuals in `gmm-07`: 16th of the 17 candidates on interface Mw ≥ 6.5 (−0.38 / −0.56 / −0.22). The code has no magnitude limit; the paper's regressions stop at Mw 8.8 (interface) and 7.8 (in-slab). Contreras & Boroschek beyond its data is a point for the co-authors; it is in no set of ours (Pablo, 11 Dec).

### Arteta et al. 2023 (flag)
Arteta 2023, the CSN's crustal model, gives a crustal PGA at 475 yr of 0.36–0.62 g at Concepción, Valdivia, Pucón, Puerto Montt, Punta Arenas and Puerto Williams, where the four NGA-West2 models give 0.05–0.30 g (`haz-22`, `tables/hazard_models.csv`; 0.57–0.82 g against 0.05–0.33 g on the crustal sources of 5 Dec, the numbers D-GMM-03 quotes). At Punta Arenas and Puerto Williams it gives the same value, 0.54 g, though the first is 27 % and the second 95 % controlled by the faults with the model's set (shares from `haz-14`, not computed again on `haz-22`): with this model the hazard there is a plateau that does not depend on the distance to the fault system. In the OpenQuake implementation three properties add up:
- σ 0.88, against 0.63–0.65 for ASK14;
- no magnitude saturation: at M 8.5 and 5 km, 0.66 g against 0.43 g;
- slow decay at large magnitude: at M 8 and 100 km, 0.13 g against 0.06 g; at 200 km, 0.07 g against 0.02 g.

The long southern fault sources (Liquiñe–Ofqui, Magallanes) bring out all three, far from the traces. Our crustal records (Mw ≤ 7) cannot test this; on them Arteta 2023 is unbiased (+0.12 / +0.06 / −0.04). The paper (arteta_2023, not in REFERENCES) is not read, so its stated magnitude and distance range is not checked.

Arteta 2023 is never in our tree. It stays in `csn_exact`, flagged "out of range for long ruptures". The CSN comparison is shown twice: as published, and with the NGA-West2 crustal models (set `csn_nga`).

One consequence seen in `haz-14`, a run before the final one (not repeated on `haz-22`): a local change of a source becomes a regional change of the hazard with this model. Taking one section out of the Magallanes–Fagnano system (CL-056d, rates −10 %) lowers the crustal hazard by 1.4 to 3.1 % at Puerto Williams with the model's set, and by 13 to 15 % (475 yr) at Puerto Williams and at Punta Arenas with `csn_exact` (`haz-14` against `haz-08`, `orchestration/FINAL.md`).

### σ and truncation
Each model's own σ is used. The ground motion is truncated at 3σ (`gmm.truncation`) until the co-authors set it (D-GMM-05). Two references on the level are in `refs/` and read. Bommer and Abrahamson find no basis in strong-motion data for truncating below ε = 3, and little effect of truncating above it, except perhaps where seismicity is very high (bommer_abrahamson_2006 p. 1972). Strasser et al. report that no physical basis is known for a truncation level (strasser_etal_2009 pp. 41, 43). Neither prescribes 3σ.

### How the hazard runs read the sets
The trees run every model of `gmm_union` (`proposed`, `csn_exact`, `csn_nga`) once. Each set is then read out of the realizations with its own weights (`hazard/post.py:pick`, `gmm.sets.weights`), and the families are combined in rate space (D-LT-03).

Ground-motion tornado rows against `proposed` (D-LT-09; `config/hazard.yaml` `gmm_rows`):
- the CSN's subduction models with NGA-West2 crustal (`csn_nga`);
- the old fitted set (`fit`), for the record;
- each model of `proposed` alone (`hazard/tables.py`, read from the tree's realizations);
- Kuehn 2020 SAM alone in place of the three interface models (`gmm_kuehn`): a row decided on 14 Dec (DECISIONS, "One final run", item 28) taken back on 15 Dec (Pablo: "No, kuhn no ira") and put back the same day for the final run (FINAL_04; Pablo: "Sí, como fila"): the set `kuehn` of `config/model.yaml`, a ground-motion row of the run of the 25 sites after `haz-26`. No run holds it yet. What exists is a trial on the reference path of `haz-22` (`trials/fixes_haz/kuehn/`, 14 Dec; trial, not used): Kuehn 2020 alone in place of the three raises the interface by 6 to 41 % at PGA 475 yr (median +34 %) and the total by up to 33 % (Concepción); at SA(1.0) the interface by 55 to 90 %.

`csn_nga` and `fit` have rows for the interface and the in-slab only: their crustal models are the model's. The "GEM" row is out (Pablo, 11 Dec; the model is compared with GEM's current model directly, Q-66): its models came from a psha_chile8 report and are not those of the GEM document.

Size of these levels in `haz-22` (largest spread of the total, PGA 475 yr, with the site; `tables/spread.csv`):

| family | each model of `proposed` alone | `csn_nga` | `fit` |
|---|---|---|---|
| interface | 20.0 % (Puerto Montt) | 54.4 % (Concepción) | 51.9 % (Concepción) |
| in-slab | 40.9 % (La Serena) | 59.8 % (Fray Jorge coast) | 61.3 % (Fray Jorge coast) |
| crustal | 25.8 % (Punta Arenas) | – | – |

### Effect
The model's values in the final run (`haz-22`, PGA 475 yr, set `proposed`): Fray Jorge coast 1.40 g, Huasco coast 1.48 g, La Serena 1.23 g, Calama 0.94 g, Arica 0.68 g, Santiago centro 0.66 g. The total with `csn_nga` is 0.65 to 1.04 × the model's at the 25 sites (median 0.89); with `csn_exact` it is 9.2 × at Punta Arenas and 5.5 × at Puerto Williams, through Arteta 2023 (`tables/csn.csv`).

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

### Residuals by distance (`gmm-07`; first in `gmm-04`, GMM_03 task 7)
`tables/resid_distance.csv`, `figs/resid_distance_<class>.png`: δWS and c + δB + δWS of each model of `proposed` (terms of the all-event decomposition) in Rrup bins 0–30, 30–45, 45–70, 70–120, 120–200, > 200 km, at PGA, SA 0.2, SA 1.0, for all events, Mw ≥ 6.5 and Mw ≥ 7, with event-bootstrap standard errors.
- **Interface.** Within 45 km, Mw ≥ 6.5 (14 events, 49 records), the crossed bias of each model (PGA / SA 0.2 / SA 1.0, 90 %): Parker −0.01 ± 0.22 / −0.07 ± 0.26 / −0.33 ± 0.13; AG20 −0.24 ± 0.23 / −0.21 ± 0.26 / −0.28 ± 0.17; Zhao 2016 −0.52 ± 0.19 / −0.75 ± 0.29 / −0.37 ± 0.20; the set −0.26 ± 0.21 / −0.34 ± 0.26 / −0.30 ± 0.17. Zhao predicts about 1.7–2.1 × too high near the source at PGA and SA 0.2; Parker fits at short periods. At SA 1.0 every model predicts too high there (the limitation already stated). Within-event δWS shows Zhao's shape: −0.16 to −0.17 under 45 km, +0.3 beyond 200 km (Mw ≥ 6.5, total).
- **In-slab.** Under 45 km there are 8 records on 7 events, all below Mw 6.5 (set −0.96 ± 0.66 at PGA); at Mw ≥ 6.5 the nearest records are 45–70 km (2 events). The data cannot choose between Parker and Zhao at the distances of the coastal in-slab hazard.
- **The rule** has no distance band, so the sets stand. A band Rrup < 45 km in R3 would drop Zhao 2016 from the interface set at PGA and SA 0.2 (it is the lowest p_best of the three); at SA 1.0 no set passes there. Pablo (11 Dec): "Keep the rule"; without Zhao on the interface the coastal hot spots would fall by 3–4 % and inland sites rise by up to 7 % (`trials/gmm_sets/without_zhao.*`). The near-source over-prediction is stated as a limitation.

### Stated in the paper
- The choice is made on Mw ≥ 6.5; the ranking on all events is shown beside it (Pablo, 11 Dec: "el paper debiese mostrar todos los eventos de todas maneras").
- On the final catalogue the rule keeps Kuehn 2020 SAM on the interface: p_best 0.065–0.086 over five bootstrap seeds (`gmm-07` `tables/stability.csv`). In `gmm-06` it was borderline, 0.041–0.051; the seed is fixed at 2 (Pablo, 11 Dec). The model keeps three interface models by decision (Pablo, 13 Dec; chosen after a result, item 15 below). The effect of Kuehn alone is a tornado row from the final run on (FINAL_04; Pablo, 15 Dec: "Sí, como fila", after "No, kuhn no ira" the same day); until that run is in, it is known from two trials only: the "about 8 %" on the coastal interface hazard of 11 Dec, and Kuehn alone on the reference path of `haz-22` (14 Dec, under "Tornado" above).
- Under 45 km on Mw ≥ 6.5 the interface set predicts too high (−0.26 / −0.34 / −0.30), Zhao 2016 most (`gmm-07`); the rule tests magnitude bands, not distance.
- The data's σ exceeds the models' below Mw 6.5. Above it they agree, and the models' σ is used.
- Near the source, every interface model of the sets predicts too high at SA 1.0 s (15 of the 17 candidates do; Arteta 2021 and Atkinson–Boore 2003 predict too low).
- The crustal set rests on the literature, not on Chilean records.
- Arteta 2023 is outside its data for the long southern ruptures.
- Contreras & Boroschek counts as soil at Vs30 800.

### Chosen after a result
A record, not a defence: where a value, a rule or a criterion was set or kept after a result had been seen (REVIEW_02 (c), REVIEW_AUDIT C 2 and E). Each is a stated rule applied to every model.
1. **Mw ≥ 6.5 instead of all events.** Seen: the grid of 2 Dec ("insanely high", D-HAZ-11) and `haz-07`, where Montalva 2017 alone gave 1.87 g in-slab at Fray Jorge coast. With today's rule on all events and all 17 candidates, Montalva 2017 is first on the interface (p_best 1.00) and Parker SA ninth (0.00); on Mw ≥ 6.5 Parker is first in both families and Montalva 2017 is out. Chosen on 5 Dec: Mw ≥ 6.5 (Pablo: "I guess we're choosing MW 6.5"; on the in-slab check: "see if … Montalva would appear again in the mix, which is actually what we don't want"). Reason on record: those events drive the hazard and there the data's σ matches the models'. Size: Fray Jorge coast 1.61 → 1.49 g, Calama 0.60 → 0.92 g, Santiago centro 0.50 → 0.67 g.
2. **The cut p_best ≥ 0.05.** Written on 5 Dec with the set. Kuehn 2020 SAM sat at 0.04 and Montalva 2017 at 0.04 on the interface then, and still in `gmm-06`. Nobody chose 0.05 against 0.04. In `gmm-07` Kuehn is at 0.065, above the cut, and Montalva 2017 at 0.021 (item 15).
3. **The bootstrap seed fixed at 2.** Seen: the scan of five seeds, with Kuehn in at one of them (0.051; `gmm-04`, the same in `gmm-06`). Chosen: the seed fixed (Pablo, 11 Dec: "Yes, fix the seed"), Kuehn stated as borderline. In `gmm-07` Kuehn is in at all five seeds (0.065–0.086), so the seed no longer decides it.
4. **EDR out of the rule.** Seen on 11 Dec: the code's κ was fitted the wrong way round, and with the paper's κ Kuehn 2020 SAM passes the rank step (p_best 0.11; the coastal interface hazard about +8 %, Huasco coast 1.16 → 1.25 g in a trial job). Chosen the same day: EDR out, for its standing as a criterion (Pablo's words above). Without EDR the sets are what they were.
5. **A bias limit per model, tried and withdrawn** (2 Dec; TRIED_AND_DROPPED 97). Seen: per model, one model passes per case (interface Mw ≥ 6.5: Abrahamson–Gülerce alone; Parker and Zhao 2016 would not pass). Chosen on 5 Dec: the test on the equal-weight set (R3), which the chosen sets pass (in-slab SA 1.0 s by 0.003). Pablo's "Keep the rule" (11 Dec) is on the rule as it stands.
6. **|bias| as a score beside the likelihood.** Its effect on the top four was computed before it was recommended. With the likelihood alone (mean rank of LLH at the three periods, screened models, Mw ≥ 6.5, `gmm-07`): interface Parker 1.33, Abrahamson–Gülerce 3.33, Zhao 2016 3.67, Kuehn 4.67, Montalva 2017 5.00 (in `gmm-06`: Zhao 2016 4.00, Kuehn and Montalva 2017 tied at 4.67); in-slab Parker 1.67, Zhao 2016 2.00, Abrahamson–Gülerce 3.00, Kuehn 3.33. At the time this was read by mean rank alone, with no bootstrap: a likelihood-only rule would bring Montalva 2017 back to the edge of the interface set, and Abrahamson–Gülerce and Kuehn toward the in-slab set. The audit ran the bootstrap on `gmm-07` (`runs/audit/audit-01/work/gmm/t5_pbest.out`). With the likelihood alone the interface keeps Parker (p_best 1.00), Zhao 2016 (0.126), Montalva 2017 (0.083), Kuehn (0.052) and Abrahamson–Gülerce (0.050), with Youngs 1997 just below the cut (0.048): Montalva 2017 is in, not at the edge. In-slab only Parker (1.00) and Zhao 2016 (0.175) pass (Abrahamson–Gülerce 0.002, Kuehn 0.007), so the in-slab part of the earlier reading does not hold. Pablo, 2 Dec: "LLH is not sufficient to choose. Also residual and lack of bias is needed".
7. **The successor screen.** It removes Zhao 2006, first among the unscreened models on the interface, hours after the session had recommended taking it, and on criteria of Cotton et al. that were then "not read" (read on 11 Dec, p. 139).
8. **Trends and near-source bins left out of the rule.** Seen in `gmm-02` and `gmm-03`: nearly every model fails them (interface event terms rise with depth; 15 of the 17 interface candidates, and every model of the sets, predict too high within 60 km at SA 1.0 s in `gmm-07`). Chosen: shown, not scored.
9. **No distance band in the bias test.** Seen on 11 Dec: Zhao 2016 about 1.7–2.1 × too high under 45 km; a band would drop it (coast −3 to −4 %, inland up to +7 %). Chosen: "Keep the rule"; stated as a limitation.
10. **The drop step of R3.** Added when the in-slab check on Mw ≥ 6.0 let Idini 2017 in (with EDR). No effect on the model's set.
11. **Split-weight events kept.** Seen in `gmm-01`: on the events of weight 1 alone the interface top four is the same and Abrahamson–Gülerce takes fourth place in-slab. Chosen: the default kept.
12. **Arteta 2023 out, NGA-West2 unranked.** Decided after its southern values were seen. The reasons are in "Arteta et al. 2023"; the paper is not read.
13. **Truncation at 3σ kept.** Seen: at Fray Jorge coast about 19 % of the interface hazard comes from ε between 2 and 3. Chosen: nothing changed (Pablo, 9 Dec: "Truncation at 3sigma").
14. **The 20 % tolerance of the Contreras & Boroschek tests.** Seen: Fig. 9 reads 10–20 % above eq. 1 near the source. Chosen: the interface tests read Fig. 6, within 20 %. It changes no model value.
15. **Three interface models where the rule gives four.** Seen on 13 Dec: on the final catalogue the rule keeps Kuehn 2020 SAM too (p_best 0.065; 0.065–0.086 over five seeds), and `gmm-07` stopped. Chosen the same day: the model's three stay (Pablo: "No, none more hazard from the ground motions."). Recorded in DECISIONS, "One final run", item 28 (14 Dec). Size: item 28 asked for the tornado row `gmm_kuehn` (Kuehn alone in place of the three); Pablo took the row back on 15 Dec ("No, kuhn no ira") and put it back the same day for the final run ("Sí, como fila"); until that run is in, the size is a trial's. In a trial of 14 Dec on the reference path of `haz-22` Kuehn alone is +6 to +41 % on the interface at PGA 475 yr (median +34 %); as a fourth model at a quarter that is about +8 % on the coast, as the trial of 11 Dec found.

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
1. How the records are chosen: the match windows, the drop of events whose two Mw differ by 0.5 or more (207 records), Mw ≥ 5.0, Rrup ≤ 300 km (row 1). Inherited from psha_chile8.
2. The class of a record by its event's largest class weight, split events kept: 4 737 of the 10 649 records are on split events (row 3).
3. The rupture geometry built from the catalogue: default dip and rake for 168 of 966 events, the hypocentre at mid-width for 10 324 records (row 4).
4. Idini's soil class from the station's H/V period and Vs30, written "from memory" in psha_chile8; Idini as rock at Vs30 800 in the hazard (row 5). The paper is held (`refs/idini_etal_2017.pdf`) and its Table 2 was read on 14 Dec (idini_2017 p. 1861). The code differs from it in three points:
   - the paper's class sV is a predominant period above 0.8 s; the code gives sVI to those stations and never assigns sV (1 072 subduction records at 80 stations);
   - the paper's sVI is broad-band amplification or two or more peaks; the code classes such stations by their period;
   - the paper's sI is an H/V ratio of at most 2, with no Vs30 condition; the code asks Vs30 ≥ 900 for sI and gives sII otherwise.

   Not changed (Pablo, 13 Dec: "No worries about soil class"; DECISIONS, "One final run", item 16). Only Idini's own residuals are affected; Idini is in `csn_exact` and `csn_nga` only.
5. Scores on the records every candidate can evaluate (row 6).
6. The split into bias, event, station and within-event terms by our own EM, without the covariance between event and station terms (row 9). The papers give the terms, not this algorithm.
7. The trends and the near-source bias as diagnostics, with the 60 km cut (row 10).
8. The screen of the global version where the South America version is a candidate (row 13). Not one of Cotton's criteria; it changes no set.

**Approved rule, numbers inside it without words of Pablo**
- R2: the cut 0.05, the 1 000 resamples, the mean of ranks. R3: the band edges and the 90 % level. They came with the rule on 5 Dec (rows 14, 15).

**Note, code and DECISIONS disagree**
1. D-GMM-06 names `gmm-04` on `cat-27`, and its closing line names `gmm-06` on `cat-35` with "the same sets". The final run is `gmm-07` on `cat-41`. There the in-slab set is the same; the interface rule gives four models, and the model keeps three by decision (DECISIONS, "One final run", item 28). Item 7 of that list ("Ground motion: no change") holds for code and config, not for the rule's result.
2. D-GMM-03 quotes Arteta 2023 at 0.57–0.82 g against 0.05–0.33 g in the south (the sources of 5 Dec); `haz-22` gives 0.36–0.62 g against 0.05–0.30 g.
3. D-GMM-01 gives the effect of the rule on `haz-07` (Fray Jorge coast 1.61 → 1.49 g). The final values are other (1.40 g in `haz-22`) because the sources changed since; both are in "Effect".
4. Two quotes of Pablo of 5 Dec stand only in this note (rows 14 and 19: "I guess we're choosing MW 6.5"; "Montalva would appear again in the mix…"), not in `orchestration/GMM.md` or DECISIONS (REVIEW_AUDIT F).
5. Closed: the rule is in code (`gmm/select.py`, since `gmm-04`); the bands are in `config/gmm.yaml` `select`; κ of the EDR (fitted the wrong way round) is gone with the EDR.

**Citations**
- Read by this session: cotton_2006 p. 139; scherbaum_2009 eq. 1 p. 3235 and eq. 14 p. 3244; abrahamson_1992 pp. 505–507; al_atik_2010 eq. 19 p. 799; contreras_boroschek_2015 pp. 4, 7, 8; parker_2020 pp. 26, 31–32; bravo_2026 pp. 88, 105; bastias_2026 p. 13 only; kale_2013 pp. 1073–1075 (no longer used).
- Read on 14 Dec for the update to the final run: abrahamson_1992 pp. 506–508; idini_2017 pp. 1860–1861 (Table 2); bravo_2026 pp. 88–89, 105; bommer_abrahamson_2006 p. 1972; strasser_etal_2009 pp. 41, 43.
- Not read: Arteta et al. 2023 (not in REFERENCES), so its range of validity is not checked; the model papers of Montalva 2017, Idini 2017 (beyond its site classes), Youngs 1997, Zhao 2016, Kuehn 2020, Abrahamson–Gülerce 2020 and NGA-West2 (descriptions come from the OpenQuake implementations); Campbell 2020 (Parker's sub-region boundary); Akkar and Bommer (2006), behind the usable period.
- The standard error of the bias (section "Residuals") is not in abrahamson_1992; it is ours.

### Table
One origin tag per rule. "Read" means read by this session.

| # | id | rule | why | origin | whose call | implemented in | effect |
|---|---|---|---|---|---|---|---|
| 1 | (none) | Records: two-pass match (90 s / 150 km; 330 s / 50 km / ΔMw 0.3), one entry per station, drop events with \|ΔMw\| ≥ 0.5 at Mw ≥ 5.5, Mw ≥ 5.0, Rrup ≤ 300 km | the catalogue sets class and Mw | ours, not approved | inherited (psha_chile8 GM1) | `config/gmm.yaml` `match`, `screen`; `gmm/records.py:match`, `build` | 207 records dropped by the Mw check |
| 2 | (none) | A spectral ordinate is used up to 1 / (1.25 f_lc) | filtered periods are not data | published: bastias_2026 p. 13 (read), after Akkar and Bommer (2006) (not read) | the flatfiles' own rule | `gmm/records.py:build` | `selection_counts.csv` |
| 3 | (none) | Class of a record = its event's largest class weight; split events kept | the catalogue's classes | ours, not approved | session default (GMM_01) | `gmm/records.py:class_of` | 4 737 of 10 649 records on split events |
| 4 | (none) | Rupture geometry from the catalogue mechanism, default dip and rake, width by scaling relation, hypocentre at mid-width; crustal rx, ry0 from a plane through the hypocentre | the flatfiles hold no geometry | ours, not approved | inherited (GM1); crustal rx, ry0 session default (GMM_02) | `config/gmm.yaml` `<class>.mech0`, `msr`; `gmm/records.py:mechanism`, `width`, `rx_ry0` | not measured |
| 5 | (none) | Idini 2017: soil class from the station's H/V period and Vs30; rock (sI) at Vs30 800 in the hazard | the model needs a class | ours, not approved (written "from memory"; differs from idini_2017 Table 2 p. 1861, read 14 Dec, in three points: flag 4) | inherited (GM1); HAZ_01 default | `gmm/records.py:idini_soil`; `config/hazard.yaml` `site.soiltype` | Idini's scores; in `csn_exact` and `csn_nga` only |
| 6 | (none) | Scores on the records every candidate can evaluate | the same records for every model | ours, not approved | inherited (GM1) | `gmm/run.py:common` | 16 records lost through Idini's soil class |
| 7 | (none) | Residual ln(observed / predicted) of each candidate through OpenQuake 3.26 | the engine's implementations | published: the OpenQuake implementations; of the model papers only contreras_boroschek_2015 and parker_2020 read | session | `gmm/residuals.py:evaluate`, `residuals` | — |
| 8 | (none) | Event and within-event residuals with the model's τ and φ; the bias as the mean of a random-intercept model | bias with its standard error | published: abrahamson_1992 eq. 10 p. 507, pp. 505–507 (read); the standard-error formula is ours | session | `gmm/residuals.py:split`, `mixed`, `bias` | `stats.csv` |
| 9 | (none) | Crossed random effects by EM: c ± se, δB, δS2S, δWS, τ, φS2S, φSS | event and station terms apart | ours, not approved (terms: al_atik_2010 eq. 19 p. 799, read; the algorithm is ours; abrahamson_1992 pp. 506, 508, read, prefers direct maximisation of the likelihood to EM) | session default (GMM_02, brief) | `gmm/decomp.py:crossed`, `decompose` | `stats.csv` |
| 10 | (none) | Trends of the terms; bias of the records nearer than 60 km | diagnostics | ours, not approved | orchestrator (brief GMM_02) | `gmm/decomp.py:trends`, `near` | not used to choose |
| 11 | (none) | LLH, the negative average log2-likelihood | a published score | published: scherbaum_2009 eq. 1 p. 3235 (read) | inherited (GM1) | `gmm/scores.py:llh` | `scores.csv` |
| 12 | D-GMM-01 (R1) | Screen: superseded models and papers not peer reviewed | criteria 2 and 4 of Cotton et al.; the CSN lists them too, but keeps one congress paper | published: cotton_2006 p. 139 (read); bravo_2026 p. 88 (read). Which model supersedes which is our reading | session (GMM_02 Part D), taken with the set | `config/gmm.yaml` flags; `gmm/select.py:screen` | Zhao 2006 (first on interface Mw ≥ 6.5) and Montalva 2016 out |
| 13 | D-GMM-01 (R1) | Screen: the global version where the South America version is a candidate | one version per model | ours, not approved | taken with the set | `gmm/select.py:screen` | changes no set |
| 14 | D-GMM-01 (R2) | On Mw ≥ 6.5: mean rank of LLH and \|bias\| at PGA, SA 0.2, SA 1.0; 1 000 event resamples; keep p_best ≥ 0.05 | rank alone keeps biased models | ours, approved. Pablo, 2 Dec: "LLH is not sufficient to choose. Also residual and lack of bias is needed"; 5 Dec: "I guess we're choosing MW 6.5"; 11 Dec: "remove kale and akkar criteria. It is not cited too much and doesnt sounds a standard criterion in practice"; 11 Dec: "no tiene ningún sentido elegir con todos los eventos porque no importan en el hazard" | Pablo | `config/gmm.yaml` `rank`, `select`; `gmm/decomp.py:boot`; `gmm/select.py:choose` | `fit` interface bias −0.20 / −0.24 / −0.21 → `proposed` +0.01 / −0.07 / −0.06 (`gmm-07`) |
| 15 | D-GMM-01 (R3), D-GMM-06 | The equal-weight set's 90 % bias interval holds zero on Mw ≥ 6.5 and its bands, else drop the lowest p_best | a set can be biased though each rank is good | ours, approved. Pablo, 5 Dec: "Podemos hacer el fit por log-likelihood y cuál fitea más, pero al mismo tiempo hay que revisar los residuales, hay que revisar los bias, hay que revisarlo todo"; 11 Dec: "Keep the rule" | Pablo | `gmm/select.py:set_bias`, `choose` | the rule's sets (four interface models, two in-slab) pass at step 0 (`gmm-07` `select_steps.csv`); the model's three interface models pass too |
| 16 | D-GMM-06 | The bootstrap seed fixed at 2 | Kuehn 2020 SAM was in at one seed of five (`gmm-04`, `gmm-06`); it is in at all five in `gmm-07` | ours, approved. Pablo, 11 Dec: "Yes, fix the seed" | Pablo | `config/gmm.yaml` `rank.boot_seed`; `gmm/select.py:stability` | Kuehn in the set: about +8 % on the coastal interface in a trial of 11 Dec; on the final model a trial of 14 Dec only (no tornado row; Pablo, 15 Dec) |
| 17 | D-GMM-06 | Residuals of the sets per distance bin, reported, not used to choose | to see whether the sets change | ours, approved. Pablo, 11 Dec: "We can get the residuals binned, its okay" | Pablo | `gmm/select.py:resid_distance` | `tables/resid_distance.csv` |
| 18 | D-GMM-01, D-LT-04 | Set `proposed`: interface Parker SA (SA_S), Abrahamson–Gülerce SAM, Zhao 2016 at 1/3; in-slab Parker SA (SA_S), Zhao 2016 at 1/2 | the result of R1–R3, without Kuehn 2020 SAM, which the rule also keeps on the final catalogue (chosen after a result, item 15); equal weights | ours, approved. Pablo, 5 Dec: "this is more reasonable, way more reasonable"; 9 Dec: "Equal weights, exactly"; 13 Dec, on the three interface models: "No, none more hazard from the ground motions." | Pablo | `config/model.yaml` `gmm.model`, `sets.proposed` | PGA 475 yr Fray Jorge coast 1.61 → 1.49 g, Calama 0.60 → 0.92, Santiago centro 0.50 → 0.67 (`haz-07`) |
| 19 | D-GMM-01 | In-slab set checked on Mw ≥ 6.0: the same set | 10 events at Mw ≥ 6.5 only | ours, approved. Pablo, 5 Dec: "maybe we can count inslab events above 6 … see if … Montalva would appear again in the mix, which is actually what we don't want" | Pablo | `config/gmm.yaml` `select.inslab.m60`; `sets.csv` row `check` | the same set |
| 20 | D-GMM-01, D-GMM-04 | Out of our sets: Montalva 2017 (both families), Idini 2017, Abrahamson 2015, Montalva 2016, Zhao 2006, Youngs 1997, Contreras & Boroschek, Kuehn 2020 | screened out, or p_best below 0.05; Kuehn 2020 by decision, its p_best being 0.065 in `gmm-07` | ours, approved (follows rows 12, 14; Pablo, 11 Dec: "Que Kun quedara fuera del set está bien"; 13 Dec: "No, none more hazard from the ground motions.") | Pablo | `config/model.yaml` `sets.proposed` | Montalva 2017: old set without it −15 % at Fray Jorge coast (`haz-07`) |
| 21 | D-GMM-01 | Parker 2020 at SA_S on the whole margin | Chile is the southern sub-region | published: parker_2020 pp. 26, 31–32 (read) | Pablo, 5 Dec: "Can you not try to get the Parker paper yourself? … please let's check" | `config/model.yaml` `saturation_region: SA_S` | SA_N would halve in-slab PGA (× 1/2.1–2.3) |
| 22 | D-GMM-02 | Crustal ASK14, BSSA14, CB14, CY14 at 1/4; Patagonia active crust; no ranking | 5 crustal events of Mw ≥ 6.5, none within 60 km | ours, approved. Pablo, 9 Dec: "Crustal as NGA" | Pablo | `config/model.yaml` `sets.proposed.crustal` | NGA-West2 too low at SA 0.2 s on small events (+0.33 to +0.56) |
| 23 | D-GMM-03 | `csn_exact`: Table 27 with its weights, a comparison, not a branch | the CSN's model, reproduced | published: bravo_2026 p. 105 (read); the OpenQuake versions are our pick. Pablo, 5 Dec: "We can set up on giving these proposed models, and then also use the CSN exact models" | Pablo | `config/model.yaml` `sets.csn_exact` (`weights`); `gmm/sets.py:weights`; `hazard/post.py:pick` | CSN interface set bias −0.38 / −0.46 / −0.26 on Mw ≥ 6.5 (`gmm-07`) |
| 24 | D-GMM-03 | Contreras & Boroschek 2015 as a local model; Vs30 800 is soil by its own rule, stated, not changed | the CSN uses it; our Vs30 is 800 | published: contreras_boroschek_2015 pp. 4, 7, 8 (read; all 280 coefficients equal). One difference: no magnitude limit. Pablo, 5 Dec: "independiente si está en referencia o no" | Pablo | `gmm/gsims.py`; `gmm/oqrun.py`; `hazard/remote.py` | × 1.6–2.2 on its median |
| 25 | D-GMM-03, D-LT-09 | Arteta 2023 flagged "out of range for long ruptures"; never in our tree; the CSN comparison shown as published and with NGA-West2 crustal (`csn_nga`) | no saturation, σ 0.88, slow decay at large Mw | ours, approved. Pablo, 2 Dec: "Keep Arteta, with note"; 5 Dec: "the A23 model is horrible because of the decay … creates huge hazard very far away of the faults" | Pablo | `config/hazard.yaml` `gmm_union`, `gmm_rows`; `config/model.yaml` `sets.csn_nga` | 0.36–0.62 g against 0.05–0.30 g in the south; CSN total 9.2 × `proposed` at Punta Arenas, 5.5 × at Puerto Williams (`haz-22`) |
| 26 | D-GMM-05 | Truncation 3σ | until the co-authors set it | ours, approved. Pablo, 9 Dec: "Truncation at 3sigma"; 6 Dec: "mantén 3σ … Pondré las referencias para saber porqué" (two references are now in `refs/` and cited in "σ and truncation": bommer_abrahamson_2006 p. 1972, strasser_etal_2009 pp. 41, 43) | Pablo | `config/model.yaml` `gmm.truncation` | not measured |
| 27 | D-LT-09 | Tornado rows `csn_nga` and `fit` (interface, in-slab) and each model of `proposed` alone; no "GEM" row | sets against the model | ours, approved. Pablo, 6 Dec (the rows); 11 Dec (the GEM row out) | Pablo | `config/hazard.yaml` `gmm_rows`; `hazard/tables.py` | the table in "How the hazard runs read the sets" |

Count by origin: published 8 (rows 2, 7, 8, 11, 12, 21, 23, 24); ours, approved 11 (rows 14–20, 22, 25–27); ours, not approved 8 (rows 1, 3–6, 9, 10, 13).

## 3. Review with Pablo
