# STATS session

Finished. Briefs and reports in `orchestration/archive/`: STATS_1–4 (`stats-01` to `stats-06`), STATS_5 (STATS_06: moment budget and rule H, `stats-07` to `stats-09`, 23 Nov).

## Addendum to STATS_06 (23 Nov, after the report in `archive/STATS_5.md`): segments by the perpendicular limits

Pablo: "it apperas you've done the fit using segments per latitude cut, not the new segments perpenduicular to the trench. Can you check if there is any substantial change?"

### Done
- Confirmed: `run.load` assigns interface events to seg1–seg7 by epicentre latitude bands (line 89), and the completeness series use the same bands. The segment limits of D-IF-03 are drawn perpendicular to the trench (data-08), so the two differ near each limit.
- Trial, not used (`trials/stats06_geodetic/perp.py`, `perp_moves.csv`, `perp_compare.csv`): events reassigned by the perpendicular limit lines (each extended), refitted (tapered, full catalogue, cluster bootstrap), rule H as in `stats-09`; completeness tables unchanged.
  - Moved: 31 of 2 110 weighted events of Mw ≥ 5. Mw ≥ 7: four events. 1543 (7.7) and 1615 (7.5) move from seg7 to seg6; 1639 (7.4) and 1849 (7.5) from seg3 to seg4. Most moves are at the 19.1° S limit (seg7 → seg6, 9.9) and 29.9° S (seg3 → seg4, 7.3).
  - Effect: b changes by ≤ 0.011 (seg4 0.877 → 0.866, seg3 0.918 → 0.927); corner ≤ 0.004; Mmax, cap and the rate of the characteristic part unchanged to the third decimal.
  - Record check, χ 0.8: seg3 Mw ≥ 7.5 observed 3.4 → 2.8 and seg4 4.2 → 4.8 (1849); seven summed unchanged (Mw ≥ 7.5: 32.0 / 40.1 → 32.1 / 40.2; Mw ≥ 8.5: 7.9 / 11.9 both).
- No substantial change: `stats-09` stands.

### Requests for other sessions
- Orchestrator: record the latitude-band assignment of the segment fits as a stated simplification (difference checked: b ≤ 0.011, nothing else), or brief STATS to switch `run.load` to the perpendicular limits at the next fit change.

### Left to do
- Nothing for STATS. IF builds the geodetic sources from `stats-09`.

## Brief STATS_07 (26 Nov): the uncertainty of the fits (Q-85)

**Goal:** settle with Pablo how the uncertainty of a fit (a, b, corner) is measured, with a method that has a reference, and write it into the fit tables that IF and IS read for their (a, b) branches. This is the one open rule of the STATS review (D-STA-08). Pablo is in the loop: he said the last discussion "missed key points" and was "too positive and compliant". Lay out the evidence, give your view, and say plainly where an option is weak.

**The problem:** the fits use a bootstrap of whole nearest-neighbour clusters (2 000 resamples), adopted in psha_chile8 without a reference. On `stats-06` it puts the seg1 (a, b) branches 36 times apart at N(≥ 8.8) (95th / 5th), against 2.1 on the margin and 3.5–8.9 on the other segments; seg1's b sd is 0.107. One great cluster (1960) drives it.

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (D-STA-08, D-IF-07, D-IS-09, D-ORC-05, D-ORC-06); `docs/methods/STATS.md` section 1 (what published models do: USGS 2023, NZ NSHM 2022, ESHM20, others, with pages), its row 30 and the note under the table; `orchestration/METHODS.md`, "STATS 30"; the papers it cites that are in `refs/` (michael_2026, rollins_2024, danciu_etal_2021, kagan_2002_b pp. 741–742, epri_2012); `src/psha9/stats/gr.py`, `run.py`, `extend.py`.

**Tasks:**
1. Before any code: one page for Pablo. First ask him which key points he thinks were missed, and write them down in his words. Then: what the uncertainty has to represent in the hazard model (the spread of the long-term rate of large events that enters the (a, b) branches), and what each candidate measures: (a) the cluster bootstrap as now; (b) an event bootstrap (USGS 2023, NZ NSHM 2022); (c) the maximum-likelihood covariance of (a, b), with the count variance widened for overdispersion (negative binomial, kagan_2002_b; NZ "N scaling"); (d) anything a read paper supports better. For each: the reference and page, what clustering it accounts for, and its weak point.
2. Trial, in `trials/stats07_uncertainty/` (trial, not used): the candidates on the interface margin and seg1–seg7, the three in-slab units and the four crustal classes of `stats-06`. Table and one figure per family: sd of b, the 5–95 % of N(≥ 5), N(≥ 7) and N(≥ 8.8 or Mmax − 0.3), and the ratio 95th / 5th. Add a check on synthetic catalogues with known clustering (an ETAS-like or cluster-resampled catalogue of the same size): which candidate covers the true long-term rate at its stated level.
3. Go through it with Pablo. He decides the method. Give your recommendation and what would change your mind.
4. After his decision: write the chosen uncertainty as new columns and (a, b) pairs in a new run `stats-10` = `stats-09` plus these (the maximum-likelihood values, tables, completeness and everything else unchanged; check they are identical). In the same run, save what FIG needs to redraw the FMD panels with bands: the binned weighted counts per unit (`fmd_counts.csv`) and the replicates or covariance of (b, rate, corner) (`fits_boot.npz` or `fits_cov.csv`).
5. Proposed wording for D-STA-08 and D-IF-07, with the reference and page.

**Out of scope:** the final-run changes of `PLAN.md` (not now); any change to the maximum-likelihood fits, completeness, declustering, classes or the catalogue. If the chosen method needs one of them changed, stop and say so.

**Time:** reading and the page under an hour; the trial runs minutes each (say before the synthetic check how long it takes); `stats-10` as a `stats-09` run.

**Done when:** Pablo has decided, `stats-10` exists and is identical to `stats-09` except for the new columns and files, the wording is proposed.

**Report:** below this brief, with the headings of CLAUDE.md (Decisions in Pablo's words as he makes them, not only at the end). Last chat line: "Report written to `orchestration/STATS.md`."

## Report STATS_07 (26–27 Nov)

### Done
**Task 1, the page for Pablo: how wide the band of a cumulative MFD should be (D-STA-08)**

*Your points.* None named as missed (the rule was not in mind). Your doubts, in your words: "can't a and b covariance be done from a traditional fit?"; "what about multinomial, as in Serafini's paper?"; "is it too crazy to bootstrap the whole catalog and get a,b uncertainty from that?"; "I'm hessitant to get uncertainties with NB, since its not the same Poisson model, and a NB only plays with a (counts > N), not b."

*What the band has to carry.* The three (a, b) branches (D-IF-07) stand for how well the catalogue fixes the long-term rate of large events, N(≥ 8.8, or Mmax − 0.3). Three things set it:
1. the number of independent events in the unit's table;
2. clustering: a sequence puts many events, some large, into one short window, so counts scatter more than Poisson (φ at Mw ≥ 7: seg1 4.7, margin 1.8, other segments 1.0–1.6, in-slab 1.0, crustal 1.0, Patagonia 1.4);
3. the lever arm: at Mw 8.8 the spread is mostly the b error times about 3.5 magnitude units. The corner is held fixed in every option below; its uncertainty is in the Mmax pad row and the moment-constrained model.
The band is our uncertainty about the long-term mean, not the scatter of the count we observed.

*A point the last discussion missed.* Seg1 is wide mainly because it has few independent events, not only because of 1960. Declustered, seg1 keeps 73 weighted events (Mw 5.0 complete only from 2000); their Poisson spread is b sd 0.105 (b/√N 0.107) and 19× at Mw 8.8. The cluster bootstrap of the full catalogue gives 0.107 and 36×. Seg6 goes the other way: 16× declustered, 8.9× with clusters; the margin is 2.0× either way (`stats-06/fits.csv`, `fits_declustered.csv`, nearest neighbour, tapered; on a declustered catalogue the cluster bootstrap is an event bootstrap). In-slab and crustal units barely cluster at Mw ≥ 7: the choice matters for the interface.
Also, 36× is not read from the replicates: D-IF-07 puts a normal on the (a, b) covariance, 10^(3.29 × 0.473) = 36. With one dominant cluster the replicates are lumpy (37 % without it, 26 % with it twice), so the normal is a weak link of (a) as now.

| | what it is | reference (read) | clustering it carries | weak point | seg1 / margin: b sd; band at 8.8 (95th / 5th) |
|---|---|---|---|---|---|
| (a) now | whole NN clusters resampled, each 0, 1, 2… times | none in PSHA; psha_chile8 construction (`psha_chile8/fits/FITS.md` section 3) | short-term, as NN defines it | no reference; lumpy with few clusters; rests on the NN links (1975 into 1960) | 0.107 / 0.025; 36× / 2.1× |
| (b) | single events of the full catalogue resampled | michael_2026 p. 789 and rollins_2024 p. 161, Fig. 7 (both for b only); psha_chile8 until 17 Nov (87–89 % coverage at nominal 90 %, synthetic catalogues without clustering) | none: every aftershock independent | too narrow where sequences dominate; the papers use it for b, not the rate | about 0.068 / 0.023 (b/√N, not run) |
| (c1) | Poisson covariance of the maximum-likelihood fit (the traditional fit; the multinomial gives the same b) | danciu_2021 pp. 46, 60 (declustered catalogue; 5 / 50 / 95 at 0.2 / 0.6 / 0.2; for the tapered Pareto only the median, p. 60); Weichert 1980 (no PDF); Serafini et al. (not read) | none | the Poisson model needs independent events, hence declustering (epri_2012 p. 3-37); on the full catalogue it is (b) | as (b) |
| (c2) | (c1) with the count widened: negative binomial, or NZ "N scaling" | kagan_2002_b p. 742 (NB for counts, short-term clustering "possibly incompletely"); rollins_2024 pp. 160–163 (N(≥ 5) from random 70–178-yr windows of 1843–2021; 2σ tails because the method underestimates) | short-term, on the count only | your point: it widens the count, not b; with our table the long-period bins help set b, so it misses part of seg1; φ comes from the same few clusters | not computed |
| (d1) | (c1) on the declustered catalogue, its spread put around the full fit | danciu_2021 pp. 46, 60 with epri_2012 p. 3-37 (Poisson on independent events) | through declustering: one event per cluster | full and declustered spreads are not the same thing; a cluster with several large events counts once; rests on NN | 0.105 / 0.024; 19× / 2.0× (exists in `stats-06`) |
| (d2) | count spread from analogues (whole annual-count series of similar regions strung together) | felzer_2013 pp. 4–5 (UCERF3; branches 5 / 50 / 95) | short and long term | no analogue for counts at Mw ≥ 8.8; b held fixed (b = 1 in UCERF3) | not computed |

(d1) on the other segments, 95th / 5th at the control magnitude against (a): seg2 4.7 / 4.1, seg3 3.6 / 3.6, seg4 4.2 / 3.5, seg5 5.4 / 6.2, seg6 16.2 / 8.9, seg7 6.7 / 8.0.

*My view now, before the trial.* For b, (a) does roughly what it was meant to: it gives the information of the independent clusters (seg1 0.107 against 0.105 declustered; margin 0.025 against 0.024). Its problem is that nobody publishes it, plus the normal on a lumpy set. (d1) gives nearly the same spread with the published ESHM20 method, applied where its Poisson premise holds, and the numbers exist. I lean to (d1) for the branches, (a) as a check in the supplement. Not (b) or (c1): they ignore clustering on the full catalogue. Not (c2) as it stands, for your reason. Weak spots of (d1): ESHM20 itself does not branch the tapered shape; seg6 widens from 8.9× to 16×.

*What would change my mind.* The synthetic check: clustered catalogues with a known long-term rate, the size and table of seg1 and of the margin. If (d1) covers the true N(≥ 7) and N(≥ 8.8) near 90 % and (a) over-covers, (d1). If (d1) under-covers (clusters with several large events) and only (a) covers, keep (a), stated in the paper as our construction, with the branches read from the replicates.

**Task 2, trial on the units of `stats-06`** (trial, not used; `trials/stats07_uncertainty/methods.py`, `methods.csv`, `figs.py`, `figs/`). Tapered fits, 2 000 resamples; (a) reproduces `stats-06` (b sd within 4e-6, N bounds within 0.04 %). (c1), (c2) and (d1) take each bin's count variance as the sum of squared event weights, as the bootstrap does; the textbook form (weighted count as a Poisson count) is in the columns `b_sd_textbook*`.

| unit | b sd: a / b / c1 / c2 / d1 | 95th / 5th at M_c: a / b / c1 / c2 / d1 |
|---|---|---|
| margin (8.8) | 0.025 / 0.018 / 0.018 / 0.018 / 0.025 | 2.1 / 1.7 / 1.7 / 2.1 / 2.0 |
| seg1 (8.8) | 0.107 / 0.054 / 0.055 / 0.055 / 0.099 | 32 / 4.7 / 4.7 / 7.7 / 16 |
| seg2 (8.8) | 0.041 / 0.033 / 0.033 / 0.033 / 0.052 | 4.0 / 2.6 / 2.6 / 4.4 / 4.4 |
| seg3 (8.2) | 0.035 / 0.044 / 0.042 / 0.042 / 0.052 | 3.5 / 2.8 / 2.8 / 4.5 / 3.6 |
| seg4 (8.4) | 0.042 / 0.043 / 0.042 / 0.042 / 0.056 | 3.5 / 3.1 / 3.0 / 3.2 / 4.2 |
| seg5 (7.9) | 0.065 / 0.058 / 0.057 / 0.057 / 0.074 | 6.3 / 3.6 / 3.5 / 4.0 / 5.1 |
| seg6 (8.8) | 0.059 / 0.056 / 0.054 / 0.054 / 0.090 | 8.6 / 5.1 / 4.8 / 6.9 / 13 |
| seg7 (8.8) | 0.058 / 0.055 / 0.054 / 0.054 / 0.065 | 7.9 / 4.9 / 4.7 / 5.5 / 6.5 |
| in-slab shallow (7.9) | 0.048 / 0.046 / 0.045 / 0.045 / 0.049 | 2.8 / 2.8 / 2.7 / 2.7 / 2.9 |
| in-slab intermediate (7.9) | 0.031 / 0.031 / 0.031 / 0.031 / 0.031 | 2.0 / 1.9 / 2.0 / 2.0 / 2.0 |
| Jujuy nest (7.1) | 0.098 / 0.097 / 0.095 / 0.095 / 0.098 | 4.7 / 4.5 / 4.5 / 4.5 / 4.8 |
| forearc (7.0) | 0.082 / 0.072 / 0.069 / 0.069 / 0.089 | 4.0 / 3.0 / 2.9 / 3.0 / 3.9 |
| arc (7.6) | 0.135 / 0.132 / 0.124 / 0.124 / 0.133 | 15 / 13 / 12 / 12 / 14 |
| backarc (7.4) | 0.242 / 0.089 / 0.089 / 0.089 / 0.174 | 122 / 4.9 / 5.1 / 6.6 / 23 |
| Patagonia (7.6, family b) | 0.076 / 0.048 / 0.048 / 0.048 / 0.067 | 7.1 / 4.8 / 4.3 / 4.5 / 5.8 |

- In-slab units, the Jujuy nest and the arc: the five methods agree within 25 % at M_c (no large clusters). The choice matters for the interface segments, the forearc and the backarc.
- (b) and (c1) agree everywhere (as they should: resampling single events is the Poisson covariance).
- The wide bands of (a) come from single sequences whose magnitudes differ from the unit's mix: seg1, the southern aftershocks of Maule 2010 (66 weighted events, 37 % of the count, largest Mw 6.6, mainshock in seg2) and the 1960 cluster (30, eight of Mw ≥ 7); the backarc, the 1977 San Juan sequence (26 + 5, 34 %); seg6, Iquique 2014 (78, 33 %).
- N(≥ 5): (a) and (c2) agree (margin 1.71 / 1.75; seg1 4.0 / 3.8); (b), (c1) and (d1) are 1.1–1.4 everywhere on the interface. The cluster dispersion at Mw ≥ 5 against single events is 60 on the margin, 36 on seg1, 10 on the backarc.

**Task 2, synthetic check** (trial, not used; `synth.py`, `synth_fig.py`; about 4 min on 8 cores, as estimated before the run). ETAS-like catalogues with a known long-term rate, 300 per case, sized and tabled like seg1, the margin and the backarc: the unit's tapered line (b, corner of `stats-06`) and table, branching ratio the unit's aftershock share (0.59, 0.49, 0.40), productivity exponent α 1.0 (agreed) and 0.8 (the Maule, Illapel and Iquique cluster sizes give 0.70–0.77), Omori delays (c 0.01 d, p 1.1, cut at 100 yr), 300 years of burn-in. Simplifications: weights 1, no magnitude errors, families known (the best case for (a) and (d1)), corner fixed at the truth. Coverage of the true value by the 5–95 % band (nominal 0.90):

| case, α | b: a / c2 / d1 / c1 | N(≥ 5): a / c2 / d1 / c1 | N(≥ M_c): a / c2 / d1 / c1 |
|---|---|---|---|
| seg1-like, 0.8 | 0.85 / 0.83 / 0.92 / 0.83 | 0.54 / 0.55 / 0.26 / 0.18 | 0.78 / 0.79 / 0.81 / 0.70 |
| seg1-like, 1.0 | 0.86 / 0.78 / 0.85 / 0.78 | 0.28 / 0.27 / 0.12 / 0.06 | 0.68 / 0.67 / 0.68 / 0.60 |
| margin-like, 0.8 | 0.90 / 0.84 / 0.90 / 0.84 | 0.71 / 0.72 / 0.26 / 0.20 | 0.86 / 0.83 / 0.80 / 0.73 |
| margin-like, 1.0 | 0.88 / 0.71 / 0.77 / 0.71 | 0.47 / 0.46 / 0.09 / 0.06 | 0.78 / 0.74 / 0.70 / 0.58 |
| backarc-like, 0.8 | 0.86 / 0.89 / 0.92 / 0.89 | 0.83 / 0.86 / 0.69 / 0.58 | 0.85 / 0.84 / 0.86 / 0.81 |
| backarc-like, 1.0 | 0.87 / 0.92 / 0.94 / 0.92 | 0.78 / 0.81 / 0.63 / 0.53 | 0.85 / 0.87 / 0.88 / 0.84 |

(b) equals (c1) within 0.04 everywhere. Note on (c2), after Pablo's question "Does kagan use the same graph for its nb model?": no. Kagan takes one negative-binomial parameter for all zones from global counts (υ 0.45 at m_t 5.8, from Kagan and Jackson 2000, not read) and uses it for the σ of the corner magnitude from the moment balance (kagan_2002_b p. 742, eq. 31), not for b or a fit band; he groups no events into sequences. Our (c2), like the large-event check, takes its dispersion from the nearest-neighbour sequences, the same grouping as the cluster bootstrap: it borrows the negative-binomial form, not Kagan's estimate. Most clustered quarter of the catalogues (dispersion at Mw 5 above its 75th percentile: seg1-like 11–19, margin-like 35–75, backarc-like 5; the real units, 36, 60 and 10, lie there): (a) covers 0.84–0.96 for b and 0.87–0.99 for every rate; (c2) 0.76–0.99 for N(≥ 5) and N(≥ 7) but 0.72–0.92 at M_c and 0.51–0.93 for b; (d1) 0.15–0.87 for the rates; (b) and (c1) 0.08–0.80.
- The fit itself is unbiased on average but skewed: in a typical catalogue the rates come out below the long-term mean (median estimate / truth: seg1-like 0.58–0.85, margin-like 0.82–0.97), because the mean is carried by rare great sequences. No band fixes that in every catalogue; (a) widens most where it happens.
- (d1) measures the spread of the mainshock rate, not of the full rate: it is the best band for b and among the worst for the counts.
- (c2) confirms Pablo's point: widening the count alone fixes N(≥ 5) and N(≥ 7), not b, so at M_c it falls short on the clustered seg1-like and margin-like catalogues.
- Median 95th / 5th at M_c on the synthetic catalogues: seg1-like (a) 8–11, margin-like 2.0–2.2, backarc-like 8–9; the real seg1 (32) and backarc (122) are in the upper tail.

*My view after the check (changed).* The page leaned to (d1); the check does not support it. (a) is the only method that covers the true long-term rate near its stated level on catalogues as clustered as ours, for b and for every rate. Its weak points stay: no published reference (the synthetic check is its support, and the paper should say so), and on seg1 and the backarc it gives very wide branches because one or two sequences are a third of the unit. Recommendation: keep (a); write the check into the paper and the supplement.

*References for the band (Pablo: "Can you check the Kagan Jackson 2010 paper I placed in the referecnces? ... tell me if there is anyother reference where we can justify our confidence margin").* `refs/kagan_jackson_2010.pdf` is Kagan, Y.Y. (2010), Statistical distributions of earthquake numbers: consequence of branching process, GJI 180, 1313–1328, a single-author paper; I call it `kagan_2010` below.
- The model behind (a). Kagan treats seismicity as a Poisson cluster process: clusters (a mainshock and its family) occur as a Poisson process, and the events within a cluster are dependent (kagan_2010 p. 1314). The total count is then negative binomial when cluster sizes follow the logarithmic law (eqs 9–10, p. 1315). Resampling whole sequences with Poisson(1) multiplicities is the same model with the observed sequence sizes in place of the logarithmic law: its count variance is the sum of the squared sequence sizes, the compound-Poisson variance. So (a) and Kagan's negative binomial are one model. (a) is non-parametric, and because each resampled sequence carries its own magnitudes, it also moves b; the negative binomial cannot (Pablo's objection).
- The count part of (c2) is published: σ of the rate = √(λ(1 + a)/N), where 1 + a is the variance-to-mean ratio of the counts per window (Evans 1953 p. 203, not read, quoted as eq. 32 in kagan_2010 p. 1317). Our φ is the same 1 + a, computed from the sequences instead of from time windows; the two are equal when the windows are longer than the sequences.
- Dispersion grows with the magnitude range: the negative binomial tends to Poisson as the threshold nears the maximum (eq. 23, p. 1316; Fig. 14, p. 1325). This is why φ5 is 60 on the margin and 36 on seg1 but 10 on the backarc. Global subduction zones, annual counts: variance-to-mean 27 at PDE m ≥ 5 and 4.0 at CMT m ≥ 5.8 (Tables 1–2, p. 1324, 1 + a). Our values are of the same order, but annual windows cut long sequences, so the numbers are not directly comparable.
- Limits Kagan states. The results hold only for windows longer than the largest cluster; for the largest events the sequences last about as long as the catalogue; long-term modulation is not modelled (p. 1318). The negative binomial fails in short windows (p. 1321). In southern California, Poisson is rejected below m 6.5, and the larger events might be as clustered if the catalogue held larger ones (p. 1322). Errors from the Hessian may mislead when the likelihood is not elliptical (p. 1321), which favours percentiles of the replicates over a normal (the D-IF-07 question).
- On declustering: declustered catalogues are "not unique and usually not fully reproducible" (p. 1313), a point against (d1).
- What it does not give: no b uncertainty and no resampling. Kagan identifies no clusters ("has not been attempted", p. 1318). It supports the model behind (a) and its count part, not its b part. Its negative-binomial limits are meant for forecast tests of counts (p. 1325).

Other references (only those marked with a page were read):
- michael_2026 p. 788: the USGS takes the total rate and b from the full catalogue (after Marzocchi and Taroni 2014, not read), because declustering biases b (Llenos and Michael 2020, not read): support for fitting the undeclustered catalogue, and against (d1). p. 807: a Poisson model cannot capture clustering.
- Rastin et al. (2024), Estimation of uncertainty in the average rate of earthquakes exceeding a magnitude threshold, SRL 95, 201–213, doi 10.1785/0220230242; not read, not in `refs/`. NZ NSHM 2022: the rate band from rate variability over several timescales, including clustering; 2σ N scaling [0.59, 1.41] (rollins_2024 p. 163; michael_2026 p. 807). This is the closest published method to ours for the count. It should be read before the wording.
- rollins_2024 p. 179: proposes negative-binomial rate models for the next NZ NSHM.
- Llenos and Michael (2020), ROBERE, BSSA 110, 1172–1190: rates from ETAS fitted to the full catalogue, keeping the full-catalogue b; the parametric counterpart of our synthetic check (not read).
- Lombardi and Marzocchi (2010), BSSA 100(5A), 2293–2300: the Poisson assumption about rate variability fails for clustered seismicity (only the abstract seen, not read).
- For the resampling itself (statistics): Field and Welsh (2007), Bootstrapping clustered data, JRSS B 69, 369–390. Per the abstract (not read), resampling whole clusters gives consistent variances whether or not the dependence within clusters is modelled; Davison and Hinkley (1997), hierarchical data, not read.
- Worth getting from kagan_2010's list (not read): Kagan and Jackson (2000), GJI 143, 438–453 (negative binomial in forecasts; source of the υ in kagan_2002_b); Bartlett (1978), ch. 3.41, p. 83 (cluster process → negative binomial); Vere-Jones (1970), JRSS B 32, 1–62; Lombardi and Marzocchi (2007), JGR 112, B02303 (clustering of large global earthquakes); Kagan and Jackson (1991), GJI 104, 117–133 (long-term clustering).
- A web search found no seismology paper that resamples whole sequences for both b and the rate (the search was not exhaustive). The claim for (a) then rests on three supports: Kagan's cluster model, the cluster bootstrap from statistics, and our synthetic check.

*Pablo's two points (27 Nov; his words under Decisions).*
- Plotted points (the empirical MFD). For each 0.1 bin: the events after that bin's completeness year (weighted by class and magnitude error), divided by the bin's complete years. The cumulative point at M is the sum of these rates over the bins at and above M (`trials/stats07_uncertainty/methods.py` `observed`; the same in `src/psha9/stats/figs.py` `fmd`, line 77). The fit uses the same counts and years. seg1, grouped by window: Mw 5.0, 21.3 events / 27 yr = 0.79 per yr; 5.1–6.9, 147.0 / 63 yr = 2.34; 7.0–7.4, 5.7 / 122 yr = 0.047; 7.5–8.4, 3.6 / 197 yr = 0.018; ≥ 8.5, 1.3 / 477 yr = 0.003; N(≥ 5) observed 3.20, fit 3.11. The caption should say that each bin is scaled by its own complete years.
- Clustering and 70 years. Writing the rate per 70 years changes nothing, since it only rescales time. The band is the error of the long-term rate estimated from these windows. That error depends on how many independent pieces each window holds, not on how many events. On seg1, the 63-yr window holds 147 events at Mw 5.1–6.9, but about a third of them come from one sequence (Maule 2010). A different 63 years without a great event would give a count about a third lower. That is exactly the 70-yr variability Pablo means. Short-term clustering is what produces it: it does not average out over 70 years, because the whole sequence falls inside the window (kagan_2010 p. 1318: the theory needs windows longer than the largest cluster). It would average out only over windows holding many great sequences, that is, centuries on seg1. Above Mw 7 it hardly matters (dispersion φ7: margin 2.2, seg1 5.5, seg6 1.9, backarc 1.0).
- Why b moves too (my reading, not tested). b comes from the ratio of the small-magnitude rates (short windows) to the large-magnitude rates (long windows). A great sequence inside the short window raises the first and leaves the second, so b moves with it. This would explain why resampling whole sequences doubles the sd of b on seg1 (0.107 against 0.054) and the backarc (0.242 against 0.089), but barely changes it on seg6 (0.059 against 0.056). It would also explain why the single-event bootstrap undercovers b on the synthetic catalogues, whose magnitudes are independent of the clustering. A run of the synthetic check on a flat table (one window for all bins) would test this.
- Suggested wording for the paper, without "clustering" up front: the band measures how well each completeness window samples the long-term rate when events come in sequences; the unit resampled is the sequence.

*Negative binomial from counts in time windows, no sequences (trial, not used; `nb_window.py`, `fmd_nb.py`, 3 s).* Pablo's point: (a) needs the nearest-neighbour sequences, and the negative binomial as Kagan fits it does not. Kagan fits it from counts per time interval (kagan_2010 p. 1317, eqs 27–31) and identifies no clusters (p. 1318). Here: D = the variance of the weighted count in windows of 1 or 5 years over its Poisson variance (D = 1 + a of Evans), windows inside each completeness epoch (the years with the same bins complete). The count variance of the fit at fixed b is multiplied by D; b keeps its Poisson variance (the (c2) form with D in place of φ). Note that (a) removes no events either: the fit uses the full catalogue, and only the resampling uses the sequences.

| unit | dispersion: sequences / 1 yr / 5 yr | 95th/5th of N(≥ 5): (a) / NB 1 yr / NB 5 yr | at M_c: (a) / NB 1 yr / NB 5 yr | b sd: (a) / NB |
|---|---|---|---|---|
| margin | 60 / 55 / 87 | 1.7 / 1.7 / 2.0 | 2.1 / 2.1 / 2.3 | 0.025 / 0.018 |
| seg1 | 36 / 32 / 41 | 4.0 / 3.5 / 4.1 | 32 / 7.3 / 8.1 | 0.107 / 0.055 |
| seg2 | 82 / 75 / 99 | 3.1 / 3.0 / 3.6 | 4.1 / 4.3 / 4.9 | 0.041 / 0.033 |
| seg6 | 34 / 42 / 47 | 3.0 / 3.6 / 3.9 | 8.6 / 7.5 / 7.8 | 0.059 / 0.054 |
| in-slab, shallow | 3.6 / 9.4 / 13.5 | 1.2 / 1.4 / 1.6 | 2.8 / 2.8 / 2.9 | 0.048 / 0.045 |
| forearc | 4.2 / 16 / 20 | 1.5 / 2.3 / 2.4 | 4.0 / 3.7 / 3.9 | 0.082 / 0.069 |
| backarc | 10 / 12 / 1.5 | 2.5 / 3.0 / 1.5 | 122 / 6.9 / 5.1 | 0.242 / 0.089 |

All units in `nb.csv`.
- On the interface the yearly dispersion matches the one from the sequences (margin 55 against 60, seg1 32 against 36, seg2 75 against 82). So the nearest-neighbour links do not drive the count part of (a): this is a check on (a) without sequences.
- For the count, the negative binomial from yearly counts gives the same band as (a) on the interface (N(≥ 5): margin 1.7 and 1.7, seg1 3.5 against 4.0) and needs no declustering.
- Its weak points:
  - It moves only the count, so at M_c it stays near the Poisson band where one sequence also moves b (seg1 7.3 against 32, backarc 6.9 against 122, seg5 4.0 against 6.3). The synthetic check showed that count-only bands undercover at M_c on clustered catalogues.
  - D depends on the window length, a free choice (margin 55 at 1 yr, 87 at 5 yr; kagan_2010 Tables 1–3 and Fig. 15, pp. 1323–1325, show the same). With few windows it is unstable: the backarc has only 7 windows of 5 yr in its Mw ≥ 5 epoch and gives D = 1.5.
  - On in-slab and crustal units D is 2–4 times the sequence dispersion. The windows count every change of rate within the epoch, not only sequences: events of different sequences in the same year, and changes of the network.
- What would give both b and the count without sequences: resample whole years (or blocks of years) within each completeness epoch, a block bootstrap. Each year carries its own magnitudes, so b moves too. It has the same model as (a) (kagan_2010 p. 1314) and the same window-length choice as the negative binomial. Run below at Pablo's request.

*Why we resample at all (Pablo: "I still dont understand why are we resampling").* We have one catalogue, so one history, and the fit gives one line. The branches need to know how different the line would be after another, equally likely history of the same length. History cannot be rerun, so we build many pretend catalogues from pieces of the real one and refit each; the spread of the refits is the band (the bootstrap; Efron 1979, not read). The one real choice is the piece. It must be something whose pieces occur independently of each other:
- single events: no, aftershocks come with their mainshock, so the band is too narrow;
- whole sequences: yes, but we need the nearest-neighbour links;
- whole years or 5-yr blocks: yes, roughly, and no links are needed.

The negative binomial skips the pretend catalogues and uses a formula, the Poisson spread times the dispersion, and only for the count.

*Year blocks resampled (trial, not used; `year_blocks.py`, `fmd_years.py`, 52 s for 2000 resamples of every unit and both block lengths).* Within each completeness epoch, the whole years counted back from its end are resampled in blocks of 1 or 5 consecutive years. Each block starts at a random year and wraps round the epoch's end (a circular block bootstrap, Politis and Romano 1992, not read). Every drawn year brings all its events, and the tapered fit is redone. The first try kept the part block at an epoch's start fixed. On the backarc this fixed San Juan 1977, because the 1976–1990 epoch holds only two 5-yr blocks, and the band collapsed (×1.6). The circular blocks remove that.

| unit | b sd: (a) / NB / 1-yr / 5-yr blocks | 95th/5th at M_c: (a) / NB 1 yr / 1-yr / 5-yr blocks | at Mw 5: (a) / NB 1 yr / 1-yr / 5-yr blocks |
|---|---|---|---|
| margin | 0.025 / 0.018 / 0.030 / 0.032 | 2.1 / 2.1 / 2.0 / 2.1 | 1.7 / 1.7 / 1.7 / 1.9 |
| seg1 | 0.107 / 0.055 / 0.100 / 0.096 | 32 / 7.3 / 14 / 14 | 4.0 / 3.5 / 3.3 / 4.0 |
| seg5 | 0.065 / 0.057 / 0.065 / 0.082 | 6.3 / 4.0 / 6.1 / 9.9 | 1.8 / 1.9 / 1.8 / 1.9 |
| seg6 | 0.059 / 0.054 / 0.066 / 0.070 | 8.6 / 7.5 / 12 / 9.5 | 3.0 / 3.6 / 3.6 / 3.8 |
| arc | 0.135 / 0.124 / 0.135 / 0.106 | 15 / 13 / 14 / 8.1 | 1.7 / 2.0 / 2.0 / 1.9 |
| backarc | 0.242 / 0.089 / 0.211 / 0.237 | 122 / 6.9 / 87 / 115 | 2.5 / 3.0 / 2.8 / 2.8 |

All units in `years.csv`.
- Year blocks reproduce (a) without any sequences: b moves as in (a) (backarc 0.21–0.24 against 0.24, seg1 0.10 against 0.11), and the band at M_c is close to (a) on every unit except seg1. The negative binomial stays near Poisson at M_c (backarc 6.9).
- seg1 at M_c: 14 with year blocks against 32 with (a). Likely cause (not tested): the nearest-neighbour links put 1975 (Mw 7.7) and 1962 (Mw 7.1) in the 1960 sequence, which year blocks cannot join. Each time (a) draws the 1960 sequence it adds four more Mw ≥ 7 events. This is the link flagged earlier as a weak point of (a).
- Weak points:
  - The block length is a free choice. Mostly it changes little, but seg5 goes from 6.1 to 9.9 and the arc from 14 to 8.1.
  - Sequences longer than a block are cut (Maule's aftershocks over 2010–2012 with 1-yr blocks).
  - Short epochs give few blocks: the backarc's 1976–1990 epoch has 14 years.

*Synthetic check of the year blocks (trial, not used; `synth_years.py`, `synth_years_fig.py`, 3.5 min on 8 cores; Pablo asked for it to choose the block length).* The 1800 catalogues of `synth.py` (same seeds, checked equal), 500 resamples. Coverage of the true value by the 5–95 % band (nominal 0.90), most clustered quarter (where the real units lie), α 0.8 / 1.0:

| case | b: sequences / 1-yr / 5-yr | N(≥ 5): sequences / 1-yr / 5-yr | N(≥ M_c): sequences / 1-yr / 5-yr |
|---|---|---|---|
| seg1-like | 0.84, 0.88 / 0.80, 0.73 / 0.79, 0.76 | 1.00, 0.99 / 0.73, 0.77 / 0.77, 0.79 | 0.89, 0.87 / 0.77, 0.69 / 0.79, 0.71 |
| margin-like | 0.91, 0.88 / 0.85, 0.79 / 0.85, 0.83 | 0.99, 0.99 / 0.71, 0.73 / 0.88, 0.80 | 0.92, 0.93 / 0.84, 0.81 / 0.84, 0.85 |
| backarc-like | 0.96, 0.88 / 0.92, 0.91 / 0.88, 0.88 | 0.95, 0.97 / 0.81, 0.84 / 0.77, 0.84 | 0.95, 0.93 / 0.92, 0.89 / 0.83, 0.85 |

All catalogues, all methods (with the count widened and single events) in the log `synth_years.log` and `figs/synth_years.png`. Median 95th/5th at M_c (seg1-like): sequences 8.3–10.9, 1-yr blocks 6.7–9.0, 5-yr blocks 6.5–8.6.
- Year blocks undercover on the clustered catalogues. At M_c they cover 0.69–0.79 on seg1-like and 0.81–0.85 on margin-like, against 0.87–0.93 for whole sequences. They beat single events everywhere (0.47–0.64 there) and the count widened for b (0.51–0.79), but not whole sequences. The reason: sequences longer than a block are cut, and the synthetic aftershocks run up to 100 yr.
- 5 yr is not better than 1 yr. It is better on margin-like N(≥ 5) (0.80–0.88 against 0.71–0.73) and worse on backarc-like M_c (0.83–0.85 against 0.89–0.92). Longer blocks keep more of a sequence together, but leave too few blocks in the short epochs (5 in seg1's 27-yr epoch).
- Limit of the check: the synthetic families are known exactly, which is the best case for whole sequences. In the real catalogue the nearest-neighbour links have errors (1975 and 1962 joined to 1960 on seg1). So on seg1 the truth may lie between the year blocks (14) and the whole sequences (32).
- My view: this check reverses the reason to prefer year blocks. They remove the links but give bands too narrow by 0.1–0.2 in coverage where it matters (seg1, margin at M_c). I would keep whole sequences for the branches and show the year blocks in the supplement, as the check that the links drive the band only on seg1. If Pablo keeps year blocks: 1 yr, the unit of the MFD, since 5 yr is no better.

*A reviewer's view of the methods (27 Nov; Pablo: "Argue in favor and against each method. Act like a reviewer"; `widths.py`, `figs/widths.png`, trial, not used).* Where the methods differ, 95th / 5th of the band (sd for b; single events and both negative binomials share the Poisson b):

| unit | N(≥ 5): single / NB 1-yr / NB clusters / 1-yr blocks / sequences | N(≥ M_c), same order | sd of b: Poisson / 1-yr blocks / sequences |
|---|---|---|---|
| margin (8.8) | 1.08 / 1.72 / 1.75 / 1.68 / 1.72 | 1.7 / 2.1 / 2.1 / 2.0 / 2.1 | 0.018 / 0.030 / 0.025 |
| seg1 (8.8) | 1.25 / 3.5 / 3.8 / 3.3 / 4.0 | 4.7 / 7.3 / 7.7 / 14 / 32 | 0.054 / 0.100 / 0.107 |
| seg6 (8.8) | 1.23 / 3.6 / 3.2 / 3.6 / 3.0 | 5.1 / 7.5 / 6.9 / 12 / 8.6 | 0.054 / 0.066 / 0.059 |
| backarc (7.4) | 1.38 / 3.0 / 2.7 / 2.8 / 2.5 | 4.9 / 6.9 / 6.6 / 87 / 122 | 0.089 / 0.211 / 0.242 |

- Pablo is right on most of it. Once clustering is in, the four other methods agree at Mw 5 within about 25 % on every unit but the forearc (1.5 times), and at M_c within 1.5 times on 10 of 15 units, 1.6–1.7 times on seg5, seg6 and Patagonia. They part at M_c only on seg1 (4.4 times) and the backarc (19 times), and on b only there and in Patagonia. Single events are the one method clearly off: 1.6–3 times narrower at Mw 5 on the interface units.
- Where the choice still reaches the hazard: the interface (a, b) branches (D-IF-07) are read at N(≥ 8.8), so seg1's branches are 7.7 times apart with the negative binomial and 32 times apart with whole sequences.
- Single events, or the Poisson covariance of the fit (Weichert 1980, no PDF). For: the standard; ESHM20, the Chilean models and USGS 2023 on the full catalogue do it (`docs/methods/STATS.md` section 1); nothing to explain. Against: the fit uses the full catalogue but treats its events as independent, while the paper's own large-event check uses a negative binomial because they are not, and michael_2026 p. 807 says a Poisson model cannot capture clustering. On the clustered synthetic catalogues it covers N(≥ 5) 0.08–0.43 (nominal 0.90). A reviewer would reject it for the full-catalogue half of the rate convention; it is fine for the declustered half.
- Negative binomial from 1-yr counts, b Poisson. For: the closest practice of a national model on a full catalogue: NZ NSHM 2022 stretches the rate for overdispersion ("N scaling", 0.74–1.40 at 2σ) and takes b from an event bootstrap (rollins_2024 pp. 155, 160–163); the formula is kagan_2010 eq. 32, p. 1317; no links; one paragraph. Against: kagan_2010 p. 1318 asks for windows longer than the largest cluster, and 1-yr windows split 1960; the window length is free (backarc 6.9 at 1 yr, 5.1 at 5 yr); b keeps the Poisson band, which covers b 0.51–0.79 on the clustered seg1- and margin-like catalogues; and it would be a second dispersion beside the check's, measured another way, for the same thing.
- Negative binomial with the cluster dispersion ((c2), the dispersion of the large-event check). For: nothing new. The paper already has this negative binomial in the large-event check (`stats/gr.py:dispersion`, there at Mw ≥ 7 and ≥ 8, here at Mw ≥ 5) and already has the clusters (D-STA-13a, the two doubtful links named). It is Kagan's cluster model (kagan_2010 pp. 1314–1315), and it gives nearly the numbers of the 1-yr counts on every unit. Against: the same b as Poisson, as above; it needs the links (already in the paper); stretching the Poisson band of a fit by the dispersion is our own step (no published use found); coverage at M_c 0.72–0.83 on seg1-like, 0.89–0.92 on margin-like.
- Whole sequences resampled (now). For: it carries clustering into b too; the best coverage on the synthetic catalogues (0.84–0.93 for every quantity); the clusters are the paper's own; the cluster bootstrap is standard statistics (Davison and Hinkley 1997, not read). Against: no published hazard model does it (`docs/methods/STATS.md` section 1). Seg1's ×32 comes from the resamples without the 1960 sequence (about 37 % of them), a sequence that holds 1962 and 1975 by links that may be wrong, and seg1's 95th exceeds the moment budget in 12 % of resamples (D-STA-17). The backarc's ×122 is San Juan 1977 alone. A reviewer would ask how the band moves with the links: more paper.
- Year blocks. For: no links; UCERF3 resampled whole annual-count series (felzer_2013 pp. 3–4). Against: UCERF3 kept each 38-yr series whole "to preserve correlation in seismicity rates" from year to year (felzer_2013 p. 3), which 1-yr blocks throw away; the block length is free; they undercover (0.69–0.85 at M_c); and they are a third new thing to explain.
- On Pablo's point that a GR fit fails for the great events anyway. For: at M_c the rate is an extrapolation, and the shape, corner and Mmax move it more than any of these bands, so a reviewer will care more about the shape than about ×14 or ×32. Against: this catalogue does not show it, since every unit passes the Mw ≥ 7 and ≥ 8 check; whether great events are characteristic is disputed (kagan_2012, not read); and since the branches are read at 8.8, the method reaches the hazard in any case.
- My view as reviewer: if coverage decides, whole sequences; if one referenced overdispersion model with nothing new decides, the negative binomial with the cluster dispersion, the same as the check. Year blocks lose on both counts. My recommendation changes to the negative binomial with the cluster dispersion because Pablo's criterion is now the second one, not because the numbers changed. Its cost: seg1's branches 7.7 times apart instead of 32, and the b band too narrow on seg1 and the backarc, stated as a limitation, as NZ NSHM and USGS 2023 do with their Poisson b.

*Method paragraphs, drafts for the paper (27 Nov; Pablo asked for one per method: whole sequences, the negative binomial with the cluster dispersion, the negative binomial from yearly counts).* Numbers from the trial (`methods.csv`, `nb.csv`, `synth.csv`); "Section X" is the large-event check.

(1) Whole sequences resampled.
> The uncertainty of each fit comes from 2 000 bootstrap resamples of whole earthquake sequences. A sequence is a cluster of the nearest-neighbour method used for declustering (Zaliapin and Ben-Zion 2013): a mainshock with its foreshocks and aftershocks. Nothing is removed from the catalogue; the clusters only say which events belong together. In each resample every sequence enters a random number of times drawn from a Poisson distribution of mean 1 (none, once, twice, …), all its events together, and the fit is redone with the corner magnitude fixed; a unit that takes the b of its family takes that family's resampled b. A resample can therefore hold the 1960 Valdivia sequence twice or not at all, and the clustering moves both the rate and b. The band of the cumulative rate is the 5th–95th percentile of the resamples at each magnitude. Resampling clusters is a standard bootstrap for dependent data (Davison and Hinkley 1997), but we know of no hazard model that resamples seismic sequences, and the band depends on the nearest-neighbour links. It is widest where one sequence dominates: on segment 1 the 5th percentile of N(≥ 8.8) comes from the resamples without the 1960 sequence (37 % of them), to which the 1962 and 1975 events are linked, and the 5th and 95th percentiles are 32 times apart. On synthetic clustered catalogues the band holds the true rate and b in 84–100 % of cases (nominal 90 %).

(2) Negative binomial with the cluster dispersion.
> The uncertainty of each fit is that of a Poisson cluster process, in which sequences, not single events, occur independently, so that the counts follow a negative binomial rather than a Poisson distribution (Kagan 2010, pp. 1314–1315). The covariance of the rate and b is first that of the maximum-likelihood fit, the inverse of its Fisher information with the corner magnitude fixed. The variance of the rate at fixed b is then multiplied by the dispersion φ = Σc² / Σw², where c is the weighted number of events of Mw ≥ 5 in each nearest-neighbour cluster (Zaliapin and Ben-Zion 2013) and w the weight of each event; φ = 1 when every event stands alone. Σc² is the count variance of the cluster process, the variance the large-event check uses (Section X). Nothing is removed from the catalogue. The band of the cumulative rate is the 5th–95th percentile of a normal distribution of log10 N(≥ M) with this covariance. φ is 60 for the whole margin, 5–82 for the segments and 1.1–10 for the in-slab and crustal units. Only the rate is widened: b keeps the spread of independent events, as in the New Zealand 2022 and USGS 2023 models, which take b from a bootstrap of single events (Rollins et al. 2024, p. 161; Michael and Llenos 2026, pp. 787–794). Where one sequence dominates, the spread of b is therefore too narrow: on synthetic clustered catalogues the band holds the true b in 51–79 % of the margin- and segment-1-like cases (nominal 90 %), and the true rate at Mw 5 in 87–99 %.

(3) Negative binomial from yearly counts.
> The uncertainty of each fit allows for the overdispersion of earthquake counts without grouping the events into sequences. The covariance of the rate and b is first that of the maximum-likelihood fit, the inverse of its Fisher information with the corner magnitude fixed. The variance of the rate at fixed b is then multiplied by D, the variance of the weighted counts in 1-yr windows over their Poisson variance. D is measured on the events of the fit within each completeness period (the years with the same magnitudes complete), with the windows counted back from the period's end; it is the 1 + a of the negative binomial in Kagan (2010, eq. 32, p. 1317). The New Zealand 2022 model stretches its rates for the same overdispersion (Rollins et al. 2024, pp. 155, 161–163). The band of the cumulative rate is the 5th–95th percentile of a normal distribution of log10 N(≥ M) with this covariance. D is 55 for the whole margin and 32 for segment 1. Only the rate is widened; b keeps the spread of independent events, as in the New Zealand and USGS models. Kagan (2010, p. 1318) asks for windows longer than the largest cluster, so that D holds all of the clustering; no window that fits our completeness periods holds the aftershocks of the 1960 Valdivia earthquake, which is a limitation of the method. On segment 1 the 5th and 95th percentiles of N(≥ 8.8) are 7 times apart, against 32 when whole sequences are resampled; the difference comes mostly from b.

Closing sentence for any of the three (D-IF-07):
> For the interface units, three (a, b) pairs carry this uncertainty into the source model: the fit, and the pairs at the 5th and 95th percentiles of N(≥ 8.8, or Mmax − 0.3 if lower), each the expected (a, b) at that percentile under the covariance of the fit, weighted 0.185, 0.63 and 0.185 (extended Pearson–Tukey; Keefer and Bodily 1983).

Notes on the drafts:
- In (2) the trial divides by Σw² and the large-event check divides Σc² by Σc (variance over mean). Both rest on the same variance Σc²; the check's φ is 15–20 % lower (40 % for the forearc), because the weights are below 1. A run would take Σc² / Σw² for the band and keep the check as it is.
- In (3), Pablo said the window length does not matter. At Mw 5 it moves the band by up to 25 % on 14 of 15 units with 5-yr windows, but the backarc's D drops from 12 to 1.5 (its 1976–1990 period gives two 5-yr windows), so 1 yr is the safer choice. 3-yr windows were not computed. (3) was not run on the synthetic catalogues.
- Not read or not in REFERENCES: Davison and Hinkley 1997 (not read), Zaliapin and Ben-Zion 2013 (not in REFERENCES), Keefer and Bodily 1983 (no PDF); kagan_2010 is the key proposed for the file `refs/kagan_jackson_2010.pdf`.
- Pablo found none of the three readable; to be rewritten in plain words once the method and window are chosen.

*How long a sequence lasts (Omori–Utsu; trial, not used; `omori.py`, `omori_fig.py`, 3 s; Pablo asked for it to choose the window of the negative binomial from counts).* Three limitations of that method, not one: windows shorter than a sequence split it (D too small), which the duration measures; b keeps the independent-events spread, whatever the window; and longer windows leave fewer windows per completeness period (the backarc's D 12 at 1 yr, 1.5 at 5 yr).

How it is done: every mainshock of Mw ≥ 7.7 since 1964; the events after it within one rupture length of its epicentre (strasser_etal_2010 p. 944, interface or in-slab) and above the margin's completeness (Mw 5.1 before 1990, 5.0 from 1990); the window ends at the next such mainshock in the same area, at the catalogue's end or after 20 yr. Fitted by maximum likelihood (Ogata 1983, not read) with an Omori–Utsu rate on a constant background, μ + K / (t + c)^p, each sequence alone and all together with one c and p. 1960 cannot be fitted: Mw 5 is complete only from 1964.

- The 90 % time of the whole Omori tail does not exist here. p is 1.01–1.05 on every well-recorded sequence (1.03 for all together, c 79 min), and with p near 1 the number of aftershocks keeps growing like log t, so 90 % of the total comes after 10^16–10^76 yr. A finite duration needs an end: the time Tbg at which the sequence's rate falls back to the background of its area, and T90, the time of 90 % of the aftershocks above the background before Tbg.

| sequence | events | p (alone) | Tbg, yr: alone / together | T90, yr: alone / together |
|---|---|---|---|---|
| 1966 Mw 7.7 | 30 | 1.96 (poorly fitted) | 0.12 / 0.25 | 0.04 / 0.11 |
| 1971 Mw 7.8 | 70 | 0.97 | 1.1 / 0.49 | 0.61 / 0.20 |
| 1985 Mw 7.9 | 165 | 1.02 | 3.5 / 3.0 | 1.2 / 0.96 |
| 1995 Mw 8.0 | 60 | 1.04 | 3.2 / 4.2 | 0.88 / 1.3 |
| 2001 Mw 8.4 | 174 | 1.21 | 0.58 / 1.4 | 0.11 / 0.49 |
| 2005 Mw 7.8, in-slab | 88 | 2.39 (c at its bound) | 0.17 / 0.07 | 0.12 / 0.03 |
| 2007 Mw 7.7 | 33 | 2.50 (at its bound) | 0.23 / 2.9 | 0.04 / 0.95 |
| 2010 Mw 8.8 | 658 | 1.02 | 5.1 / 4.3 | 1.7 / 1.3 |
| 2014 Mw 8.1 | 149 | 1.01 | 1.8 / 1.8 | 0.59 / 0.64 |
| 2015 Mw 8.3 | 263 | 1.05 | 1.3 / 1.8 | 0.39 / 0.61 |

- 90 % of every sequence's aftershocks above the background come within 1.3 yr (fitted together), 1.7 yr for Maule fitted alone. The sequences stand above the background of their area for 0.1–5 yr, the longest Maule (4.3–5.1 yr) and Antofagasta 1995 (3.2–4.2 yr).
- So 1-yr windows split the large sequences, 2-yr windows hold 90 % of each when the window starts with the mainshock, and 5-yr windows hold the whole time above the background. Calendar windows start anywhere, so a sequence usually spans two windows of any length.
- These durations are upper values for the units: the background here is that of one rupture length, and against a whole unit's larger background a sequence fades sooner.
- My view: 2 yr as the single rule (the window holds 90 % of the largest instrumental sequence, Maule, above the background), between the split of 1 yr and the few windows of 5 yr. D and the bands for 2-yr windows are not computed.

*`stats-10`: the three bands of every fit (task 4, after Pablo's decision; `python -m psha9.stats.uncertainty`, 32 s on 10 processes).* `stats-10` is `stats-09` with three methods for every fit, full and declustered, both shapes:
- whole nearest-neighbour sequences resampled (2 000 times): the columns already in the fit tables, unchanged;
- the negative binomial from 2-yr counts: the Poisson covariance with the variance of the rate multiplied by D, the variance of the 2-yr counts over their Poisson variance (columns `nb_…`, D in `nb_D`);
- the Poisson covariance of the fit (columns `poisson_…`).

Each method has its b sd, (a, b) covariance, 5–95 % of N(≥ 5, 6, 7, 8) and, for the interface units, its (a, b) branches (D-IF-07). The fits were redone from the `stats-09` inputs, and every `stats-09` column is reproduced exactly (largest difference 0.0 in `fits.csv` and `fits_declustered.csv`, the bootstrap columns included); the files carry the `stats-09` values with the new columns appended. Full catalogue, tapered line:

| unit | D (2 yr) | sd of b: sequences / NB = Poisson | N(≥ 5) 95th/5th: sequences / NB / Poisson | branches 95th/5th of N(≥ 8.8): sequences / NB / Poisson |
|---|---|---|---|---|
| margin | 55 | 0.025 / 0.018 | 1.72 / 1.71 / 1.08 | 2.06 / 2.10 / 1.68 |
| seg1 | 32 | 0.107 / 0.055 | 3.99 / 3.52 / 1.25 | 36.1 / 7.30 / 4.74 |
| seg2 | 80 | 0.041 / 0.033 | 3.09 / 3.12 / 1.14 | 4.10 / 4.40 / 2.60 |
| seg3 (8.2) | 50 | 0.035 / 0.042 | 2.78 / 3.60 / 1.20 | 3.57 / 5.13 / 2.80 |
| seg4 (8.4) | 6.3 | 0.042 / 0.042 | 1.54 / 1.65 / 1.22 | 3.49 / 3.28 / 2.99 |
| seg5 (7.9) | 7.7 | 0.065 / 0.057 | 1.84 / 2.12 / 1.31 | 6.24 / 4.25 / 3.55 |
| seg6 | 42 | 0.059 / 0.054 | 3.01 / 3.59 / 1.22 | 9.07 / 7.45 / 4.77 |
| seg7 | 16 | 0.058 / 0.054 | 2.05 / 2.39 / 1.24 | 8.05 / 5.81 / 4.69 |

In-slab and crustal units: D 1.7 (Patagonia) to 15 (forearc); the three agree on b except the backarc (0.242 against 0.089) and the crustal family and Patagonia (0.076 against 0.048). In brackets the branch magnitude where it is below 8.8.

*Proposed wording (task 5), plain words.*
- D-STA-08: Maximum likelihood on the completeness table with class and magnitude-error weights, as before. The uncertainty of every fit is measured three ways, and the three are tornado rows (Pablo, 27 Nov): (1) the whole earthquake sequences (the nearest-neighbour clusters) resampled 2 000 times, so clustering moves both the rate and b (no published use in a hazard model; the cluster bootstrap of Davison and Hinkley 1997, not read); (2) the Poisson band of the rate widened by D, the variance of the counts in 2-yr windows over the Poisson variance: the negative binomial of kagan_2010 (eq. 32, p. 1317), as NZ NSHM 2022 stretches its rates for overdispersion (rollins_2024 pp. 155, 161–163); b keeps its Poisson spread; 2 yr holds 90 % of the largest recorded sequence above its background (Maule 2010, 1.3–1.7 yr, trial `omori.py`); (3) the Poisson covariance of the fit (Weichert 1980, no PDF), what ESHM20 and the Chilean models use (danciu_2021 pp. 46–47; poulos_2019 pp. 67–70). The large-event check is unchanged. The reference, the one the hazard runs use, is (1), whole sequences (Pablo, 27 Nov); (2) and (3) are the tornado rows.
- D-IF-07: (a, b) branches: the 5th percentile, the fit and the 95th percentile of N(≥ 8.8, at most Mmax − 0.3), weighted 0.185 / 0.63 / 0.185 (extended Pearson–Tukey, Keefer and Bodily 1983, no PDF); each pair is the (a, b) expected at that percentile under the covariance of (a, b). One set per method of D-STA-08, in `fits.csv` and `fits_declustered.csv` of `stats-10`: `a_p05`… (whole sequences), `nb_a_p05`… and `poisson_a_p05`…. On seg1 the 5th and 95th percentiles are 36, 7.3 and 4.7 times apart.

### Outputs
- `runs/stats/stats-10` (log `runs/stats/stats-10.log`): the files of `stats-09`, and
  - `fits.csv`, `fits_declustered.csv`: the `stats-09` columns unchanged (whole sequences), plus `nb_D` and the columns `nb_…` and `poisson_…` (b_sd, a_sd, var_a, var_b, cov_ab, corr_ab, N5–N8 _lo/_hi; for the interface units ab_sd_logN, a_p05, b_p05, Nctrl_p05, a_p95, b_p95, Nctrl_p95);
  - `fmd_counts.csv` (for FIG): per catalogue, shape, unit and complete bin, the weighted count, its observation time and the observed cumulative rate;
  - `fmd_bands.csv` (for FIG): N(≥ M) of the fit and its 5–95 % per method at every bin from Mw 5.0 to Mmax;
  - `fits_boot.npz` (for FIG): the 2 000 replicates of b and of the rate at m_lo per catalogue, shape and unit (keys `catalogue|shape|unit|b`, `…|rate`);
  - `fits_cov.csv` (for FIG): per catalogue, shape, unit and method, the covariance of (log10 rate at m_lo, b) and the dispersion;
  - `figs/uncertainty_widths.png`: new check figure.
- Code: `src/psha9/stats/uncertainty.py` (new: `info`, `cov`, `widen`, `dispersion`, `band`, `columns`, `main`); `src/psha9/stats/run.py` (the (a, b) branch block of `row` moved into `pairs`, numbers unchanged); `config/stats.yaml` block `uncertainty` (base, run, window 2); `tests/test_uncertainty.py` (dispersion 1 on Poisson events and about the cluster size on clusters; the Poisson covariance against a bootstrap of single events; widen keeps b). Tests: 22 passed (with `test_stats.py`, `test_extend.py`).
- `trials/stats07_uncertainty/methods.csv` (trial, not used): per unit and method, b, its sd and 5–95 %, N(≥ 5), N(≥ 7), N(≥ M_c) with 5–95 %, the ratios (from the replicates and from a normal), the counts full and declustered, the dispersion at Mw ≥ 5 and ≥ 7.
- `bands.csv`, `fmd_obs.csv` (same folder): the 5–95 % curves of N(≥ M) per unit and method, and the observed cumulative rates.
- `synth.csv` (every synthetic catalogue, method and quantity: band, estimate, truth, covered), `synth_coverage.csv`, `synth.log`.
- `nb.csv`, `nb_bands.csv` (same folder): the negative-binomial band from 1-yr and 5-yr counts, with D per unit, in the columns of `methods.csv`.
- `years.csv`, `years_bands.csv` (same folder): the band from 1-yr and 5-yr circular year blocks resampled, in the columns of `methods.csv`.
- `synth_years.csv`, `synth_years.log` (same folder): the year-block bands on the synthetic catalogues of `synth.py`, in its columns.
- `widths.py` (same folder, trial, not used): draws `figs/widths.png` from `methods.csv`, `nb.csv`, `years.csv`.
- `omori.csv`, `omori_seq.npz` (same folder, trial, not used; `omori.py`, `omori_fig.py`): per sequence the window, the events, the Omori–Utsu fit alone and together, Tbg and T90; the aftershock times.

### Figures to look at
- `runs/stats/stats-10/figs/uncertainty_widths.png`: per unit (full catalogue, tapered), the 95th/5th of N(≥ 5) and N(≥ 7) and the sd of b of the three methods. Compare with `trials/stats07_uncertainty/figs/widths.png`: the NB with 2-yr counts sits where the 1-yr NB was, a little wider at Mw 5. The other `stats-10` figures are those of `stats-09`.
- `trials/stats07_uncertainty/figs/interface.png`, `inslab.png`, `crustal.png`: 5–95 % of b − b(ML) and of N(≥ 5), N(≥ 7), N(≥ M_c) over the ML value, five methods per unit. Compare the blue (a, now) with the yellow (d1) and the red (c2).
- `trials/stats07_uncertainty/figs/fmd_interface.png`, `fmd_classes.png` (Pablo asked for them): cumulative MFDs of `stats-06` (tapered) with the 5–95 % band of (a) filled and of (c1), (c2), (d1) as lines; (b) left out (equal to (c1)); dotted line the control magnitude. Compare with `runs/stats/stats-06/figs` (FMD panels, 95 % band of (a)). Data in `bands.csv` and `fmd_obs.csv`.
- `trials/stats07_uncertainty/figs/fmd_split_interface.png`, `fmd_split_classes.png` (Pablo asked for the bands separated, the published ones marked): units in rows, one method per column, each column headed by its published use or "not published"; number in each panel the 95th / 5th at the control magnitude.
- `trials/stats07_uncertainty/figs/fmd_nb_interface.png`, `fmd_nb_classes.png` (Pablo asked for them): units in rows; columns (a), the negative binomial from yearly counts, and from 5-yr counts. Each panel gives the 95th/5th at M_c and at Mw 5 and the dispersion. Compare the seg1 and backarc rows: the bands are equal at Mw 5 and far apart at M_c.
- `trials/stats07_uncertainty/figs/fmd_years_interface.png`, `fmd_years_classes.png` (Pablo asked for them): columns (a), then for each window length the negative binomial and the year blocks side by side. Each panel gives the 95th/5th at M_c and at Mw 5. Compare the backarc row: the negative binomial stays narrow at M_c, and the year blocks widen like (a).
- `trials/stats07_uncertainty/figs/synth_years.png`: as `synth_coverage.png`, for whole sequences, 1-yr and 5-yr blocks, the count widened and single events. Compare the green and purple diamonds with the blue ones at N(≥ M_c).
- `trials/stats07_uncertainty/figs/widths.png` (Pablo asked for the methods argued as a reviewer): per unit, the 95th/5th of N(≥ 5) and N(≥ M_c) and the sd of b for single events, the negative binomial from 1-yr counts and with the cluster dispersion, 1-yr blocks and whole sequences. Compare the seg1 and backarc rows in the middle panel; elsewhere the four non-Poisson methods sit together.
- `trials/stats07_uncertainty/figs/omori.png` (Pablo asked for the duration of a sequence): the cumulative aftershocks of the ten sequences against time (log), the Omori–Utsu fit with all sequences together, the background, T90 (solid) and Tbg (dotted). Compare the Maule panel with 1, 2 and 5 yr.
- `trials/stats07_uncertainty/figs/synth_coverage.png`: coverage of the true value per method, case and quantity; dots all catalogues, diamonds the most clustered quarter; filled α 0.8, open α 1.0; line at the nominal 0.90.

### Decisions with Pablo (in his words)
- Missed key points: none named yet. Asked, Pablo: "oOOOF, I dont know what D-STA-08 is about"; after the explanation: "Im still a bit confused. Are we tlking about the MFD cumulative confidence intervals?" (yes: the band around each unit's cumulative MFD and the three (a, b) branches read from it at Mw 8.8).
- Option (c) on the page in two forms, the plain Poisson covariance of the fit and the same widened by the cluster dispersion φ. Pablo: "Can it be poisson covariance, even tho we are in a undeclustered catalog?"; then "OK, we can do that."
- Multinomial (Serafini et al.; paper not in `refs/`, not read) to be on the page as the form of (c) that splits the shape from the count. Pablo: "what about multinomial, as in Serafini's paper?"
- Pablo's doubts on the negative binomial and the event bootstrap: "is it too crazy to bootstrap the whole catalog and get a,b uncertainty from that? did we already do that? The thing is that I'm hessitant to get uncertainties with NB, since its not the same Poisson model, and a NB only plays with a (counts > N), not b." (An event bootstrap was the psha_chile8 method until 17 Nov; `psha_chile8/fits/FITS.md` section 4 and `FITS_history.md`, synthetic recovery.)
- Pablo on clustering and on the plotted points (27 Nov, before deciding the method): "why do we speak so much about clustering? We are writing our MFD in yearly counts, thats true. But we could equivalently write as N>n in 70 years, and do we really care about short-term clustering there? We would be speaking of 70yr variability." and "we have never discussed that we are plotting ALL events, withouth considering the fit was done with the completeness table. If we just plot the empirical MFD , clearly the two fits wont match. So we are trying to compare different things". Answer in Done (*Pablo's two points*); no decision yet.
- Pablo after the answer: "But the b-value in theory should remain constantn in relatively large temporal windows. Anyways, ok, point accepted." On the plotted points: "The empiral MFD: Are the events pertaining to a magnitude bin, scaled by the completenes time?" (yes; the bullet in Done rewritten in plain words).
- Pablo: "AFter all this conversation. Do you still suggest NB?" Answer: no, and the recommendation was never the NB; it is (a), whole sequences resampled. The NB widens only the count: it fixes N(≥ 5) and N(≥ 7) but not b, and b is what sets the band at M_c (coverage at M_c 0.72–0.92, for b 0.51–0.93, on the most clustered synthetic catalogues). (a) is the same cluster model as the NB (kagan_2010 pp. 1314–1315) and also moves b.
- Pablo: "Nononono, the method is okay. The issue is that we are declustering! The NB method (e.g., if we get alpha per-year variability or any time-range using one of KJ2010 parametrizations) wouldnt require declustering right? Show me again the MFD and the bands of both method." Answer and figures in Done (*Negative binomial from counts in time windows*); no decision yet.
- Pablo, on the year blocks: "ok try it, with 1 and 5 yr blocks. But show me the change before the previous plot and this one. Because I still dont understand why are we resampling". Run and explained in Done (*Why we resample at all*, *Year blocks resampled*); no decision yet.
- **Method (D-STA-08), decided by Pablo: "Year blocks".** The band of every fit comes from whole calendar-year blocks resampled within each completeness epoch, in place of the whole nearest-neighbour sequences of `stats-09`. Still open: the block length (1 or 5 yr), and the synthetic check, which has not been run for year blocks.
- Pablo: "Yes, run the check" (to choose the block length). Result in Done (*Synthetic check of the year blocks*): year blocks cover 0.69–0.85 at M_c on the clustered catalogues, against 0.87–0.93 for whole sequences, and 5 yr is no better than 1 yr. The method is put back to Pablo.
- Pablo, after the check (27 Nov): "I wonder if you are being too picky with the margins. In the figure where you compared your method vs. the others, difference is minimum. I'm worried between: Methodological consistency / using referenced methods. The problem is that we already are trying TOO many new things in a paper that is about faults. Also, it is known that any GR will fail on large events, because of a seemingly characteristic behaviour." and "Argue in favor and against each method. Act like a reviewer rather than us proposing the method". Answer in Done (*A reviewer's view of the methods*); recommendation changed to the negative binomial with the cluster dispersion; no decision yet.
- Pablo: "what cluster dispersion. Does it require declustering?" (answer: it needs the nearest-neighbour clusters, nothing removed), then: "Write me the method's paragraph for each method: Whole sequences, negative binomial + cluster, negative binomial with yearly (or 3 or 5 yearly counts, doesn't really matter, Valdivia is always off the charts and can be stated as a limitation)." Drafts in Done (*Method paragraphs*); no decision yet.
- Pablo: "OOOOOOOOFFF my god, none of them reads in an understandable fashion. For you is the only limitation of theNB method with yearly counts the duratino of the aftershock sequence? Then do an Omori utsu fit and get the 90% of the tail to see the representative duration years of a sequence..." Answer and fit in Done (*How long a sequence lasts*): three limitations, not one; 90 % of each sequence above the background within 1.3–1.7 yr; proposed 2-yr windows; no decision yet.
- **Method (D-STA-08), decided by Pablo (27 Nov): "We tornado this whole stuff. We use the three methods, the whole sequence you proposed, the negative binomial with 2yrs, and the traditional poisson a,b covariance estimate."** Every fit carries three bands and three sets of (a, b) branches: whole nearest-neighbour sequences resampled (as `stats-09`), the negative binomial from 2-yr counts, and the Poisson covariance of the fit. This replaces the year blocks.
- **Reference row of the tornado, decided by Pablo (27 Nov), asked "Which method is the reference row of the tornado: whole sequences, or the negative binomial with 2-yr counts?": "Whole sequences".** The hazard runs use the unprefixed columns of `stats-10` (as `stats-09`); the `nb_` and `poisson_` columns are the tornado rows. Question 1 answered.

### Defaults taken
- The Poisson covariance uses the variance of the weighted counts (the sum of squared event weights, H⁻¹ J H⁻¹), as the bootstrap carries the weights, not the plain inverse information; margin b sd 0.018 against 0.019.
- The negative binomial: D measured on the events of each fit within each completeness period, the 2-yr windows counted back from the period's end and a part window left out; D at least 1; it widens the rate at fixed b only.
- A unit with a family b takes the family's b variance in the two covariance methods (the rate refitted at that b), as it takes the family's replicate b in the bootstrap.
- The corner stays fixed in all three methods, as in the fits; no corner variance is written.
- The three methods for the declustered fits and both shapes too, so every fit table has them.
- The unprefixed uncertainty columns of `fits.csv` stay those of whole sequences (unchanged from `stats-09`); the new ones carry the prefixes `nb_` and `poisson_`.
- The bands of N(≥ M) of the two covariance methods: a normal of log10 N with the slope of the shape at each magnitude; the branches keep the formula of `stats-09` (`run.pairs`).
- 5–95 % bands throughout, as the branches (not the 2.5–97.5 % of `docs/FIGURE_STYLE.md`).
- `fmd_bands.csv` written for FIG beyond what the brief named, so FIG does not recompute bands.
- New check figure `uncertainty_widths.png` in the run.
- Trial figures in the house colours (`SERIES`); the trial `omori.py`: Mw ≥ 7.7 since 1964, one rupture length of strasser_etal_2010 p. 944, the margin's completeness, windows up to 20 yr.
- Synthetic catalogues (trial): families known exactly, α 0.8 and 1.0, aftershocks up to 100 yr.
- Key `kagan_2010` for the file `refs/kagan_jackson_2010.pdf` (Kagan 2010, single author).

### Questions for Pablo
1. (Answered: "Whole sequences".) Which of the three methods is the reference row of the tornado, the one the hazard runs use? Recommendation: whole sequences, because it covers the true rate and b best on the synthetic catalogues (0.84–1.00) and nothing downstream of `stats-09` moves. The negative binomial and the Poisson covariance are then the tornado rows. What would change my view: a reviewer who rejects an unpublished method for the reference; the negative binomial from 2-yr counts would then take its place (published form, same band at Mw 5, seg1 branches 7.3 times apart instead of 36).

### Requests for other sessions
- REFERENCES: add `kagan_2010` (Kagan, Y.Y. 2010, Statistical distributions of earthquake numbers: consequence of branching process, GJI 180, 1313–1328, doi 10.1111/j.1365-246X.2009.04487.x; file `refs/kagan_jackson_2010.pdf`), Zaliapin and Ben-Zion 2013, Davison and Hinkley 1997, Ogata 1983, Politis and Romano 1992; get Rastin et al. 2024 (SRL 95, 201–213), Weichert 1980, Keefer and Bodily 1983, Field and Welsh 2007, Llenos and Michael 2020, Lombardi and Marzocchi 2010.
- DECISIONS: D-STA-08 and D-IF-07 as proposed in Done (*Proposed wording*); the window of 2 yr from the trial `omori.py`.
- IF and IS: `stats-10` `fits.csv` and `fits_declustered.csv` carry three sets of (a, b) branches (`a_p05`…, `nb_a_p05`…, `poisson_a_p05`…) for the tornado.
- FIG: `stats-10` `fmd_counts.csv`, `fmd_bands.csv`, `fits_boot.npz`, `fits_cov.csv` for the MFD panels with bands.
- Paper: the method paragraph in plain words (Pablo found the drafts in Done unreadable).

### Learnings (proposed lines)
- The observed points of an MFD plot are the counts the fit uses, each bin's weighted count over its own observation time, summed from the top.
- Resampling whole sequences leaves a dominant sequence out of 37 % of the resamples (e^-1); on seg1 that sets the lower branch.
- A negative binomial widens the count, not b; at the branch magnitude the band is set mostly by b.
- Year blocks undercover where sequences outlast the block; UCERF3 kept whole 38-yr series to keep the year-to-year correlation (felzer_2013 p. 3).
- With Omori p near 1, the 90 % time of a whole sequence does not exist; use the time back to the background.

### Left to do
- The paper paragraph of the uncertainty in plain words.
- Nothing else in this brief: Pablo has decided (three methods as tornado rows, whole sequences the reference), `stats-10` is written and checked, the wording is proposed.

## Brief STATS_08 (27 Nov): the final fits (final run, part 2). Start only after CAT_06 has reported

**Goal:** one run of the whole STATS chain on the final catalogue, with the changes collected since the freeze (PLAN.md, "Final run"; D-ORC-06). It replaces `stats-10` as the run every source stage reads. No method is reopened.

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/PLAN.md` ("Final run"); `orchestration/CAT.md`, the CAT_06 report (run ids, what moved); `orchestration/DECISIONS.md` (D-ORC-06, D-STA-01, 03, 05, 08, 10, D-IF-01, 02, 07, 10, D-CR-06); the addendum "segments by the perpendicular limits" at the top of this file; `orchestration/CR.md`, "Requests for other sessions".

**Changes:**
1. Catalogue: `runs/catalog/cat-23` (CAT_06; `config/stats.yaml`).
2. Interface segment events and their completeness series assigned by the edge–60 footprints of `data-09`, not by latitude bands (`run.load`); check figures on the seven segments.
3. Arc: Mmax 7.7, no pad, as the reference (D-CR-06); the pad rows 0.2 / 0.4 stay; add a declustered pad-0 row for the arc (CR request).
4. Antarctic budget at 1.82 cm/yr in the code (`geodetic.antarctic.v`).
5. The three uncertainty methods of D-STA-08 and the files for figures (`fmd_counts.csv`, `fmd_bands.csv`, `fits_boot.npz`, `fits_cov.csv`), as in `stats-10`.
6. Completeness steps as measured on the new run; the historical steps stay 7.0 / 1905, 7.5 / 1830, 8.5 / 1550 (D-STA-03: 1830 is kept even where the automatic rule gives a later year). The crustal table stays 1976 plus 7.5 from 1905, Aysén 1960 in the fit (Pablo, 27 Nov, Q-87: as frozen). Short Mc(t) episodes: steps as measured, no persistence rule (Pablo, 27 Nov, Q-86).
7. Two regional units for the fault comparison, fitted here so that every fit comes from STATS and CR only reads them (Pablo, 27 Nov): `arc_lofs` (the arc south of 38.0° S) and `forearc_inland` (forearc events with the epicentre on the land polygon), as CR built them in `cr-03` (read `orchestration/CR.md`, "cr-03" and decision 0, and the CR code for the exact definitions): the class b of the arc and of the forearc, the regional rate, the class completeness table, full and nearest-neighbour declustered, with the same checks and uncertainty columns as every unit. Compare with CR's `cr-03` numbers and say if they differ.
8. The NonLinLoc tornado row (Pablo, 27 Nov): a second run of the same chain, same settings, on the alternative catalogue built by CAT on the final recipe (the run ids in `config/catalog_nll.yaml` and the latest report in `orchestration/CAT.md` or `CAT_5.md`; Pablo asked CAT for it on 27 Nov; if it is not built on the code of `cat-22` / `cat-23` yet, stop after the reference run and say so). It is a tornado row, so it only needs what the source stages read: fits, declustered fits, pads, planes, depth model, rule H, uncertainty; completeness tables taken from the reference run, not measured again. Compare with the reference run in one table per family.
Not in this run: the in-slab depth model keeps its fixed 25-neighbour kernel (IS calibrates the pattern kernel later).

**Tasks:**
1. Apply the changes; run the chain as one new run id (fits, declustering, pads, planes, depth model, moment rates, rule H, uncertainty), with every check.
2. Compare with `stats-10`: per unit b, N(≥ 5), N(≥ 7), Mmax, corner; rule H cap and characteristic rate; nodal-plane weights; depth fractions. Flag anything that moves by more than its bootstrap spread, with the cause (which catalogue change or which change of this brief). The expected size: b within about 0.01, rates within a few percent.
3. Tests when code changes (the footprint assignment).
4. Proposed updates of the numbers in DECISIONS that carry run values (D-CAT-01 class totals are CAT's; here D-STA-12 b values, D-STA-16, D-STA-17, D-IS-07, D-CR-05, D-IF-07 seg1 ratios), each with the new run id.

**Defaults:** housekeeping yours, listed under "Defaults taken". Nothing to ask Pablo before the run (Q-86 and Q-87 are answered). Questions only if a unit moves outside its spread or a check that passed now fails.

**Out of scope:** new methods or trials; the paper paragraph (separate); figures other than the run's check figures.

**Time:** as `stats-06` plus `stats-09` and `stats-10` together; say how long before the full run and run it in the background with a log.

**Done when:** the reference run exists with all checks, the NonLinLoc row run exists, both comparisons are reported.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/STATS.md`."

## Report STATS_08 (27 Nov)

### Done
*Changes applied (the brief's list):*
1. Catalogue `runs/catalog/cat-23` and DATA `runs/data/data-09` in `config/stats.yaml`.
2. Interface segments by the edge–60 footprints of `data-09` (`run.geometry`, `run.segment`, `run.load`): an interface event belongs to the segment whose footprint holds its epicentre; an event outside every footprint but inside the margin's latitudes goes to the nearest footprint. On `cat-23` that is 3.0 of 2 110 weighted events of Mw ≥ 5, all three off southern Peru and all into seg7: 1600 Mw 8.1, 1784 Mw 8.4, 1913 Mw 7.0. Without the rule they would leave seg7 (1784 sets its Mmax) while staying in the margin. The margin is unchanged (the sum of the segments). Each segment's Mc(t) series is read on the events inside its footprint (all classes, inside the crustal or in-slab area), no longer on the latitude band; the margin's series as before.
3. Arc: `fit.pad_of: {arc: 0.0}`, so the reference arc fit, its declustered fits (the declustered pad-0 row CR asked for) and the arc regional unit have Mmax 7.7; the pad table keeps the 0.0 / 0.2 / 0.4 rows, and its differences (`db`, `r_N…`) are now taken against each unit's own reference pad.
4. Antarctic v 1.82 cm/yr (`geodetic.antarctic.v` 0.0182).
5. The three uncertainty methods and the files for figures, in the same run.
6. Completeness steps measured on this run; historical steps and the crustal table as frozen (Q-86, Q-87 answered in the brief).
7. Regional units `arc_lofs` (crustal arc events south of 38.0° S) and `forearc_inland` (crustal forearc events with the epicentre on `data/raw/catalog/land/ne_10m_land.shp`), as CR's `common.region_of`: the class weight inside the region, b from the class (`b_from`), the class table, the Mmax and corner of the class; full and declustered, pads, checks and uncertainty columns like every unit (`config/stats.yaml` `crustal.regions`).
8. The NonLinLoc row: `config/stats_nll.yaml`, read through `PSHA9_STATS_ALT` (as `PSHA9_CATALOG_ALT` for CAT): catalogue `cat-25`, run `stats-12`, completeness tables, Mc series and Mc map nodes of `stats-11` (`completeness_from`, not measured again).

*One run id per chain:* `extend` and `planes` already wrote into the run they read; `geodetic` and `uncertainty` now do too when base and run are the same (their parts in `run.yaml`). Chain order: `run`, `extend`, `geodetic`, `uncertainty`, `planes`.

*Checks before the run:* the chain with 100 resamples on `cat-23` into the scratchpad (not kept), planes left out (its code is unchanged; its loading step is the same as `run`): it went through after one fix (in `uncertainty.main` a flag hid the function `same`). On that check the regional units give arc south of 38° S: rate 0.707 at Mw ≥ 5, N(≥ 6) 0.058 (CR `cr-03`: 0.71, 0.058); forearc inland 1.528 and 0.139 (CR: 1.39, 0.127). Tests: `test_segment_by_footprint_and_nearest` added; 33 pass (`test_stats`, `test_extend`, `test_geodetic`, `test_uncertainty`, `test_planes`).

*Time:* estimated about 40 min; it took 16.5. `stats-11` ran 14:42–14:52 (fits 3.5 min, declustered fits and pads 0.7, rule H 2.4, uncertainty 0.6, planes and depth model 2.5), `stats-12` 14:52–14:59.

*Checks of the reference run `stats-11`:* every large-event check (Mw ≥ 7 and ≥ 8) passes on the full fits (36 rows) and on the pad table (108). Of the 180 declustered rows, one fails as it did in `stats-10`: the Uhrhammer-declustered interface margin, line cut at Mmax, Mw ≥ 8, 7.7 expected against 12.7 observed. It is not new. The uncertainty stage reproduces every column of the fit tables it rebuilds (largest difference 0.0); `extend` finds the full rows equal to the base. Check figures redrawn, `mc_time.png` and `fmd_interface_segments.png` on the seven footprint segments.

*`stats-11` against `stats-10` (full catalogue, tapered line):* nothing moves outside its bootstrap spread; the only flag is the arc's Mmax, the change the brief asked for.

| unit | b | change (sd) | N(≥ 5) new / old | N(≥ 7) new / old | Mmax | corner |
|---|---|---|---|---|---|---|
| margin | 0.959 | 0.000 (0.025) | 1.000 | 1.000 | 9.7 | 9.484 |
| seg1 | 0.861 | −0.046 (0.093) | 0.909 | 1.124 | 9.7 | 9.469 → 9.455 |
| seg2 | 1.021 | +0.046 (0.054) | 1.070 | 0.868 | 9.2 | 8.989 → 9.002 |
| seg3 | 0.927 | +0.009 (0.038) | 0.988 | 0.947 | 8.5 | 8.274 |
| seg4 | 0.863 | −0.013 (0.041) | 1.005 | 1.068 | 8.7 | 8.455 |
| seg5 | 0.818 | −0.005 (0.066) | 0.974 | 0.995 | 8.2 | 7.939 |
| seg6 | 0.971 | +0.002 (0.059) | 1.046 | 1.035 | 9.1 | 8.888 |
| seg7 | 0.932 | −0.001 (0.060) | 0.966 | 0.971 | 9.2 | 8.977 |
| in-slab shallow | 1.141 | +0.001 (0.046) | 0.996 | 0.991 | 8.2 | 8.035 |
| in-slab intermediate | 1.177 | 0.000 (0.030) | 0.996 | 0.995 | 8.2 | 8.044 |
| Jujuy nest | 1.208 | −0.001 (0.097) | 1.000 | 1.006 | 7.4 | 7.254 |
| crustal, all classes | 1.019 | +0.001 (0.075) | 1.022 | 1.019 | 7.9 | 7.702 |
| forearc | 1.033 | +0.001 (0.078) | 1.046 | 1.044 | 7.3 | 7.106 |
| arc | 1.083 | −0.007 (0.138) | 1.001 | 0.966 | 7.9 → 7.7 | 7.722 → 7.521 |
| backarc | 0.949 | −0.002 (0.240) | 1.000 | 1.009 | 7.7 | 7.481 |
| Patagonia (crustal b) | 1.019 | +0.001 (0.075) | 1.000 | 1.000 | 7.9 | 7.702 |
| arc south of 38° S (arc b) | 1.083 | new | N(≥ 5) 0.707, N(≥ 6) 0.058 | 0.004 | 7.7 | 7.519 |
| forearc inland (forearc b) | 1.033 | new | N(≥ 5) 1.528, N(≥ 6) 0.139 | 0.007 | 7.3 | 7.106 |

- seg1, seg2 and seg4 move more than the brief's "about 0.01" in b (inside their spread). Cause: change 2, the Mc(t) series read on each footprint. The Mw 5.0 step moves on these three segments: seg1 from 2000 to 1964, seg2 from 1964 to 1994 (its footprint series keeps Mc 5.1 until 1994, `figs/mc_time.png`), seg4 from 1980 to 1964. The segments whose tables did not change move by ≤ 0.009, as the reassignment of events alone did in the addendum above (≤ 0.011). The steps are as measured (Q-86).
- The crustal rates rise by 2–5 % (forearc N(≥ 5) +4.6 %), the in-slab rates fall by 0.4 %: `cat-23` removed the Moho fade (crustal +8.6, in-slab −8.8 weighted events of Mw ≥ 4.5, CAT_06).
- Arc: Mmax 7.7, corner 7.52, b 1.083 (was 1.090 at 7.9), N(≥ 7) −3 %; its declustered (nearest-neighbour) fit now has Mmax 7.7 too: b 1.039, rate 1.312.
- Rule H (χ 0.8, edge–50, tapered): caps move by ≤ 0.014 (seg1 9.469 → 9.455, seg2 8.989 → 9.002, others ≤ 0.002); the characteristic rate moves with b, inside its band: seg1 0.00052 → 0.00040 /yr (band 0–0.00075), seg2 0.00123 → 0.00157 (0.00056–0.00221), seg4 0.00692 → 0.00651 (0.00395–0.00863), the others within 5 %. The margin is unchanged. Antarctic: v 1.82 cm/yr, b of seg1 0.861 (was 0.907), N(≥ 8) 0.0040 → 0.0042.
- Moment rates (`moment_rates.csv`, full, tapered, pad 0.2, χ 0.8, edge–50): margin 0.703 of the budget (was 0.703); segments 0.166–0.557 (were 0.166–0.573): seg1 0.42 → 0.56, seg2 0.57 → 0.45, the others within 0.03.
- (a, b) branches, 95th / 5th of N(≥ 8.8): seg1 27.9 / 6.1 / 3.95 (whole sequences / negative binomial / Poisson; was 36.1 / 7.3 / 4.7); seg2 4.9 / 4.9 / 2.9 (was 4.1 / 4.4 / 2.6); the margin 2.06 / 2.10 / 1.68 unchanged; the others within 15 %.
- Nodal planes: the same planes; only the forearc weights move, normal 0.45 → 0.46, reverse 0.55 → 0.54. Depth model: fraction 0.4385 → 0.4387, one layer 0.2164 → 0.2193 (61 540 events against 59 587, `cat-23`).

*The two regional units against CR's `cr-03` (`runs/crustal/cr-03/tables/class_fits.csv`):*

| unit | rate at Mw ≥ 5, full: STATS / CR | declustered: STATS / CR | b | Mmax, corner |
|---|---|---|---|---|
| arc south of 38° S | 0.7066 / 0.7066 | 0.4979 / 0.4978 | 1.083 (declustered 1.039; CR's 1.048 was the `stats-06` row at Mmax 7.9) | 7.7, 7.519 (CR 7.521) |
| forearc inland | 1.528 / 1.395 | 1.188 / 1.061 | 1.033 | 7.3, 7.106 |

- The arc region is the same. The inland forearc is 10–12 % higher than in `cr-03`: the same 251–252 events, but 73.2 weighted counts against 65.5, the Moho fade removed in `cat-23` (CR read `cat-17`). Inside its spread (N(≥ 6) 0.139, 5–95 % 0.095–0.195; CR 0.127).

*NonLinLoc row `stats-12` against `stats-11` (full, tapered; completeness tables of `stats-11`, checked identical):*

Interface:

| unit | b | N(≥ 5) | N(≥ 7) | rule H cap, char |
|---|---|---|---|---|
| margin | 0.959 → 0.958 | 0.994 | 1.000 | 9.484, 0.0009 (same) |
| seg1 | 0.861 → 0.860 | 0.999 | 1.003 | same |
| seg2 | 1.021 → 1.024 | 0.997 | 0.980 | 9.002 → 9.003, same |
| seg3 | 0.927 → 0.926 | 0.995 | 1.000 | same |
| seg4 | 0.863 → 0.857 | 0.985 | 1.011 | same, 0.0065 → 0.0064 |
| seg5 | 0.818 → 0.817 | 0.992 | 0.994 | same |
| seg6 | 0.971 → 0.970 | 0.996 | 1.003 | same |
| seg7 | 0.932 → 0.937 | 1.007 | 0.985 | 8.977 → 8.978, 0.0017 → 0.0018 |

In-slab:

| unit | b | N(≥ 5) | N(≥ 7) | planes |
|---|---|---|---|---|
| shallow | 1.141 → 1.141 | 1.024 | 1.024 | normal / reverse 0.51 / 0.49 → 0.50 / 0.50 |
| intermediate | 1.177 → 1.179 | 1.000 | 0.990 | same |
| Jujuy nest | 1.208 → 1.209 | 1.000 | 1.000 | same |
| depth model | | | | fraction 0.4387 → 0.4543, one layer 0.2193 → 0.2358 (60 417 events against 61 540) |

Crustal:

| unit | b | N(≥ 5) | N(≥ 7) |
|---|---|---|---|
| all classes | 1.019 → 1.018 | 0.992 | 0.998 |
| forearc | 1.033 → 1.025 | 0.978 | 1.007 |
| arc | 1.083 → 1.083 | 1.000 | 1.001 |
| backarc | 0.949 → 0.959 | 1.012 | 0.970 |
| Patagonia | 1.019 → 1.018 | 1.000 | 1.007 |
| arc south of 38° S | 1.083 → 1.083 | 0.999 | 1.000 |
| forearc inland | 1.033 → 1.025 | 0.967 | 0.997 |

- Declustered (nearest neighbour): b within 0.017 (backarc +0.017, seg3 −0.014, seg4 −0.015), N(≥ 5) within 7 % (forearc inland −6.5 %). Branches: seg1 27.9 → 26.9 (whole sequences), the others within 6 %. Moment ratios within 0.012. Every large-event check passes, the Uhrhammer row included.
- So NonLinLoc moves the fits by less than their spread everywhere; its effect is on the in-slab depth model (fraction +0.016) and, slightly, on the in-slab shallow rate (+2.4 %) and the crustal forearc (−2 to −3 %).

*Proposed updates of DECISIONS (task 4), run `stats-11`:*
- D-STA-01: "a segment its edge–60 footprint (an interface event outside every footprint to the nearest one), with its Mc(t) series read on the events of the footprint" in place of "a segment its latitude band".
- D-STA-12: "Every unit has its own b except Patagonia (crustal family b) and the regional units arc south of 38° S and forearc inland (the class b, Pablo 27 Nov)". Segment b in `stats-11`: 0.861, 1.021, 0.927, 0.863, 0.818, 0.971, 0.932 (seg1–seg7), margin 0.959.
- D-STA-16: unchanged in words; on `stats-11` seg3 has 3.8 Mw ≥ 7 observed against 8.7 expected and seg4 6.6 against 10.5, still inside the band.
- D-STA-17: "(`stats-11/moment_rates.csv`): the seismic margin fit releases 0.56 of μ A v, that is 0.70 of the budget at χ 0.8; the segments 0.17–0.56 of theirs."
- D-IS-07: unchanged; table `stats-11/npd.csv`.
- D-CR-05: forearc normal 150/55/−90 (0.46) and reverse 350/35/85 (0.54); tables `stats-11/npd.csv`, `crustal_cell_class.csv`.
- D-IF-07: "On seg1 the 5th and 95th are 28, 6.1 and 4.0 times apart (`stats-11`)."
- D-IF-10: v 1.82 cm/yr now in the settings; b of seg1 0.861; parameters in `stats-11`.
- D-CR-06: the arc's reference, declustered and regional fits have Mmax 7.7 in `stats-11` (`fit.pad_of`); the pad table keeps its rows.

### Outputs (run ids, paths)
- `runs/stats/stats-11` (reference), log `runs/stats/stats-11.log`; `runs/stats/stats-12` (NonLinLoc row), log `runs/stats/stats-12.log`.
- Code: `src/psha9/stats/gr.py` (`PSHA9_STATS_ALT`), `run.py` (`geometry`, `segment`, `units`, `load`, `top`, `main`: footprints, regions, pads per class, `completeness_from`), `extend.py` (`pads`: the reference pad per unit), `geodetic.py`, `uncertainty.py` (base = run); `config/stats.yaml`, `config/stats_nll.yaml`; `tests/test_stats.py`.
- In both runs, as `stats-10`: `fits.csv`, `fits_declustered.csv`, `fits_pad.csv` (with `arc_lofs` and `forearc_inland`), `fits_geodetic.csv`, `moment_rates.csv`, the uncertainty columns and `fmd_counts.csv`, `fmd_bands.csv`, `fits_boot.npz`, `fits_cov.csv`, `npd.csv`, `crustal_cell_class.csv`, `depth_cells.csv`, `depth_fractions.csv`, the declustered catalogues and the check figures.
- The comparisons were made with a scratch script (not kept; numbers above).

### Figures to look at
- `runs/stats/stats-11/figs/mc_time.png` against `stats-10/figs/mc_time.png`: the segment series on the footprints; seg2 (37–32° S) keeps Mc 5.1 until 1994, seg1 and seg4 reach 5.0 from the start.
- `runs/stats/stats-11/figs/fmd_interface_segments.png` and `fmd_classes.png` against `stats-10`: seg1 and seg2 (b −0.046, +0.046), the arc at Mmax 7.7.
- `runs/stats/stats-11/figs/uncertainty_widths.png`: the three bands, now with the two regional units.
- `runs/stats/stats-12/figs/depth_slices.png` against `stats-11/figs/depth_slices.png`: the NonLinLoc depth model.

### Decisions with Pablo (in his words)
- In the brief: Q-87 (crustal table) "as frozen"; Q-86 (short Mc(t) episodes) steps as measured, no persistence rule; the regional units fitted in STATS (27 Nov).
- Pablo, 27 Nov: "Tell me how long the full run takes, then run the reference chain and the NonLinLoc row in the background with a log. No new methods or trials."

### Defaults taken
- Events outside every edge–60 footprint go to the nearest footprint (inside the margin's latitudes), so 1600, 1784 and 1913 stay in seg7 and the segments add up to the margin.
- The segment Mc(t) series are read on all events inside the footprint (any class, inside the crustal or in-slab area), as the latitude-band series were on all events of the band.
- DATA `data-09` for every area (the brief names its footprints; STATUS has DATA frozen at `data-09`).
- Antarctic v set to 0.0182 in the settings (the PB2002 value the code already computes and reports).
- The regional units take the class Mmax and corner, as CR's `region_fit`, not their own largest event.
- The pad table's differences against each unit's reference pad (the arc's is 0.0).
- The NonLinLoc row reuses the Mc map nodes of the reference too, so its Mc map figure is the reference's.

- The regional units' tapered corner comes from the class's tapered b (arc south of 38° S 7.519), the class's own from its truncated b (7.521).
- The NonLinLoc row is `stats-12`, the next free id after `stats-11`.

### Questions for Pablo
None: no unit moves outside its spread and no check that passed now fails. seg1 and seg2 move by 0.046 in b, more than the brief expected but inside their spread; the cause is the footprint completeness (above).

### Requests for other sessions
- Orchestrator: STATUS, `stats-11` is the run every source stage reads (it replaces `stats-10`); `stats-12` is the NonLinLoc catalogue row (the `cat-25` row of `config/model.yaml` through STATS). DECISIONS: the updates proposed in Done.
- CR: the regional fits are in `stats-11` (`arc_lofs`, `forearc_inland`, full and `nn` rows; pads; uncertainty); the declustered arc row now has Mmax 7.7, so the Kagan-corner default of CR can go. The inland forearc is 10–12 % above `cr-03` (Moho fade removed in `cat-23`). `config/crustal.yaml` to `cat-23` / `stats-11`.
- IF: `stats-11` fits, `fits_geodetic.csv` (Antarctic at 1.82 cm/yr) and the three sets of (a, b) branches.
- IS: `stats-11` depth model (fixed 25-neighbour kernel, as the brief) and `npd.csv`; the NonLinLoc depth model in `stats-12`.
- FIG: `stats-11` `fmd_counts.csv`, `fmd_bands.csv`, `fits_boot.npz`, `fits_cov.csv`.

### Learnings (proposed lines)
- Reading a segment's Mc(t) on its footprint instead of its latitude band moved its Mw 5.0 step by up to 36 years and its b by up to 0.05; moving the events alone moved b by 0.01.
- Events outside every interface footprint include great historical events (1600, 1784 off southern Peru); a footprint rule needs a nearest-footprint fallback.
- The NonLinLoc depths move the fits by under their spread; their effect is on the in-slab depth model.

### Left to do
- Nothing for this brief: `stats-11` and `stats-12` exist with their checks, both comparisons are reported. Later, by IS: the pattern kernel of the depth model.
