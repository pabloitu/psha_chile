# METHOD: class weights from depth and focal mechanism (paper C)

Method note, 19 Dec 2026. Designed with Pablo in a chat session; no code was written and nothing was run. The readable version with every concept explained is `trials/classification_C/method_classification_C_final.pdf`; the audit that led to it is `trials/classification_C/audit_classification_C.pdf`. This note is what a catalogue session implements.

## 1. Summary
- Every event gets a weight per class (interface, in-slab, crustal, outer rise, non-earthquake); the weights add up to 1 and are read as probabilities.
- **Without a mechanism: today's depth weights, unchanged.**
- **With a mechanism, inside the interface footprint** (slab top ≤ 60 km): depth gives the starting weights (the prior) and the mechanism changes them by Bayes' rule, through the density of the mechanism in each class.
- Rule 6 goes: the tolerances 20° and 45°, the factor 3.9, the near-pass rule, the "reverse" type and the single azimuth 257°.
- Four numbers are fitted on the catalogue: `s_psi`, `s_eta`, `eps`, `pi`.

## 2. Decisions with Pablo (in his words)
- On a new method: "I'm okay with creating a new method. It should be simple"; "I want to differentiate from Haynie et al."
- On the Kagan angle: "it doesn't really work for the subduction ... no es aware del plano. Y en el fondo, para que sea subducción, tiene que calzar con el plano de subducción, pues si no, es cualquier otra cosa."
- On where the mechanism counts: "all of the problems that you're talking about focal mechanisms, it only applies to the interface footprint. All of the others, it just makes sense to do it by depth, not focal mechanism."
- On the slip: "ese debiese encontrarse entre normal a la fosa y la velocidad de convergencia, pero también hay que ponerle un margen a ese cono."
- On look-alikes: "pueden haber otros terremotos que también se encuentren cerca de la interfaz, pero en la corteza o en el slab. Pueden ser de un mecanismo raro, completamente distinto, que claramente eliminaría la posibilidad ... o bajar la probabilidad considerablemente"; conjugate planes and splay faults "no van a poder ser distinguidos bien. Y en ese caso solamente la profundidad es la que va a darle un peso a los otros dominios."
- On continuous against categorical: "we're treating this fully probabilistically. So it doesn't make sense that now in the focal mechanisms we treat it as categorical. And also I need to add a little bit more value and richness to what Haynie did."
- On plane and slip as two measures: "It needs to be on the interface plane. Plus the slip can be correlated, but at the end is another measure of goodness."
- On the physics in six points (section 3): "I think that's okay."
- On events without a mechanism: "We can give the assumption that without focal mechanisms, we assume that they are actually interface, and we state it as a limitation. Or we kill the thing right at once and make it solid. You tell me." Recommended: the assumption, stated as a limitation. Pablo: "Super, I agree."
- For the discussion: look-alikes "could be only fixed by local studies when ... you can see the structure that it goes towards the crust, like the Iquique earthquake. Not the interface, the crustal one"; and "we're working with double couple mechanisms where many earthquakes that have more complex moment tensors."
- On what to do with the test results (19 Dec; he did not accept a fallback ladder): "I don't accept the ladder, but depending on the results. If we missclassify just a small fraction, and results are slightly worser, I prefer to stick to methodological soundness. Just need to raise a flag if a simpler or a previously used method performs much better."

## 3. The physics
1. Near the plate contact an earthquake is interface (slip on the contact), crustal (upper plate, above it) or in-slab (Nazca plate, below it).
2. The interface is a thin surface. The ± 15 km band around Slab2 is our uncertainty, not its thickness: inside the band there are interface events, crustal events just above and in-slab events just below.
3. Depth says where the event is.
4. An interface event has one possible mechanism: a nodal plane on the slab surface, slipping between the trench normal and the plate convergence direction, with a margin.
5. A different mechanism rules the interface out, and depth then says crustal or in-slab. A matching mechanism does not prove the interface (splays, conjugate planes).
6. The interface exists only where the slab top is not deeper than 60 km.

## 4. The method

### 4.1 Depth quantities (per event with a measured depth over a slab top ≤ 60 km)
`x` = true depth − Slab2 top. Its distribution is today's: normal around the catalogued depth with σ (at least 5 km, `classify.sig_min`), cut at the ground. With `w` = 15 km:

```
A   = P(|x| <= w)        inside the band
A_u = P(-w <= x < 0)     inside the band, above the slab top
A_l = P(0 <= x <= w)     inside the band, below the slab top
u   = P(x < 0)           above the slab top
```

### 4.2 Without a mechanism (unchanged)
```
w_I = A,   w_C = u - A_u,   w_S = (1 - u) - A_l
```
This is what `by_depth` gives today with `pk` = 1.

### 4.3 With a mechanism
**Prior.** `pi` = share of events inside the band that are interface; the others are crustal above the slab top, in-slab below:
```
d_I = pi * A,   d_C = u - pi * A_u,   d_S = (1 - u) - pi * A_l
```
**Two angles.** Of the four descriptions of the double couple, (n, s), (−n, −s), (s, n), (−s, −n), take the one whose normal `a` is nearest to the slab normal `n0` (smallest swing; not the smallest combined misfit, as `skew` does today).
- `psi` = arccos(a · n0): the tilt of the plane from the Slab2 plane.
- `b'` = the slip `b` after the smallest rotation that takes `a` onto `n0` (as in `skew`).
- `u_t` = up-dip direction on the slab plane (the slip of `nu(strike, dip, 90)`): the trench normal.
- `u_c` = the motion of South America relative to Nazca at the epicentre, from the PB2002 poles (bird_2002 Table 1, p. 6: NZ 55.578° N, 90.096° W, 1.3599°/Myr; SA 54.999° N, 85.752° W, 0.6365°/Myr; Pacific frame; **check the longitude signs against the table, as for the Antarctic poles**), laid on the slab plane and normalised.
- `theta` = signed angle on the slab plane from `u_t` to `b'`, positive towards `u_c`; `theta_c` = angle from `u_t` to `u_c`. Radians, in (−π, π].

**Densities** (radians):
```
f_I(psi, theta) = psi / s_psi^2 * exp(-psi^2 / (2 s_psi^2))
                  * (1 / theta_c) * [Phi(theta / s_eta) - Phi((theta - theta_c) / s_eta)]
g(psi, theta)   = sin(psi) / pi          (random double couples; exact for psi <= 45 deg, kept beyond: f_I is ~0 there)
f_O             = eps * f_I + (1 - eps) * g
```
`Phi` is the standard normal distribution function. Where `theta_c` is very small, use the limit (a normal density in `theta` with spread `s_eta`).

**Weights.**
```
D   = d_I * f_I + (1 - d_I) * f_O
w_I = d_I * f_I / D,   w_C = d_C * f_O / D,   w_S = d_S * f_O / D
```

### 4.4 Fit of the four numbers
Maximise over (`s_psi`, `s_eta`, `eps`, `pi`), with 0 < eps < 1 and 0 < pi ≤ 1:
```
l = sum_i log[ pi * A_i * f_I(psi_i, theta_i) + (1 - pi * A_i) * f_O(psi_i, theta_i) ]
```
- Events: inside the footprint, a measured depth, a mechanism, no literature class, inside the box.
- Any optimiser (or EM); several starts. Intervals by bootstrap of events (2 000).
- The depth quantities are never refitted.
- Expected sizes, not targets: spreads of 10–15° (garcia_2012 p. 197; the X5 trial gave 11° and 13°), `eps` near 0.2, `pi` near 0.9.

### 4.5 Everything else stays
Literature classes (weight 1), outer rise, no slab, the deeper slab (slab top > 60 km: depth only), the sub-classes, the twins (± 12.5, ± 20 km, NonLinLoc).

### 4.6 Points the session must settle and report as defaults or questions
- **Events without a depth that have a mechanism** (shares): default, the shares of the bin are the prior (`d` = shares) and 4.3 applies with them; no `pi`.
- **The Antarctic plane:** default, the same rule with the plane's own normal and the SA\AN slip direction; no in-slab under it (weight below the plane goes as today).
- **The magnitude floor of the fit set:** default, every event with a mechanism.

## 5. What is published and what is ours
| | mechanism test | result |
|---|---|---|
| garcia_2012 pp. 196–197 | P axis within 30° of the trench normal and of the interface dip; rake 90° ± 60°; either nodal plane | pass or fail, then depth ± 20 km; one class |
| rollins_2025 p. 1709 | dip ≤ 75°, rake 30–150°, slip within 60° of the plate motion; either nodal plane | pass or fail, then depth within 10 km or 2σ; a failed mechanism: upper plate above the interface, intraslab below; partial probabilities only for default depths |
| haynie_2026 p. 1193 | Kagan angle to the slab orientation, factor 1 at 30° to 0.25 at 53° (Table 1) | score; the highest wins (p. 1192) |
| ours | tilt from the slab plane and slip between trench normal and convergence, apart, as densities | a probability per class |

- rollins_2025 p. 1714 names as future work the Kagan angle and "probabilistic classifications for all events in subduction regions (rather than just for default-depth events)".
- **Ours, no reference:** the two angles as a test; the shapes of `f_I`; the look-alike share `eps`; `pi`; fitting them with the depth weights as mixing weights.
- **Read on the page for the parts:** the limits of interface slip (stanton-yonge_2016 p. 2004); mechanism errors from a 3-D normal rotation vector and the random double couple (kagan_1992 pp. 309, 311); mixture with a uniform group and EM (vonspecht_2017 pp. 8–11); the interface group follows a Gaussian-type law (vonspecht_2017 p. 18); ACE uses the mechanism alone (vonspecht_2020 p. 2792).

## 6. Assumptions
1. Given the class, the mechanism does not depend on the depth error.
2. Tilt and slip direction are independent measures.
3. Crustal and in-slab share one distribution of mechanisms.
4. Non-look-alikes have any orientation.
5. The four numbers are the same along the margin and for all magnitudes.
6. Depth errors are honest (inherited).

## 7. Limitations to state in the paper
1. Look-alike mechanisms can only be settled by local studies (the upper-plate Iquique foreshock of 16 March 2014: sippl_2023 p. 14; crustal in `overrides_A6.csv` by Ruiz and Madariaga 2018).
2. Double couples only.
3. Events without a mechanism inside the band are taken as interface (haynie_2026 p. 1192); that weight is an upper bound, bracketed by the ± 12.5 and ± 20 km catalogues.

## 8. The tests, fixed before any fit
**Report first, before any fit:** how many of the 110 literature events have a mechanism inside the footprint.

| test | data | judges | score |
|---|---|---|---|
| 1 literature classes (decides) | the 110 events over a slab with a literature class; never in the fit | the class | three-class Brier; rows: depth only, the new method, rule 6 as in `cat-47`, the Kagan factor of haynie_2026 as published |
| 2 latitude blocks (decides) | fit on six of the seven interface segments (D-IF-03), apply to the seventh | whether the numbers hold along the margin | the four numbers per fold; the change of the left-out block's summed class weights against the all-data fit |
| 3 better depths (describes) | Riedel-Hornig (`data/raw/faults/riedel_hornig_primary_2026-11-14.csv`); Sippl 2018 (`trials/depth_error/sippl_2018/`) | where events are, from their depths, not their classes: (a) events without a mechanism that we place in the band; (b) the crustal or in-slab side of events the mechanism takes off the interface | calibration in bins of probability |
| 4 independent physics (describes) | strong-motion spectral ratio and Me − Mw by slab-top bin (`trials/type_check/README.md`, REVIEW_SRC of 18 Dec) | whether the classes behave differently in data never used to class them | the two contrasts at the same place (on `cat-41`: × 1.6, 1.4–1.9; + 0.19, 0.13–0.26); and where the events whose label changes fall |

**What the results are used for (Pablo, 19 Dec; no fallback ladder).** The method is kept on its soundness; the tests do not switch methods by themselves.
- A slightly worse score than a comparison row, or a small fraction of events classed differently, changes nothing.
- **Raise a flag** to Pablo if a simpler or previously used row (depth only, rule 6, the Kagan factor) performs much better. Working definition, ours: on test 1 the 5–95 % range of the paired bootstrap (2 000 resamples) of the Brier difference lies entirely on that row's side; or in test 2 a left-out block changes its summed interface weight by more than 5 %. A flag is a report with the numbers and the events behind it; Pablo decides what follows.
- An assumption check that fails is reported the same way, with what it would take to relax it (for example the two densities measured as histograms of the two angles).

**Assumption checks:** scatter of `psi` against `theta` for `w_I` > 0.9; histogram of `psi` for `A` < 0.05 against `eps f_I + (1 − eps) g`; refit in two magnitude ranges and for slab tops above and below 15 km; share of interface-like mechanisms against `A` in bins (a straight line from `eps` to `pi + (1 − pi) eps`).

**Flags.** The 110 events were used on 21 Nov to judge rule 6 (`trials/method_review/REVIEW.md`); Riedel-Hornig was used to argue the band; the 5 % and the bootstrap settings are ours; test 1 is run once and nothing is retuned after it.

## 9. Corrections outside the method
- `docs/methods/CLASSIFICATION.md`: the partial class likelihoods are in rollins_2025 p. 1709 (events with default depths), not rollins_2024 p. 163; Pablo: petersen_2024 p. 30 does not support a probabilistic classifier (not checked in this session).
- Introduction of paper C: the sentence "a nodal plane roughly parallel to the interface surface and a slip direction similar to the plate convergence direction" cites garcia_2012, rollins_2025 and haynie_2026. On the page: garcia_2012 uses the trench normal and prefers it to the convergence direction (p. 197); rollins_2025 has no parallel-plane condition (dip ≤ 75°). Proposed: "… a slip direction between the trench normal (García et al., 2012) and the plate convergence direction (Rollins et al., 2025)".
- `docs/REFERENCES.md`: add rollins_2025, kagan_1992; garcia_2012 now has a PDF. All three are in `refs/`, read on 19 Dec.
- Statistics texts quoted from memory, not read: Dempster, Laird and Rubin 1977; Hastie, Tibshirani and Friedman 2009; Brier 1950; Fisher 1953; Banfield and Raftery 1993.
- Before the paper cites test 4: whether EQEnergy's corrections use the catalogue depth (Convers and Newman 2011, not read); numeric energies instead of values read off plots.
