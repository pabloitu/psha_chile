# Classification method review (CAT_04, 21 Nov), trial, not used

Pablo asked for a step back on the whole method: blind validation, Riedel-Hornig as a control, a local Slab2 shift if valid, alternatives, and suggestions. Everything here is in this folder; nothing is read by the pipeline.

## How each setting was judged

Three independent tests; none of them is used by the rules it scores.

| test | events | what it checks | blind? |
|---|---|---|---|
| literature classes | 110 with a class from Ruiz and Madariaga or the overrides, over a slab | the rules alone (hint withheld) against the paper's class; three-class Brier, accuracy | yes |
| withheld mechanisms | 1 490 with a measured depth and a mechanism, slab top ≤ 65 km | the interface weight without the mechanism against "interface-like" (m ≤ 1) | yes (a loose label: some non-interface thrusts fit) |
| Riedel-Hornig | 31 916 matched events inside Chile, 2017–2021 | our rules with our depths against the same rules with their sharper depths (totals, mean change); their own classes as a control | control only (same Chilean stations; their class uses a 2.5–10 km band, riedelhornig_2026 p. 3) |

Differences against the chosen setting (`cat-08`) with a paired bootstrap, 2 000 resamples, 5–95 %: `bootstrap_vs_chosen.csv`, `fig_review.png` (green: better, red: worse, grey: within noise). All scores: `scores.csv`. Fits of the finalists: `fits.csv`.

## What holds, and how to say it in the paper

| piece | evidence | one sentence for the paper |
|---|---|---|
| band Slab2 ± 15 km, no offset | Haynie et al. (2026) use ± 15 km on Slab2, tuned by Brier score on 107 hand-classified events (haynie_etal_2026 p. 1192–1193, 1195). Blind: ± 10 and ± 12.5 km are worse on the literature classes (+0.034, +0.018 Brier, both beyond noise); ± 20 km is worse on the mechanisms (+0.024). ± 15 km is the only width no test beats. With Riedel-Hornig depths the interface total changes by 4 % at ± 15 km, 19 % at ± 10 km. | "The interface band is Slab2 ± 15 km (Haynie et al. 2026); narrower or wider bands score worse on blind tests." |
| no local Slab2 shift | Shifting Slab2 to the mode of the Riedel-Hornig interface seismicity (0–6 km deeper in most bands, 12–17 km at 23–26° S) makes both blind tests clearly worse (+0.067, +0.021). | "Slab2 is not adjusted: a local shift to a regional relocated catalogue degrades the agreement with independently classified events." |
| near-pass mechanism rule, factor 3.9 | Blind literature test: no mechanism +0.067, hard cut +0.029 (borderline), factor 2 +0.015 worse; factor 8 −0.007 better (small). Measured ratios: m ≤ 1 4.0 (2.9–6.3); reverse with 1 < m ≤ 2 0.99; others 0.13–0.14. Haynie et al. also never let a mechanism decide alone (their Kagan factor floors at 0.25, p. 1193). | "A mechanism raises the interface odds by the ratio measured near and away from the slab (3.9), leaves near-misses to the depth, and excludes the rest." |
| crustal / in-slab boundary sharp at the slab top, averaged over the depth error | Haynie et al. use a ± 20 km ramp on exact depths (p. 1193); we use each event's depth error instead. The blind tests cannot tell them apart (−0.002 / 0.000). | "Over the whole slab an event is crustal above the slab top and in-slab below, averaged over its depth error (the role of the ± 20 km ramp of Haynie et al., who use depths as exact)." |
| fixed Moho 40 km | Moho 30 or 50 km changes nothing measurable (≤ 0.001). Haynie et al. use CRUST1.0. | "The result is insensitive to the Moho depth (30–50 km)." |
| events without a depth: shares | Withheld-depth trial: shares Brier 0.20 against 1.15 for a default depth (`../calibration/nodepth_trial.csv`). Haynie et al. average the scores over the local hypocentre-depth distribution (p. 1197, after Llenos et al. 2025), the same idea; NZ NSHM 2022 uses partial likelihoods (rollins_2024 p. 163). | "Events without a usable depth take the class shares of nearby classified events, as in Haynie et al. (2026) and the NZ NSHM 2022." |
| our depths, not Riedel-Hornig's | Against Riedel-Hornig our depths are shallower, ISC by 6 (onshore) to 10 km (offshore), Potin 2–4 km, EHB L2 offshore 7 km (`depth_bias_by_source.csv`); this alone gives 1.6 times their crustal weight on the matched events. But debiasing our depths to theirs makes both blind tests worse (+0.022, +0.017): Slab2 and our catalogue are consistent with each other (Slab2 is built from the same kind of locations). | "Depths come from our catalogue; a regional relocation was used only as a control (it is offset from Slab2 by a few km)." |

## Suggestions to make it tight

1. **Drop the rounding of weights ≥ 0.8 to 1 (D-CLS-05) for the rates; keep it only for the class labels on maps.** Statistics: the rates are expected counts, the sum of the weights (mean of Bernoulli variables); rounding moves weight to the larger class, so the class totals stop being expected counts. Evidence: the rounded weights are over-confident: of the events whose interface weight from depth is 0.9–1 (most of them rounded to 1), 75 % have an interface-like mechanism (reliability, `../calibration/withheld_reliability.csv`). Without rounding, the withheld-mechanism Brier improves by 0.017 (beyond noise), and the literature test is unchanged. Cost: forearc crustal N(≥ 5) +24 % (2.63 → 3.26), N(≥ 7) +31 %; shallow in-slab +8 %; interface −4 % (`fits.csv`). This goes against reducing forearc rates, but it is what the weights say once nothing is forced; the forearc rates are then honest expected counts.
2. **Depth σ per source from the comparison with Riedel-Hornig (bias and spread combined).** Total error² = bias² + spread², measured per source and onshore / offshore (`depth_error_by_source.csv`: ISC 15 km, CSN offshore 10 km, Potin 4–6 km); in place of the fixed floor where larger. Small gain on the mechanisms (−0.005), neutral on the literature; it states the depth errors from data instead of floors (CLASSIFICATION.md limit 1). Effect on fits ≤ 2 % beyond suggestion 1.
3. **Keep: ± 15 km, no offset, no Slab2 shift, near-pass rule with 3.9, sharp boundary at the slab top, shares.** Each now has a citation and a blind test; the paper can show `fig_review.png` (or a reduced version) as the validation figure, next to Haynie et al.'s 107-event validation (our 110 literature events: 85 % correct).
4. **State as limits:** offshore depths are shallower than the regional relocation by 3–10 km depending on the source; the mechanism factor is a lower bound (the events near the slab top are not all interface; a mixture correction gives about 4.9; the blind test prefers higher factors slightly).
5. **Not adopted, with the reason:** debiasing depths to Riedel-Hornig, shifting Slab2, Moho changes, σ floors (no gain or worse).

## Files
`review.py` (scores, bootstrap), `bias.py` (depth bias, Riedel-Hornig offset from Slab2), `fits.py`, `fig_review.py`; tables `scores.csv`, `bootstrap_vs_chosen.csv`, `depth_bias_by_source.csv`, `depth_bias_by_segment.csv`, `depth_error_by_source.csv`, `rh_offset.csv`, `fits.csv`, `matched_depths.csv`; logs `review.log`, `bias.log`.
