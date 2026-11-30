# CR handoff: multi-fault ruptures, 18–24 Nov 2026 (off the record)

From the psha_chile8 CR conversation, for the new CR session of psha_chile9 (brief CR_01, `orchestration/CR.md`).

All of this work was off the record ("this conversation is off the record", Pablo, 21 Nov). Nothing went into psha_chile8 `model/`, CURRENT, DECISIONS or the WORKLOG. Everything is in `psha_chile8/drafts/crustal/` and `psha_chile8/drafts/crustal/overnight/`. The full write-up is `overnight/REPORT.md` and the literature synthesis is `overnight/AYSEN_SYNTHESIS.md`. Paths below are relative to `psha_chile8/drafts/crustal/` unless stated.

## 1. What we worked on, in order

1. **18 Nov, before the 18b build.** Jump and thickness trials on the model's own code: `mf_t20.py`, `mf_t20_jumps.py`. Then the 18b build and the handoff (`docs/psha_chile8_reports/CR_state_2026-11-18.md`).
2. **21 Nov, mapping and rupture sets.**
   - Liquiñe–Ofqui (LOFS) gaps of database A against CHAF, measured from the trace tips: `lofs_gaps.py`, `lofs_tips.py`.
   - Slip rates of A against MASCSN26.
   - Rupture-set cases T0–T4 (`mf_tests/`):
     - T0: the model, jump 15 km;
     - T1 / T1b: jump 5 / 10 km;
     - T2 / T2b: as T1 / T1b with the A tips extended across the gaps CHAF bridges;
     - T3 / T3b: as T2 / T2b with the secondary traces linking;
     - T4: jump 10 km, CHAF tips, partial ruptures.
   - Each case at ψ 0.6 / 0.8 / 1.0, scored against a GR fit of the arc south of 37° S: Mw ≥ 5, the 1927 and 1960 historical steps, thickness 10 / 15 / 20 km.
   - Slip-rate and coupling cases (`mf_tests/sliprates.py`).
3. **21 Nov, night 1 (`overnight/`, REPORT.md top).** Why the fault model has a Mw 6 bulge:
   - Fault moment is about right (GEM geometric mean 0.98–1.31 × the fit's moment). The bulge comes from how the moment is distributed over magnitudes, not from too much moment.
   - 96 % of the Mw 6 rate comes from faults rupturing alone, each with a GR truncated at its own Mmax.
   - First UCERF3-style inversion, and BEM proportions as slip rates (worse).
   - Then the four checks on whether the inversion holds:
     - convergence, checked against an exact bounded least-squares solve (BVLS);
     - the UCERF3 form of Page et al. 2014;
     - b ± 1σ targets;
     - the spread over an ensemble of solutions.
4. **22 Nov, Coulomb.**
   - Coulomb stiffness between subsections from the bem_learning kernel. First on the 10 km BEM mesh, then our own 20 km subsections.
   - Both are frozen as data.
   - Coulomb change at every jump. Filter "no negative jump" applied (run5).
   - SHERIFS on the filtered paths (run6).
   - The NSHM23 rupture plausibility filters rebuilt on our path set (run7, `nshm23.py`).
5. **22–23 Nov, night 2.**
   - A port of the published SHERIFS 1.3 rules (`sherifs13.py`) and a 1 512-case SHERIFS sweep (run8).
   - An audit of the UCERF3-form inversion, 99 cases (run9).
   - The NSHM23 inversion form with no catalogue.
   - On-fault share of the arc seismicity (`onfault.py`).
6. **23 Nov.**
   - Branches with the choices that come from the fit trimmed: run11, 720 cases, fig13.
   - Thickness × slip-budget grid: run12, fig14.
   - Check against the original SHERIFS code, which showed my port was biased: fig15.
7. **23–24 Nov, night 3.** The LOFS alone (south of 37.9° S, rest of the arc seismicity as background), with the original SHERIFS code unchanged:
   - a grid of thickness 12–25 km × f 0.4–1.35 (`sherifs_orig_grid.py`);
   - the UCERF3 and NSHM23 inversion forms on the same grid (run13);
   - UCERF3 with the Coulomb filter (run13b), and NSHM23 on those paths (run13c). All in fig16.
8. **24 Nov.**
   - No class Mmax cap, giving the effective Mmax per method (run14).
   - Literature synthesis of the Aysén 1960 puzzle, done in a side session (`AYSEN_SYNTHESIS.md`).
   - Two presentation figures (`figs/present_sherifs`, `present_ucerf3`).

## 2. Pablo's decisions, in his words

None of these is in DECISIONS; all were given off the record.

- **21 Nov**
  - Methods: "I prefer only the Milner work" (the Coulomb rupture filters of Milner et al. 2022).
  - Slip rates from the BEM: "no need of getting the slip rates (it needs more work in the BEM). The thing is that perhaps 15km is a lot of jump, with low sliprates as 5mm. Also, is a heavily rained region, so fault tips may be severly underconstrained."
  - Jump: "you can also test 10km jumps btw, so we are flexible on the 5, but not as amuch as 15".
  - Fit for the region: "a GR fit with events larger than 5 (or lower if data permits it)", "include the 1927 and 1960 events with the historical steps".
  - Thickness: "OK with thickness. We are learning here."
  - Method: "I will probably use the two SHERIFS and Inversion approach."
- **22 Nov**
  - Coulomb: "Weren't we gonna use the BEM kernel? Coulomb changes can be easily gotten from there. I dont want to invent any more new code that I cant manage."
  - Storage: "The kernels can be stored as data right? In the repro package, I dont wan't to make the bem code reproducible."
  - Friction: "Its okay to assume mu=0.5". Then: "compute the 20km one and store it. Store both in the same format."
  - The tree: "Im happy to have single-fault/multi-fault, the latter with SHERIFS/UCERF as branches, or at least for the Tornado." Also: "I need to analyze what should be left to the tree, and what should actually be a fit (e.g., 20km depth is more consistent with Aysen than 10km depth)."
  - Coupling against slip rate: "Conceptually slip_rate variability and coupling is different (… long-term deformation might record both seismic/aseismic slip, but 'coupling' … represents how much goes to seismic of the resulting moment)."
  - Shapes and off-fault: "single fault shapes goes to tornado, if we want to discard them. Off-faults I guess should always be include".
  - Class Mmax (asked, not decided): "wouldnt it be better to just use mmax rather than class mmax? or tornado it?"
  - Filters: "build the NSHM23 filters on our path set. Keep our old rules for comparison too."
  - Circularity: "the reasoning with the phi problem, as either fiting or assuming as seismic/aseismic could be circular, so becareful."
- **23 Nov**
  - Target: "It is not a problem we dont reach 7.7, but 7.5 or something like that."
  - The 7.7 rate: "the rate of 7.7 probably is underestimated … or also came exclusively from the valdivia earthquake >>> tbdiscussed in the paper".
  - ψ: "The studied phi (non released eq rates) in SHERIF, can be stated as an explorative phi, and we can build the phi branches from there (also there is uncertainty in the slip rate, which both can act combined)".
  - Reporting: "we can have a range, but highlight which parameter combination would give the 7.7 >> not necessarily for branches, but to say what is the most likely combination (reducing the 6 bump ofc too)."
  - On 20 km with slow slip below 10 km: "the required coupling to get that is what answers the question: which physical constraints are 'consistent' with the generation of mw 7.7".
  - Original code: "install the original SHERIFS … your modification may have been bias to what I was asking. That is not the idea."
  - Region: "run the LOFS isolated, with background seismicity in the intraarc only for latitudes lower than -38 … NO need to mix other northern arc seismicity."
  - Code changes: "Try making the least modifications to the original formulations/code, since usually these could be unjustified."
- **24 Nov**
  - Jump and Coulomb: "since we are relaxing the 5km (for fault tip covered reasons), we should havr at least the coulomb filter on right?" (yes).
  - Aysén 1960: "There is an aftershock 5.7 in the west master trace that same day … we don't reallly have the recurrence of that event, so maybe we are completely overshooting that aysen type earthquake."
  - The western-branch location of 1960 is Pablo's hypothesis (AYSEN_SYNTHESIS.md, section 3).
  - Fit window, asked and not decided: "Do you recommend doing crustal fits then from 1964 onwards, excluding aysen?" My recommendation: yes. Fit the complete period, and use Aysén 1960, Magallanes 1879 and Fagnano 1949 as tests, P(≥ 1 since their date), not as fit points. This is a STATS decision.

## 3. What changed against `CR_state_2026-11-18.md`

These are findings and proposals. None of them is applied to a model yet.

| item | 18 Nov (18b) | now |
|---|---|---|
| Partition method | The model's port of SHERIFS (`multifault.partition`, each connected cluster alone) | The port is **not** SHERIFS as published. It lacks four rules: one system, adaptive bin choice, rupture weights and target setting. It also lacks the rerun until the MFD is within `fit_quality` 10 %, which is why the original's MFDs are smooth. Reference: the original code, tomchartier/SHERIFS commit 4c12b37 (v1.3), run unchanged (section 4). Inversions: UCERF3 form (Page et al. 2014) and NSHM23 form (OpenSHA defaults), our implementations, not OpenSHA runs. |
| Rupture rule | Whole-fault scenarios (strict), jump 15 km | Tested: scenarios at 15 / 20 km; UCERF3 subsection paths at 15 km (13 328); the same without a negative Coulomb jump (6 322, longest 317 km); NSHM23 paths and filters (4 786, longest 229 km). Pablo, 24 Nov: if the jump is relaxed past 5 km, the Coulomb filter must be on. |
| Jump | 15 km | 5 km is too strict for the mapped tips: CHAF bridges many A gaps and the region is under-mapped. 10 km is acceptable; 15 km only with the Coulomb filter. Biasi & Wesnousky: no strike-slip rupture has crossed a step > 5 km; passing probability ≈ 0.25 at 5 km. |
| Thickness | 20 km fixed | Evidence gives 12–15 km: seismicity 10–12 km (Sielfeld 2019, Pérez-Estay 2020); geodetic locking 14.8 ± 3.4 km; Fagnano 15 ± 3 km. 20 km is calibration on 1960; only z × f ≈ 16–21 km is constrained by the catalogue. |
| Slip rates | GEM class 3.0 / 0.5 mm/yr | Tested GEM low / geometric mean (2.24 / 0.32) / classes / high, MASCSN26, BEM. Literature: geodetic sliver 6.5 (Wang 2007); BEM 3.5 per master fault in the south (Stanton-Yonge 2016); Holocene 14–19 (Astudillo-Sotomayor 2021, De Pascale 2021). MASCSN 4–12 is a consensus, not a measurement. BEM proportions make the bulge worse (they put slip on short traces). |
| ψ | 0.6 / 0.8 / 1.0 branch | ψ and the slip-rate scale enter SHERIFS only as the product f = ψ × scale. The catalogue caps f at about 1.35–1.5 at 15 km (≈ 3.0–3.4 mm/yr seismic slip on the main trace), i.e. ψ ≈ 0.45–0.5 of the geodetic rate or 0.16–0.25 of the Holocene rates. The SHERIFS unreleased share (≈ 40 %) gives an "explorative ψ" (Pablo, 23 Nov). |
| Scaling | Leonard | Leonard is the outlier for long ruptures. HB08, WC94, NSHM23 log A + 4.1 / 4.2 / 4.3 and width limited raise P(Mw 7.7) by 1.3–1.8 × at the same area. Mandalay 2025 (475 km, Mw 7.7; Reitman 2026) shows a long, thin Mw 7.7 exists. |
| Class Mmax cap | Pad 0.2, cap on | The cap hardly binds; the rupture set stops at Mw 7.75–8.15 (run14). Mmax comes from the linking rules and thickness, not from the method. Without the cap, SHERIFS lowers its Mw 6 rate (20 km: r6 1.06 → 0.66). |
| Region for the LOFS test | Whole arc | LOFS alone south of 37.9° S. The rest of the arc seismicity there is background, with the SHERIFS on-fault share BG_1 / BG_2; these bracket the observed 30–36 % of Mw 5–6 within 10 km of a trace. |
| Fit window | Full catalogue with historical steps | Proposal: fit from the complete instrumental period, large events as tests (section 2, 24 Nov). |
| Partial ruptures (18 Nov "worth trying" 1) | Not tried | Tried. In the model's port (T4, run2/run6) they do not remove the bulge. In SHERIFS the bulge falls when all faults are in one system with a GR target (run8, sherifs13). In the inversion it falls because the regional MFD is a constraint. |

Main result (fig16, `overnight/night3_cells.csv`, `night3_best.csv`):
- The two methods that do not use the catalogue fit as a constraint, original SHERIFS and the NSHM23 form, agree. Mw 7.7 with P ≥ 0.1 since 1830 and the Mw 6 rate ≤ 1.2 × the fit needs either 15 km with f ≥ 1.0–1.35, or 17.5–20 km with f 0.8–1.0.
- The UCERF3 form passes almost everywhere, but its Mw 6 rate is held by its MFD rows, so it is not a test.
- The NSHM23 form releases all slip and puts 1.5–3 × the fit at Mw 7.

## 4. Files

All are in `psha_chile8/drafts/crustal/`. **Current** marks what the new session should read or reuse. The rest is history.

**Current, the reference results:**
- `overnight/REPORT.md`: full write-up, sections by night. Read "Night 3", "Effective Mmax" and "UCERF3 form with the Coulomb filter" first.
- `overnight/AYSEN_SYNTHESIS.md`: evidence table E1–E27 with pages; mapping onto the fig16 grid; recommendation.
- `overnight/sherifs_orig_grid.py` → `sherifs_orig_grid.csv/.npz`: original SHERIFS, LOFS alone, z 12–25 × f 0.4–1.35 × WC1994 / Le2010 / HB08 × set_15 / set_20 × BG_1 / BG_2.
- `overnight/run13_inversion_grid.py` → `run13_inversion_grid.csv/.npz`: UCERF3 and NSHM23 forms on the same grid.
- `overnight/run13b_u3_coulomb.py`, `run13c_nshm_coulomb.py` → `.csv/.npz`: the Coulomb-filtered paths.
- `overnight/run14_nocap_{sherifs,u3,nshm}.py`, `run14_summary.py` → `run14_mmax.csv`: effective Mmax with and without the cap.
- `overnight/figs_night3.py` → `figs/fig16_lofs_methods`, `night3_cells.csv`, `night3_best.csv`.
- `overnight/figs_present.py` → `figs/present_sherifs`, `figs/present_ucerf3`: presentation figures, 15 / 20 km, no cap, observed rates with Poisson bounds, Aysén 2007 and 1960 as stars.
- `overnight/sherifs_orig_case.py` → `sherifs_orig_check.csv`, `figs/fig15_sherifs_original`: one cluster, original against port.
- `overnight/sherifs_orig_lofs.py` → `sherifs_orig_lofs.csv`: whole LOFS, original against sherifs13 (sherifs13 gives 10–50 % more large events).
- `overnight/onfault_lofs.py` → `onfault_lofs.csv`.

**Current, reusable pieces:**
- **Coulomb stiffness, frozen as data** (Pablo, 22 Nov): `overnight/frozen/coulomb_stiffness_10km_2026-11-22.npz` (bem_learning mesh) and `coulomb_stiffness_20km_2026-11-22.npz` (our 5 km subsections, 2 km patches).
  - Format: see `overnight/coulomb_freeze.py`. cff is receiver × source in MPa/m; also fpos, the subsection key and the scalars.
  - Settings: friction 0.5, λ = μ = 30 GPa.
  - Built by `coulomb_bem.py` (bem env, cutde), `coulomb.py` and `coulomb_geom.py`. **Copy these two files into psha_chile9 `data/`.** The BEM code itself is not to be made reproducible.
- `overnight/coulomb_jumps.csv`: Coulomb change at each of the 33 226 jumps.
- `overnight/nshm23.py`: NSHM23 rupture plausibility filters, as in OpenSHA `CoulombRupSetConfig` commit a0bba0d. Simplifications are listed in its docstring.
- `overnight/night2.py`: systems, NSHM23 scaling relations, the UCERF3 and NSHM23 inversion rows, BVLS solve.
- `overnight/harness.py`: regional fit, slip-rate rules, rupture sources, metrics.
- `overnight/sets_cache.py` → `overnight/cache/sets.pkl`: rupture sets strict15 / strict20 / u3 / u3_noneg / nshm.
- `overnight/run9_shared.py`: the on-fault share `fon`.
- **Original SHERIFS environment** (not in the repo; it was in the session scratchpad and will be lost):
  - clone tomchartier/SHERIFS at commit 4c12b37 into a conda env with Python 3.10 and numpy 1.23 (it fails on numpy 2);
  - the input layout is written by `sherifs_orig_grid.py` (`write`).
  - Workarounds, all in the input:
    - `option_bg "none"` crashes: use a box zone with on-fault share 1, as a MultiPolygon with model "LOFS";
    - keep Mmax_range at [0, 10]: a tighter range makes it redraw the scaling coefficients;
    - **one scaling law per run**: `Sources_Logic_Tree_Creator.py` line 501 applies the last law of LT.toml to every branch;
    - Shaw2009mod reads an undefined variable;
    - WC1994 (area) subtracts 0.13 for single faults, and magnitudes are rounded to 0.1.

**Superseded** (kept for the record; do not build on them):
- `mf_t20*.py` (18 Nov).
- `mf_tests/` (T0–T4, `sliprates.py`, `lofs_gr.py`). Model's port, superseded by the original code, but the T-case rupture-set counts and lengths still hold.
- `lofs_gaps.*`, `lofs_tips.*`, `lofs_sliprates.*`. Still valid as maps of the A gaps against CHAF and of A against MASCSN.
- `overnight/run1_budget`, `run2_inversion`, `run3_sherifs`, `shares` and fig1–4. The night 1 moment-budget and share findings hold; the method is superseded.
- `overnight/run4_u3` and fig5–6; `run5_coulomb`, `run6_sherifs_cff`, `run7_nshm23` and fig7–10.
- `overnight/sherifs13.py` and everything built on it: run8, run10, run11, run12 and fig11, fig13, fig14. sherifs13 differs from the original on the whole LOFS. Use the original-code grid instead.
- `overnight/run9_inversion_audit` and fig12. The list of criticisms still holds (REPORT.md night 2 section 3).
- `t_*.py` scratch tests.

## 5. The papers Pablo added

The side synthesis session read these from the PDFs in `psha_chile9/refs/` (AYSEN_SYNTHESIS.md, rows E2, E6, E13, E17, E23, E25). I did not read them myself; I read Chartier et al. 2019, the SHERIFS and OpenSHA code, and Page et al. 2014.

- **Biasi & Wesnousky 2016**, BSSA 106(3):1110–1124 (`biasi_wiesnousky_2016.pdf`), pp. 1113, 1119, 1122; **2017**, BSSA 107(6):2543–2560 (abstract); **2021**, BSSA 111(4):2235–2247, Table 2 p. 2239.
  - Of 76 ruptures, ~90 % end at a fault end or a step ≥ 1 km.
  - The largest strike-slip step crossed is 5 km; steps ≥ 6 km "should almost always stop rupture".
  - Passing ratio 1.89 − 0.31 × step width, even odds at ~3 km.
  - Passing probability by step: 1 km 0.645, 3 km 0.49, 5 km 0.254. By bend: 25° 0.474.
  - For the model: a published table to weight long LOFS chains, not applied yet. A 300–400 km chain crossing several 5–15 km steps has a serial probability of about 0.01–0.1.
- **Wils (file `wills_etal_2018.pdf`) et al. 2018**, JGR 123:324–343, Table 3 p. 337, pp. 336–340.
  - Aysén fjord: six definite LOFZ Holocene events, one per ~2 100 yr, no magnitudes.
  - The youngest deposit below 2007 is 710–830 cal yr BP: **1960 left no landslide deposit**, while the 2007 Mw 6.2 did (p. 339).
  - Strong argument that 1960-06-06 was not a shallow brittle Mw 7.7 near the fjord: either slow and deep, or on the western branch, or smaller.
- **Stanton-Yonge et al. 2016**, Tectonics 35:1990–2013, pp. 1994, 2001, 2003–2004, 2008–2009, Tables 1 and 3.
  - BEM long-term slip on free-slipping faults: eastern master 3.5 → 0.5 mm/yr northward, western master 3.5 dextral to 7 thrust.
  - The LOFS takes only ~30 % of the 12–13 mm/yr margin-parallel residual (p. 2004).
  - Rosenau's rates depend on the assumed shear-zone width.
  - Transverse faults are given 15 km as the seismogenic limit (p. 2001).
  - Mw 6.4–7.1 on 20–25 km segments (Table 3); a 1 200 km rupture is "extremely unlikely" (p. 2008).
- **Reitman et al. 2026**, SRL, Mandalay Mw 7.7 2025 (abstract).
  - 475 km of rupture, 1.6–4.7 × what length scaling predicts; narrow width; mean surface slip 3.3 m.
  - Simple geometry, no step-overs; supershear.
  - For the model: long and thin is possible on a simple fault. The LOFS is not simple (steps of 5–15 km).
- **Lange et al. 2008**, Tectonophysics 455:14–24, pp. 18–19, Fig. 7.
  - At 42–43° S, all hypocentres are < 10 km below the LOFZ outcrops; the deepest is 7.6 km (minimum depth extent ~8 km).
  - Stanton-Yonge's "at least 15–20 km" citing this paper is not in it.
- **Kanamori & Stewart 1979**, PEPI 18:167–175, pp. 167–171.
  - 1960-06-06: Ms 6.9; M0 5.6 × 10²⁰ N m ("probably the lower bound").
  - A 1.5–2 h coda with ≥ 15 slow events.
  - Placed at 45.5° S 73.5° W, "probably on a transform fault on the extension of the Chile Rise", not the LOFS.
  - That location is 0.4–3 km from the western master trace (Canal Costa), 64–71 km from Puerto Aysén. ISC-GEM is ~45 km east.
- Not readable: Wesnousky 2006 (`refs/faults/wesnousky_2006.pdf`) does not extract to text.
- Not found: the author list of the 2022 Tectonophysics paper on locking depth (E14).

## 6. Open, and what I would do next

**Open:**
1. Is 1960-06-06 an ordinary brittle Mw 7.7, and where was it? (AYSEN_SYNTHESIS sections 3 and 5.) One slow-event moment; no fjord deposit; two locations 45 km apart. Report the location as a sensitivity (western chains only against all chains), not a branch.
2. Thickness: 12 / 15 km as the evidence branch; 20 km only labelled "calibrated on 1960", or dropped (Q-20).
3. Slip rate × ψ: replace "ψ 0.6 / 0.8 / 1.0 at the GEM class rate" with a measured rate × low ψ (geodetic 6.5 central, Holocene 14–19 high). The product stays f ≈ 1.2–1.35 at 15 km, so no new runs are needed (Q-22, Q-23).
4. Method in the tree: single-fault / multi-fault, with multi-fault as original SHERIFS and an inversion form as branches or tornado rows (Pablo, 22 Nov, not settled).
   - The UCERF3 form needs the catalogue MFD as a constraint (circular with the test).
   - The NSHM23 form needs none but overshoots Mw 7 by 1.5–3 ×.
5. Rupture set: 15 km with the Coulomb filter (Pablo, 24 Nov) against 10 km, plus the Biasi–Wesnousky passing weights (Q-63).
6. Scaling for long ruptures: Leonard alone or a branch with HB08 / WC94 / NSHM23 (Q-19).
7. Fit window from the complete instrumental period, with the large events as tests (STATS decision).
8. Class Mmax: drop the cap (it barely binds) or tornado it (Pablo's question, 22 Nov).
9. Not done: hazard runs, OpenQuake checks, the other classes (Patagonia, Fagnano), Biasi–Wesnousky weights, SHERIFS seed spread, OpenSHA's own Coulomb thresholds beyond "no negative jump" in the UCERF3 set.

**What I would do next in psha_chile9:**
1. Port only what CR_01 Part 1 needs. Treat this note as background for Part 2 trials 1, 3, 4 and 5, not as code to port wholesale.
2. Bring in the two frozen Coulomb matrices as data, and `nshm23.py` as the filter. These are the only multi-fault code worth keeping as is.
3. For SHERIFS, run the original code (commit 4c12b37) through its own environment, with the input workarounds above. Do not reuse `multifault.partition` or `sherifs13.py`.
4. First trial: thickness 12 / 15 against D90 (Q-20), with the evidence table of AYSEN_SYNTHESIS.md E14–E18.
5. Then the LOFS rupture set: 15 km + Coulomb, original SHERIFS, scaling branch. Use the fig16 test (P(7.7 since 1830) ≥ 0.1, r6 ≤ 1.2) with the fit refitted on the complete period once STATS decides.
