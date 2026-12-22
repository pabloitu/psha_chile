# WATER: where the difference with the CSN model comes from

Session file for the waterfall analysis. Briefs and reports go here, one after the other.

## Brief WATERFALL_01 (orchestrator, 13 Dec; to run Monday 14 Dec, morning)

A **new** Claude Code session on pansito. Pablo is away until 16:00, so work unattended: put the long work in one script with a log, and stop only for a real blocker (write it at the top of the report). Use the allowlist already in `.claude/settings.local.json`; where a command would ask for permission, prefer one that doesn't.

**Read first:** `CLAUDE.md`; `docs/methods/CSN_COMPARISON.md` (sections 1 and 3); `runs/compare/csn-01/run.yaml` and its `tables/` (`theirs.csv`, `summary_pga.csv`); `runs/hazard/haz-18/tables/csn.csv`; this brief.

**Why:** our PGA at 475 yr is 1.6–2.5 times the CSN's published values from Arica to Talca. Pablo shows Francisco Bravo (CSN) on Tuesday where this comes from, step by step, and the same analysis goes into the methods paper. Nothing in the model changes. This is post-processing plus one small rerun of the CSN port.

**Do not touch:** the running chain (`logs/final3/`, `runs/hazard/haz-21/` while it is being written), `config/*.yaml`, `data/`, `src/` (no code changes; the script lives in the run folder). Write only in `runs/compare/csn-02/` (new) and in this file. No git.

### Steps
1. **Our model.** Wait until `haz-21` has its site tables (`logs/final3/chain.log`). Use `haz-21` if it holds, per family (interface, in-slab, crustal), the mean hazard curves at the 25 sites under both ground-motion sets, `proposed` and `csn_exact`. If it doesn't, or isn't done by 12:00, use `haz-18` and say so in the first line of the report.
2. **The CSN port at the 25 sites.** Run the CSN interface and crustal jobs of `csn-01` again (their sources, their ground-motion set, Vs30 900, the settings of `csn-01/run.yaml`) at the 25 sites of the final run. `csn-01` had 21: Huasco coast, Fray Jorge coast, Fray Jorge 24 km E and Ovalle are missing. Keep the full mean curves. Run locally. From the times in `csn-01/jobs/*/oq.log`, say in the log how long this will take before starting.
3. **Check the port.** The port has no Contreras & Boroschek branch (not in OpenQuake). At Concepción, Valdivia and Puerto Montt, where the CSN's in-slab is small, port interface + crust is 10–12 % above their published total (`csn-01/tables/theirs.csv`). Measure that factor at those three sites, at 475 and 2475 yr. Report it; do not turn it into a rule.
4. **The CSN in-slab, by difference.** At each site and return period, compute in annual rate at the published ground motion: their published total (`data/restricted/mascsn26/csn/MASCSN26.csv`) minus port interface + crust, read from the port curves (rate = −ln(1 − PoE)). Do this twice: as is, and with the port divided by the factor of step 3. Where the difference is zero or negative, write "not resolvable". No clipping, no fit.
5. **The waterfall, in rate space,** at the 25 sites, PGA at 475 and 2475 yr (SA(1.0) too if the published file has it). Start from the CSN published value and change one family at a time:
   1. interface: their port → ours, both under `csn_exact`;
   2. in-slab: theirs by difference (step 4) → ours under `csn_exact`;
   3. crust: their port → ours under `csn_exact`;
   4. ground-motion models: ours `csn_exact` → ours `proposed`, family by family.

   For each step, give the factor on the ground motion at the return period. Order as above; also give each step's factor when it goes first (the order effect). Sites south of Valdivia: compute, but mark them "outside the comparison" (the CSN's crustal model Arteta 2023 dominates there; Pablo, 13 Dec). Vs30 800 against 900: ignore, state it (± 0.2 %, CSN_COMPARISON).
6. **Output.**
   - `runs/compare/csn-02/tables/waterfall.csv`: every site, return period, step, factor, with both in-slab versions of step 4.
   - One figure, `runs/compare/csn-02/figs/waterfall.png`, for Calama, Santiago centro, Arica, La Serena, Huasco coast and Concepción: the factor of each step stacked from the CSN value to ours, in the pituPLOTS style (`docs/FIGURE_STYLE.md`).
   - `runs/compare/csn-02/tables/shares.csv`: our family shares (interface, in-slab, crustal) at the 25 sites under both sets, `proposed` and `csn_exact`, PGA at 475 and 2475 yr. This tests the claim of the methods paper: whether in-slab still controls the inland sites (Santiago, Calama, Arica) with the CSN's ground-motion models.
   - At the top of the report, half a page in plain words: at each of the six sites, where the ratio comes from, and where the subtraction of step 4 does not resolve.

**Takes long:** step 1 (waiting for `haz-21`); step 2 (the OpenQuake jobs, likely under an hour).

**Report:** below, as `## Report WATERFALL_01`, with the usual sections (Done, Outputs, Figures to look at, Defaults taken, Questions for Pablo, Left to do).

## Brief WATERFALL_01, amendment (orchestrator, 13 Dec, Pablo's request)

Read this with the brief above; where they differ, this wins.

**Run ids.** The final run is now `haz-22` on interface `if-12` (Allen–Hayes alone, DECISIONS item 26), not `haz-21`. Use `haz-22`; the 12:00 fallback to `haz-18` stays, said in the first line of the report.

**Why the change (Pablo, 13 Dec):** he wants to see, at the high sites, what raises our hazard above the CSN's, piece by piece: first inside the interface, then each piece of in-slab added on top. "Este análisis de cascada va a ser súper bueno para nosotros tener claro qué es lo que está inflando nuestro hazard."

**Sites.** All 25 in the tables. The figure and the half-page summary cover eight: coast Iquique, Huasco coast, Fray Jorge coast, Valparaíso, Concepción; inland Copiapó, Calama, Santiago centro. If Copiapó is not one of the 25, run it in `csn-02`'s own jobs (our final sources and the CSN port, one site) and say so.

**Step 5 replaced: the cascade.** PGA at 475 and 2475 yr, in rate space, one change at a time, the hazard value (g) after each step and its % change:
1. **Start:** the CSN interface port (`csn_exact`).
2. **Interface, factor by factor, CSN → ours,** all under `csn_exact`, so the steps are source changes only. Reuse the ladder of `trials/interface_bridge/bridge.py` (forward and reverse; read `ladder_csn_fwd.csv` for its steps: discretisation, scaling, MFD, extent, zone edges, our tree), copied into `csn-02` and pointed at `if-12`: the scaling step is now Leonard → Strasser → Allen–Hayes alone. End: our interface of `haz-22` under `csn_exact`. Give the forward and reverse order; where they differ by more than 3 points, say so.
3. **+ CSN in-slab, below 50 km** (theirs by difference, step 4 of the brief, both versions). Mark "not resolvable" where it is.
4. **CSN in-slab → our in-slab with hypocentres from 50 km down** (`csn_exact`). Use the tornado row that removes in-slab hypocentres above 50 km if `haz-22` has it (`from50`, CSN_COMPARISON section 5); otherwise run it in `csn-02` with our final in-slab sources.
5. **+ our in-slab above 50 km** (the shallow slab): our full in-slab of `haz-22`.
6. **Crust:** their port → ours.
7. **Ground-motion models:** `csn_exact` → `proposed`, family by family (interface, in-slab, crust).

The end must equal our total of `haz-22` under `proposed`; the start plus their in-slab and crust must equal the CSN published value (with the step-3 factor of the brief). Give both closures in the table. Steps 3–7 also in reverse order (each step first), for the order effect.

**Output, changed.** `waterfall.csv` holds every step above. The figure: one waterfall per site for the eight sites (two rows, coast and inland), PGA 475 yr, bars from the CSN interface to our total, each step coloured by family (interface, in-slab, crust, GMMs), the CSN published total marked as a line; pituPLOTS style. The half page names, at each of the eight sites, the two largest steps up.

**Takes long:** the interface ladder (one OpenQuake job per step and order, local, at 25 sites); measure from `trials/interface_bridge/jobs/` and say the estimate in the log before starting.

## Brief WATERFALL_01, amendment 2: the catalogue step (orchestrator, 13 Dec; Pablo: "We are missing the catalog also, the catalog effect")

In step 2 of the cascade, the ladder's "MFD theirs → ours" mixes three things: their catalogue against ours, their rate method against ours, and our tree. Split it, for the interface only:

1. **Rebuild their rates.** Their interface is three `complexFaultSource` with a truncated GR from Mw 5 (`Interplate_CSN25_Leonard14.xml`: `inter_1` 15–25° S, a 4.83 b 0.84 Mmax 9.3; `inter_2` 25–36° S, 5.57, 0.92, 9.3; `inter_3` 36–45° S, 4.38, 0.78, 9.6). Fit those a and b again with their method as the report states it (bravo_2026 p. 30 and the pages it cites: Knopoff declustering 100 km and 130 days, their completeness, their fitting method, their classification by depth with the interface above 50 km) on their catalogue `CAT_MASCSN26.csv`. Write the page of every choice. Report how close you come to their a and b, per zone, and the N(≥ 7) and N(≥ 8) each gives. Where the report doesn't say, write the gap and take the simplest reading; don't tune to hit their numbers.
2. **Their method on our catalogue.** The same fit on our final catalogue (`cat-35`, the run `haz-22` used), events in their three zones by their rule (interface above 50 km at the epicentre's Slab2 depth), our magnitudes.
3. **The cascade's MFD step becomes three steps:** their a, b → their method refitted on their catalogue (the reproduction error, shown, not hidden) → their method on our catalogue (**the catalogue effect**) → our rates (**the method effect**: full catalogue, class weights, our completeness and fit). The rest of the ladder is unchanged.

If step 1 misses their a by more than 0.1 in any zone, keep going, but say in the first lines of the report that the split is approximate there.

Only the interface. Their in-slab is not distributed; its catalogue effect cannot be split here.

## Brief WATERFALL_01, amendment 3: what to deliver (orchestrator, 13 Dec, with Pablo)

This replaces every "Output" part above. Three figures for Bravo, one more for the paper, two tables. Mock-ups were shown to Pablo on 13 Dec (Fig. 1 with the 3 Dec ladder, Figs 2 and 3 with invented values, layout only); follow their layout. Slide size 13.33 × 7.5 in, pituPLOTS style.

**Crust: one segment, not split.** Pablo, 13 Dec: the CSN's crustal ground-motion model (Arteta 2023) is not to be discussed. Crust enters the bridge as one step, "crust (sources and ground motion)", their port → ours, grey; it is not split and not named by GMM anywhere.

**Fig. 1, `fig1_interface.png`: what raises the interface hazard.** A table-heatmap: rows the interface steps of the cascade (scaling Leonard → Allen–Hayes; geometry; zone edges; catalogue; rate method; Mmax; our tree), then a row **"ground-motion models, CSN set → ours"**, then the total in bold; columns the coastal sites Iquique, Huasco coast, Fray Jorge coast, Valparaíso, Concepción. Each cell the % change of the **interface hazard** (PGA 475 yr) at that step. Merge steps below 1 % everywhere into "other" and list them in the note.

**Fig. 2, `fig2_inslab.png`: what the in-slab adds on top of the interface.** Same layout, eight sites (the five above, Copiapó, Calama, Santiago centro). Rows: + CSN in-slab below 50 km (by difference); their in-slab → ours below 50 km; + our in-slab above 50 km; **ground-motion models, CSN set → ours** (in-slab); total. Each cell the % change of the **total hazard** (interface + in-slab + crust). Write "n.r." where step 4 of the brief is not resolvable.

**Fig. 3, `fig3_bridge.png`: from the CSN map to ours.** One horizontal bar per site (the eight), log scale, from their published PGA 475 yr (× 1) to ours; segments: interface sources, in-slab sources, ground-motion models (hatched), crust (grey), port and rebuild error (light grey, own segment). The ratio printed at the end.

**Fig. 4 (paper), `fig4_gmm.png`: where each ground-motion model lies.** For interface and in-slab (two panels), at the eight sites: PGA 475 yr of that family's hazard with each GMM alone, as dots: ours (interface Parker 2020, Abrahamson–Gülerce 2020, Zhao 2016; in-slab Parker 2020, Zhao 2016) in one colour, the CSN set (`csn_exact`: Contreras & Boroschek 2015, Idini 2017, Montalva 2017, Youngs 1997, Zhao 2016; in-slab CB15, Montalva 2017, Youngs 1997) in another, each model its own marker named in the legend; a bar for each set's weighted mean. Sources: ours of `haz-22`, the same for both sets. Use `haz-22`'s branch curves if it kept them; else run the branches in `csn-02` (one job per GMM and family, 25 sites).

**Tables.** `waterfall.csv` (every step, site, return period, PGA and SA(1.0), ordered and Shapley values, both closures); `gmm_branches.csv` (Fig. 4's values, 475 and 2475 yr).

**Order and checks** as before: GMMs last in the bridge, since the CSN in-slab exists only under their set; Shapley values beside the ordered steps; both closures exact or the figures are not drawn.

**The half page at the top of the report:** the three largest interface factors and the two largest in-slab factors at the eight sites, and where each GMM sits against its set's mean. Nothing else.

## Brief WATERFALL_01, amendment 4: start tonight, in two phases (orchestrator, 13 Dec, Pablo)

Start now on pansito; don't wait for Monday. Everything that does not need `haz-22`'s results runs tonight.

**Phase A, tonight (no `haz-22` results needed):**
1. The CSN rate rebuild and the catalogue split (amendment 2): Python only.
2. The CSN port at the 25 sites (plus Copiapó if it is not one of them).
3. The interface ladder on `if-12` (amendment 1).
4. The ground-motion branches for Fig. 4 (amendment 3), on our final sources: take the source run ids that `haz-22` uses from its `run.yaml` or `logs/final3/chain.log`, not from memory.
5. The script that makes the tables and the four figures, tested on `haz-18` so it only needs the new run id tomorrow. Figures from `haz-18` are test output: name the folder `test_haz18/` and don't report their numbers.

**Phase B, when `haz-22` has its site tables:** the closures, the tables, the figures, the report. If `haz-22` is not ready by 12:00 Monday, use `haz-18` and say so in the first line.

**Sharing pansito with the final run.** The chain runs on rs1, rs28 and rs80, but fetches and builds tables on pansito. Local OpenQuake jobs: at most half of pansito's cores (set it in the job or the OpenQuake config of the run folder, not the global one), one job at a time. Don't touch rs1, rs28 or rs80. If the chain's log shows a local step slowing or failing while your jobs run, pause yours and write it in the report.

**If the model changes tonight** (Pablo may change something after the tornado): what ran on the old sources stays as a test; rerun only the parts whose sources changed, and say which.

## Report WATERFALL_01, Phase A (13 Dec, 22:30)

**The catalogue / method split of the interface MFD is approximate in zones 2 and 3:** their method refitted on their catalogue misses Table 16's a by −0.38 (zone 2) and −0.22 (zone 3); zone 1 is within 0.01. No blocker. Phase A is done; Phase B waits for `haz-22`'s site tables (none at 22:30; its tree jobs are already fetched).

### Half page
Moved to the final report below (`## Report WATERFALL_01`), with the same PGA numbers and the three periods.

### Done
1. **CSN rate rebuild and catalogue split** (amendment 2; `runs/compare/csn-02/rebuild.py`). Their method as bravo_2026 states it: classes p. 28 (interface: hypocentre within 10 km of Slab2 where Slab2 at the epicentre is at most 50 km deep; Tables A1 and A2, pp. 139–149, override it for the events they name, p. 30); Knopoff windows 100 km and 130 days × 3^(m−7) on the whole catalogue (p. 30, eqs. 3–4), then classes and zones (p. 38); completeness read off Figs. 16, 19, 22 (pp. 42, 45, 47); Weichert (p. 56); Mmax of Table 16. Every gap and the reading taken: `tables/rebuild_choices.csv`.

   | zone | Table 16 a / b | theirs refitted a / b | N(≥7) T16 / refit / our catalogue | N(≥8) T16 / refit / our catalogue |
   |---|---|---|---|---|
   | 1 (15–25° S) | 4.83 / 0.84 | 4.82 / 0.855 | 0.088 / 0.068 / 0.048 | 0.0118 / 0.0088 / 0.0063 |
   | 2 (25–36° S) | 5.57 / 0.92 | 5.19 / 0.887 | 0.134 / 0.095 / 0.089 | 0.0152 / 0.0116 / 0.0122 |
   | 3 (36–45° S) | 4.38 / 0.78 | 4.16 / 0.801 | 0.082 / 0.036 / 0.043 | 0.0130 / 0.0054 / 0.0074 |

   Their method on our catalogue: a / b 4.63 / 0.85, 4.75 / 0.83, 3.79 / 0.74. The miss in zones 2 and 3 lies in the events selected, not the fit: their observed rate above Mw 5 (Fig. 33, p. 57, read by eye) is about 3.7, 8.5 and 2.6 per year; mine 3.5, 5.7 and 1.5. Even in zone 1, the small b difference lowers N(≥ 8) by a quarter.
2. **CSN port at the 25 sites** (`port_if`, `port_cr`). Copiapó is one of the 25, so it needed no extra job. Run under `csn_exact`: Contreras & Boroschek (CB15) now runs as a local model, as rock at Vs30 900. The four-model set of csn-01 is read out of the same job.
   - **Step 3, port interface + crust over the published total** (PGA; Concepción / Valdivia / Puerto Montt):
     - 475 yr: 1.021 / 0.995 / 1.019 (geometric mean 1.011);
     - 2475 yr: 1.002 / 0.983 / 0.990 (0.992).
     - SA(1.0): 0.96 and 0.98.
     - With csn-01's four models: 1.12 / 1.10 / 1.10. So the 10–12 % was CB15's missing branch.
   - **Step 4, the CSN in-slab by difference**, done tonight because it needs no `haz-22` results. Its share of the published rate at PGA 475 yr, as is / with the factor:
     - Iquique 0.17 / 0.19; Huasco coast 0.01 / 0.03; Copiapó 0.07 / 0.10; Calama 0.87 / 0.87; Santiago centro 0.50 / 0.51.
     - Not resolvable: Fray Jorge coast and Concepción (both versions), and Valparaíso as is.
     - Full lists per IMT and return period: rows `CSN in-slab by difference (step 4)` of `waterfall.csv`.
   - **Capped published values:** the published PGA at 2475 yr is capped at 1.4 g, the top of their levels (14 607 grid points). Huasco coast and Fray Jorge coast sit at that cap, so their 2475-yr start is a lower bound (column `capped`).
   - **The difference holds more than in-slab:** at Copiapó, Calama and Santiago centro it also holds the three CSN crustal background zones they did not distribute (Noreste, Central, Centro este, east of about 70.9° W; CSN_01).
3. **Interface ladder on if-12** (`lad_t` 12 rungs, `lad_o` 5, `tree_if`; `csn_exact`, haz-22's settings, Vs30 800, Mw ≥ 5.5). Forward order, change of the interface hazard, PGA 475 yr, %. These do not depend on `haz-22`'s tables: csn-02's `tree_if` is haz-22's job.

   | step | Iquique | Huasco c. | Fray Jorge c. | Valparaíso | Concepción | Copiapó | Calama | Santiago c. |
   |---|---|---|---|---|---|---|---|---|
   | site: Vs30 900 → 800 (CB15 rock → soil) | +7.5 | +1.5 | +1.8 | +3.1 | +5.2 | +7.4 | +17.6 | +13.3 |
   | discretisation | +0.2 | +0.3 | 0.0 | +0.4 | −0.1 | −0.4 | +0.4 | +0.5 |
   | scaling Leonard → Strasser | +7.0 | +8.1 | +7.5 | +7.1 | +6.3 | +5.3 | +5.2 | +5.8 |
   | scaling Strasser → Allen–Hayes | +0.1 | −3.0 | −1.3 | −3.5 | −6.7 | −1.3 | −0.7 | −1.1 |
   | their a, b → their method refitted | −12.2 | −13.7 | −13.3 | −12.6 | −32.5 | −11.6 | −13.1 | −11.3 |
   | catalogue, theirs → ours | −15.0 | −0.9 | −0.4 | −0.5 | +10.9 | +0.1 | −15.6 | +1.7 |
   | Mmax, theirs → ours | +4.1 | +4.3 | +4.2 | +5.0 | +2.8 | +6.0 | +6.9 | +7.0 |
   | rate method, theirs → ours | +40.3 | +4.6 | +3.7 | +3.2 | +35.4 | +1.3 | +38.7 | −2.0 |
   | geometry: their faults → our surface | +1.6 | +1.7 | +1.2 | +0.5 | −2.4 | +0.4 | +2.5 | +2.6 |
   | zone edges removed | −4.7 | −1.0 | −3.6 | −0.1 | +11.5 | +5.5 | +6.0 | +2.7 |
   | our tree | +2.0 | +2.2 | +2.1 | +2.2 | +2.2 | +3.0 | +4.0 | +3.8 |
   | port → our interface (csn_exact) | +24.3 | +2.5 | +0.4 | +3.5 | +20.8 | +15.4 | +51.5 | +23.4 |

   - Forward and reverse differ by more than 3 points only for Strasser → Allen–Hayes (6 of the 8 sites; reverse −2.6 to −8.8) and for the zone edges (5 of 8). Full rows: `waterfall.csv`, measure `interface`.
   - The site step is CB15's own rule: CB15 +101 %, Montalva 2017 +3 %, Youngs 1997 −0 to −8 %, Idini and Zhao 0.
   - The MFD rows are only as good as the reproduction row above them. That row is −12 % even in zone 1 and −32 % at Concepción.
4. **Ground-motion branches for Fig. 4**, on our final sources as `haz-22`'s run.yaml names them (if-12, is-09):
   - `tree_if` (7 models) and `tree_is` (5 models), plus `is_from50` (is-09's `crop_from50` under both sets). `haz-22`'s row of that name runs only `proposed`, so it can't give the `csn_exact` case.
   - csn-02's `tree_if` and `tree_is` equal `haz-22`'s own (largest relative difference 3.5e-6 and 3.0e-5). `haz-22` also keeps its branch curves.
5. **`waterfall.py` and `figs.py`** write `waterfall.csv`, `gmm_branches.csv` and Figs. 1–4. Tested on `haz-18` (`test_haz18/`; test output, numbers not reported).
   - Closures on the test: start and end exact; the ladder end against haz-18's interface not exact (if-10 against if-12). On `haz-22` it is the same job.
   - Figures are drawn only when all three closures hold at the eight sites, capped values aside.
- **OpenQuake:** 7 local jobs, one at a time, 8 workers (OQ_NUM_CORES in the run folder's queue). 1035 s in all (calcs 803–809, datastores in `~/oqdata`), against my estimate of about 35 min (`phaseA.log`).
  - The other session's `trials/joint_check` job (calc 802) finished before my queue started.
  - The chain had no local step while my jobs ran.

### Outputs (run ids, paths)
- `runs/compare/csn-02/`: `run.yaml`, `phaseA.log`, `queue_local.log`; `jobs.py`, `rebuild.py`, `waterfall.py`, `figs.py`; `jobs/` (port_if 803, port_cr 804, is_from50 805, tree_is 806, lad_o 807, tree_if 808, lad_t 809); `sources/` (ladder variants).
- `tables/rebuild.csv`, `rebuild_choices.csv`, `rebuild_events.csv`, `csn_tables_A.csv`, `frames.csv`.
- `test_haz18/tables/waterfall.csv`, `gmm_branches.csv`; `test_haz18/figs/fig1_interface`, `fig2_inslab`, `fig3_bridge`, `fig4_gmm` (png, pdf). Test only.

### Figures to look at
- Layout only, test values: `runs/compare/csn-02/test_haz18/figs/fig1_interface.png`, `fig2_inslab.png`, `fig3_bridge.png`, `fig4_gmm.png`. The 13 Dec mock-ups are not in the repo; I followed the brief's text.
- Fig. 4 already holds the final branches (csn-02 jobs = haz-22's), but it is drawn from the test run's folder.

### Decisions with Pablo
- The inland reading (13 Dec). Pablo: "So can we say it's the intermediate inslab hazard that we can see in Calama and Santiago? Then that's mainly because of the ground motion selections then?" Yes, with the cautions of the half page; then "add this to the report and the half page".
- Q2, the CSN's three undistributed crustal background zones (13 Dec): "no nos preocupamos tanto por eso, porque comparativamente es el inslab [written "inslav"] que pega mucho más que la sismicidad [written "simplicidad"] distribuida de la corteza. Las fallas son las que pueden hacer cosas corticales, pero podemos asumir que las otras no hacen nada, si es necesario." The difference stays "CSN in-slab (by difference)"; the three zones are taken to add nothing, said in the Fig. 2 caption.
- Q1, CB15's site class (13 Dec): "that's shown at the end on the site comparison. But it's still not very useful because we don't use Contreras and Boroschek [written "Borshek"]. That could only explain that they are overly confident in their or giving too low values, but it's okay." Kept as drawn: its own step, with the ground-motion models.
- A preview, and every step shown (13 Dec): "I just want now to have an outline of how the cascade plot would look"; "are we going to see it step by step of the source model, etc.?" `waterfall.py haz-22` writes `preview_haz22/` while `haz-22` has no site tables (its four tree jobs are final and fetched; only the end closure against `haz-22`'s own table waits). New figure `cascade_steps.png`: every step per site, PGA 475 yr, from the CSN's value to ours; now drawn with the four.
- Q3, the MFD rows of Fig. 1 (13 Dec): "suena bien": the reproduction, catalogue, Mmax and rate-method rows stay apart, the split said to be approximate in zones 2–3 in the caption.

### Defaults taken
- Catalogue `cat-41`, not `cat-35`: `haz-22` → if-12 → stats-23 → cat-41 (the final chain's rebuild; DECISIONS D-CAT-01, 13 Dec).
- Port under `csn_exact`, CB15 as rock at Vs30 900; csn-01's four-model set read out of the same job for step 3.
- Port without SA(3.0): CB15 is not defined beyond 2 s.
- Every job on `haz-22`'s levels (0.001–10 g, 45), not csn-01's (0.001–6).
- Port without a minimum magnitude (csn-01). Ladder and ours at Mw ≥ 5.5 (haz-22), so the "site" step also holds Mw 5 → 5.5.
- Scaling as in bridge.py, now ending at Allen–Hayes: Leonard → Strasser → Allen–Hayes on their faults (forward); Allen–Hayes → Strasser → Leonard on our margin (reverse). Fig. 1 merges the two into one row.
- MFD split order: reproduction → catalogue → Mmax → rate method. "Our Mmax" on their three faults is 9.75, the top of our margin's last bin.
- Rebuild readings:
  - Weichert bins 0.2 wide above Mw 5.0, the spacing of their Fig. 33;
  - zone 1 Mw ≥ 8 complete from 1780, the panel's edge, which holds the 1784 event (the 3 Dec trial read 1785);
  - zone 2 Mw 5 from 1972 and zone 3 Mw 5 from 1980, as read on 3 Dec, within a year of my reading.
- Step-3 factor for version "factor": the geometric mean of the three sites, per IMT and return period.
- Their in-slab near the published value takes the shape of our in-slab below 50 km (`csn_exact`), scaled so the port plus it reaches the published value exactly (closure 2 exact by construction).
- Where step 4 is not resolvable, their in-slab is zero in the cascade. The port's excess over the published value is a light-grey step, "port above published (n.r.)".
- Crust is one step: their port (Arteta, Vs30 900) → our tree under `proposed`. The ground-motion steps cover interface and in-slab only.
- Shapley values over seven players: port error, interface, in-slab below 50 km, in-slab above 50 km, crust, GMMs interface, GMMs in-slab. A GMM player acts only on a family that is already ours. Reverse order and "each first" cover the last five.
- Sites south of Valdivia are kept and flagged in column `outside`. `shares.csv` is not written: amendment 3 replaced the outputs.
- Figures:
  - footnotes at the bottom stand for the amendment's "note";
  - colours saturate at ± 60 %;
  - Figs. 2–3 use version "factor";
  - Fig. 3 draws the site step with the GMMs and the reproduction step with the port error (light grey).

### Questions for Pablo
1. (Answered, see Decisions.) **CB15 at our Vs30 800 is soil.** It doubles CB15's motion against the CSN's rock at 900, which makes the first interface step +1.5 to +18 % (PGA 475 yr; +18 % at Calama, +13 % at Santiago). It is a ground-motion effect, not a source one. **Recommendation:** keep it as its own step and draw it with the ground-motion models in Fig. 3 (as now), naming it in the caption. The alternative, running CB15 at 900 inside our set, departs from `haz-22`'s `csn_exact`.
2. (Answered, see Decisions.) **At Copiapó, Calama and Santiago, "their in-slab by difference" also holds their three undistributed crustal background zones.** **Recommendation:** label the row there "in-slab and missing crustal background (by difference)". We have no file to take the background out.
3. (Answered, see Decisions.) **The catalogue and method rows of Fig. 1 sit on a reproduction that misses** (−12 % to −32 % on the interface hazard). **Recommendation:** show the reproduction row beside them as it is (as now), and say in the caption that the split is approximate in zones 2–3. The alternative is to merge the three into one "MFD" row.

### Requests for other sessions
None.

### Learnings (proposed lines)
- CB15 switches to soil below Vs30 900. Against the CSN's rock it doubles at our Vs30 800, and every comparison at 800 carries it (+1.5 to +18 % on the interface at PGA 475 yr).
- With CB15 in, the CSN port (interface + crust) is within ± 2 % of their published total where their in-slab is small. The 10–12 % of csn-01 was that branch.
- The CSN's published PGA at 2 % in 50 yr is capped at 1.4 g (14 607 grid points, Huasco coast and Fray Jorge coast among them).

### Left to do (Phase B)
- When `runs/hazard/haz-22/tables/hazard.csv` exists: `PYTHONPATH=src python runs/compare/csn-02/waterfall.py haz-22` (7 s). Check the three closures, look at the figures, bring the draft half page at the top of this report up to the final numbers (it comes from the preview), and write the report. If not ready by 12:00 Monday, use `haz-18` and say so in the first line.
- If the model changes tonight: rerun only the jobs whose sources changed. if-12 → `lad_o`, `lad_t`, `tree_if`; is-09 → `tree_is`, `is_from50`; the port and the rebuild stay.

### Addendum to Phase A (13 Dec, after Pablo's questions on the preview)
- **Correction.** CB15 is also in the CSN's in-slab set (0.34). Our in-slab under `csn_exact` at Vs30 800 runs it as soil, against the CSN's rock at 900. The step "their in-slab → ours below 50 km" therefore held CB15's soil switch.
  - At Calama the +43 % was +18 % sources and +21 % CB15 (PGA 475 yr); at Santiago centro +19 % was +7 % and +11 %.
  - `waterfall.py` now keeps CB15 as rock in our in-slab until its own step, "site (in-slab): Vs30 900 → 800, CB15 rock → soil" (player `site_is`, drawn with the ground-motion models). CB15's soil term is a constant 10^C5 on its median (0.28 in-slab, PGA), so this needs no new job.
  - Their in-slab curve now takes the shape of ours with CB15 as rock. Fig. 2 has the new row.
- **In-slab depths (Pablo: "does the model know that in Santiago the depth of the hypocenters of an in-slab is 100 kilometers?").** is-09 is smoothed seismicity: 17 890 point sources on 0.1°, each with three hypocentre depths below its own Slab2 top.
  - Santiago centro: Slab2 top 75 km. Model M ≥ 6 hypocentres within 50 km of the city, 10/50/90 %: 70/88/102 km. Catalogue in-slab Mw ≥ 4.5 (cat-41): 74/94/109 km. Within 100 km: 61/92/112 against 74/99/115.
  - Calama: Slab2 top 80 km; model 90/106/117 km, catalogue 92/108/122 km.
  - The model sits about 5 km shallower than the catalogue at Santiago and matches at Calama.
  - Calama's in-slab is four times as active as Santiago's: model N(≥ 6) within 100 km 0.20 against 0.05 per year.
- **The CSN's in-slab (bravo_2026 §8.2, pp. 125–126; Fig. 74, p. 129; their files not distributed, so the text only).**
  - Point sources spread through a 40 km band whose top is the Slab2 surface between 50 and 160 km, with two planes at 45° and 135° to the slab top (Warren 2014, not read).
  - Each zone's truncated GR (Mw 5 to the zone's Mmax, Table 16) is spread over the points twice, at 0.5 each: uniformly, and in proportion to nearby catalogue hypocentres.
  - Nothing above 50 km slab depth.
- **Rates, for the record, not a finding yet.** Over their depth range (slab top 50–160 km), our in-slab below 50 km has 0.56–0.66 × their Table 16 N(≥ 6) in zones 5–7, and 0.40–0.61 × N(≥ 7).
  - Near the cities their 50/50 spreading would give about 0.24 (Calama) and 0.07 (Santiago) M ≥ 6 per year within 100 km, against ours 0.20 and 0.05. This uses my estimate of their zone area from our cells.
  - Yet with both under their models and CB15 as rock, ours gives +18 % (Calama) and +7 % (Santiago). Their in-slab by difference therefore carries less hazard than their own zone rates suggest with our geometry. Without their source files I can't say whether depth, planes, rupture sizes or the zone shapes make the difference.
- Preview redrawn: `runs/compare/csn-02/preview_haz22/` (tables, the four figures, `cascade_steps`, `site_*.png`). The test on haz-18 reruns with the change.
- **In-slab Mmax** (Pablo: "their maximum magnitude on the inslab. That's another factor"). We have theirs from the report:
  - Theirs: zone 4 (15–18° S) 8.3, zone 5 (18–25° S, Calama) 8.3, zone 6 (25–31° S, Copiapó) 7.4, zone 7 (31–38° S, Santiago) 8.3, on truncated GR (Tables 14–16, pp. 53–56).
  - Ours (is-09, one value along the margin, D-STA-10): intermediate in-slab 8.2 with the taper's corner at 8.04; shallow in-slab 7.9 (corner 7.74); Jujuy nest 7.4.
  - So at Calama and Santiago their Mmax is the higher one and cannot explain ours being higher there. In zone 6 ours is 0.8 above theirs, which pushes ours up (Copiapó, the inland of Huasco and La Serena; CSN_COMPARISON §4).
  - Its share of the hazard is not measured: no job swaps the in-slab Mmax.
- **Figures as a cascade** (Pablo, 13 Dec: "I would like the plots to be an actual cascade… vertical… so it falls from the top CSN to ours… color the striped bars of the GMM inslab and GMM interface by their respective color, but keep it striped").
  - `cascade_steps.png` (eight sites) and `site_<name>.png` (one per site) now fall from the CSN's value at the top to ours at the bottom, one row per step.
  - The Vs30 and ground-motion steps are striped in their family's colour (interface blue, in-slab red); Fig. 3 uses the same colours.
  - `figs.draw` writes them with the four figures.
- **In-slab models and hypocentre depth** (Pablo, 13 Dec: in-slab ground motion scales up with depth; captured by Parker and Zhao, not by the CSN's models?). Read from the OpenQuake implementations; the papers were not read in this session.
  - Every one of the five has a depth term (PGA, ln per km):
    - Parker 2020: +0.031 to 67 km, then flat;
    - Zhao 2016: +0.018 on the top-of-rupture depth, to 100 km;
    - Montalva 2017: +0.006 to 120 km;
    - Youngs 1997: +0.006, no cap;
    - CB15: C3 in log10 units (0.0007 for Mw ≥ 6.5, 0.0030 below).
  - Medians from 60 to 100 km depth, 30 km from the epicentre, Vs30 800, rupture distance taken as hypocentral:
    - Zhao × 0.92–0.98 (its term offsets the longer distance);
    - Parker × 0.52–0.59, like CB15 × 0.55–0.58 and Montalva × 0.46–0.51;
    - Youngs × 0.68–0.79, but at about half the others everywhere.
  - At Santiago and Calama depths, the depth effect in our set comes from Zhao, not Parker.
  - Total sigma at PGA: CB15 0.53, Zhao 0.74, Parker 0.79, Youngs 0.80, Montalva 0.84.
  - Figure: `runs/compare/csn-02/preview_haz22/figs/gmm_depth.png`.
- **Why Parker 2020 is so high at Calama** (Pablo, 13 Dec). Two local jobs (calc 810 Calama, 811 Santiago centro; `disagg.py`, `tables/disagg_inslab.csv`). is-09's reference in-slab is disaggregated by Mw, rupture distance and ε, each of the five models apart, at our in-slab 475-yr level (Calama 0.92 g, Santiago 0.56 g).
  - Reading note: OpenQuake stores the realizations in the order of `best_rlzs`.
  - **Hotspot:** our in-slab Mw ≥ 6 within 50 km of Calama is 0.068 per year (0.005–0.023 at Arica, Antofagasta, Copiapó, Ovalle, Santiago, Talca); within 100 km 0.20 (0.03–0.09). The catalogue has 12 in-slab Mw ≥ 6 since 1964 within 100 km (2–5 elsewhere).
  - **Seismogenic layer at Calama** (is-09 cell 68.9° W 22.5° S; src/psha9/stats/depth.py):
    - top (upperSeismoDepth) 80.5 km, the Slab2 top;
    - bottom (lowerSeismoDepth) 117.4 km = top + 0.439 × the slab thickness (84.1 km); 0.439 is the 95th percentile of in-slab hypocentres below the slab top, as a fraction of the thickness;
    - hypocentres 90.3 km (0.295), 98.6 (0.477), 109.2 (0.228);
    - planes dip 65° (0.84) or 80° (0.16), Strasser intraslab, aspect 1;
    - within 30 km of the city: top 72–86 km, bottom 109–123 km.
  - **The planes OpenQuake builds there (dip 65°):** Mw 6.5 is 17 km tall around its hypocentre (top 82–100 km); Mw 7.0, 29 km (top 80–89). From Mw 7.5 a plane fills the whole layer, 80.5–117.4 km, whatever its hypocentre. Its closest point to Calama is then about 81 km away, against 99 km to the hypocentre. Nothing rises above the slab top.
  - **Rate of exceeding 0.92 g at Calama (per 10⁴ yr):** Parker 25, Zhao 17, CB15 8.6, Montalva 3.9, Youngs 0.9. It comes from Mw 6.5–8.5 (mean 7.0–7.6), in the upper tail (mean ε 1.7–2.5).
    - Parker's excess over Zhao sits at rupture distances of 60–90 km (9.2 against 4.9), × 1.4 at 90–110 km, × 1.25 at 110–130 km. That bin is mostly the Mw 7–8 planes under the city, whose closest point is the slab top at about 81 km.
    - Corrected 13 Dec: two earlier lines here were wrong. One said "the larger ruptures whose top reaches up toward the city"; the other offered "events west of the city" as an alternative.
  - **Scenario with that geometry** (site over the cell; hypocentre 98.6 km, rupture top and rupture distance from OpenQuake), median PGA g / P of exceeding 0.92 g:

    | model | Mw 7.0 | Mw 7.5 | Mw 8.0 |
    |---|---|---|---|
    | Parker | 0.36 / 11 % | 0.59 / 29 % | 0.74 / 39 % |
    | CB15 (soil) | 0.34 / 3 % | 0.56 / 17 % | 0.67 / 27 % |
    | Zhao | 0.32 / 7 % | 0.44 / 16 % | 0.54 / 24 % |
    | Montalva | 0.21 / 4 % | 0.23 / 5 % | 0.24 / 6 % |
    | Youngs | 0.14 / 0.4 % | 0.20 / 1.3 % | 0.26 / 2.4 % |

    Total σ: Parker 0.79, Zhao 0.74, CB15 0.53, Montalva 0.84, Youngs 0.77.
  - **Corrected 13 Dec:** an earlier scenario placed the site 20 km from the epicentre, took the rupture distance as the hypocentral one (107 km) and Zhao's rupture top 10 km above the hypocentre. It concluded that Parker's median "isn't unusually high" at Calama. With OpenQuake's planes that is wrong:
    - Parker has the highest median of the five for Mw 7–8 under Calama, 1.1–1.4 × Zhao's and close to CB15's;
    - CB15 reaches 0.92 g less often for its narrower σ;
    - Montalva saturates (0.21–0.24 g from Mw 7 to 8), and Youngs is low.
  - Consistent with the code, not tested further: Zhao's depth term reads the rupture top (80.5 km for Mw ≥ 7.5), Parker's the hypocentre (its term full below 67 km). Magnitude scaling has not been separated from it.
  - **Depth term and magnitude scaling separated** (Pablo: "separate the depth term from the magnitude scaling"). Each model is evaluated at the Mw 7.5 plane under Calama (hypocentre 98.6 km, plane top 80.5 km, rupture distance 80.8 km), changing one input at a time. PGA, Vs30 800.

    | model | median Mw 7.5 | magnitude, Mw 7 → 8, geometry fixed | depth input 60 km → Calama's, distance fixed |
    |---|---|---|---|
    | Parker 2020 | 0.59 g | × 1.96 (break 7.25 for SA_S) | × 1.25 (term full below 67 km) |
    | Zhao 2016 | 0.44 g | × 1.72 (break 7.1) | × 1.43 (reads the plane top, 80.5 km) |
    | CB15 (soil) | 0.56 g | × 1.89 | × 1.06 |
    | Montalva 2017 | 0.23 g | × 1.15 (θ5 −0.33 above its break) | × 1.24 |
    | Youngs 1997 | 0.20 g | × 1.80 | × 1.26 |

  - **Parker against Zhao, × 1.33 at Mw 7.5:**
    - It is the depth Zhao reads. Its term reads the top of the plane, which from Mw 7.5 sits at the slab top (80.5 km), 18 km above the hypocentre. Given the hypocentre instead, Zhao is 0.61 g and Parker / Zhao is 0.97.
    - Parker is unchanged if it reads the plane top: its term is already full below 67 km.
    - Magnitude adds a little: with Zhao reading the hypocentre, Parker / Zhao goes from 0.88 at Mw 7.0 to 1.00 at Mw 8.0, Parker being the steeper of the two (× 1.96 against × 1.72 per unit).
  - **The CSN set against ours** (Pablo: "the main reason its that youngs and montalva are too low for Mw 7–8 below the city"): confirmed.
    - Montalva barely grows with magnitude there (× 1.15 from Mw 7 to 8): its term falls above its break.
    - Youngs scales like the others (× 1.80) but sits at about a third of Parker's level.
    - Their depth terms (× 1.24, × 1.26) are like Parker's, so depth is not why they are low.
    - CB15 is close to Parker at our Vs30 800, as soil; the CSN ran it as rock (÷ 1.9).
  - Figure: `runs/compare/csn-02/preview_haz22/figs/gmm_calama_split.png`. Left: magnitude alone. Right: depth term alone, with markers at the depth each model reads under Calama. The open diamond (Zhao reading the hypocentre) is drawn 2.5 km right of the line so it doesn't hide Parker's marker.
  - **What each model reads** (OpenQuake inputs):
    - Parker: depth from the hypocentre, distance to the plane (rupture distance);
    - Zhao: depth from the plane top, distance to the plane;
    - Youngs: depth from the hypocentre, distance to the plane;
    - CB15: depth from the hypocentre, distance to the plane from Mw 6 (hypocentral below);
    - Montalva: the hypocentre only, depth and distance; it never sees the plane.
  - Under Calama at Mw 7.5, Montalva's distance is 98.7 km instead of the plane's 81 km. Given 81 km it would be 0.34 g instead of 0.23 g (× 1.50). So Montalva is low for two reasons: its flat magnitude term and its hypocentral distance.
  - **The same at Santiago centro** (`gmm_split.py`; figures `preview_haz22/figs/gmm_calama_split.png` and `gmm_santiago_split.png`, Montalva also drawn at the plane's distance):
    - Santiago's cell (70.7° W, 33.4° S): layer 73.6–105.1 km, hypocentres 78.4 km (0.73), 86.3 (0.25), 99.9 (0.02).
    - Mw 7.5 plane: top 73.6 km, rupture distance 74 km, hypocentral distance 79 km.
    - Medians at Mw 7 / 7.5 / 8 (g), with the magnitude scaling from Mw 7 to 8:

      | model | Mw 7 / 7.5 / 8 | × from Mw 7 to 8 |
      |---|---|---|
      | Parker | 0.45 / 0.68 / 0.87 | × 1.93 |
      | Zhao | 0.33 / 0.45 / 0.56 | × 1.72 |
      | CB15 (soil) | 0.40 / 0.61 / 0.71 | |
      | Montalva | 0.31 / 0.32 / 0.34 | × 1.08 |
      | Montalva at the plane's distance | 0.35 / 0.37 / 0.38 | |
      | Youngs | 0.14 / 0.19 / 0.25 | × 1.75 |

    - Calama with the same geometry: Montalva at the plane's distance 0.33 / 0.34 / 0.36 against 0.21 / 0.23 / 0.24.
  - **The pattern holds for the CSN set:** Montalva flat with magnitude (× 1.08–1.15 from Mw 7 to 8), Youngs a third or less of Parker, CB15 near Parker as soil.
    - Montalva's hypocentral distance costs × 1.50 at Calama, where the hypocentre is 18 km below the plane top, and × 1.13 at Santiago, where it is 5 km below.
  - **Parker against Zhao, refined:** × 1.33 at Calama, × 1.50 at Santiago.
    - With both reading 100 km, where both depth terms are full, Parker / Zhao is 0.94 at Calama and 0.95 at Santiago. The gap is the shape of the depth term: Parker's is full from 67 km, Zhao's grows to 100 km.
    - Under both cities Zhao reads depths well above 100 km: the plane top, 80.5 km at Calama and 73.6 km at Santiago. Reading the hypocentre instead closes the gap at Calama (0.97), where the hypocentre is 98.6 km, but not at Santiago (1.38), where it is 78.4 km.
    - This supersedes the line above that put the Calama gap on "the depth Zhao reads" alone.
- **How the CSN spreads its in-slab rates** (Pablo, 13 Dec: area source or smoothed seismicity, as ours?). bravo_2026 §8.2, pp. 125–126; Figs. 71–72; logic tree Fig. 74, p. 129; zones p. 38; rates Table 16, p. 56. Their files are not distributed, so this is the text only.
  - **Zones:** 4 to 7 (15–18, 18–25, 25–31, 31–38° S), each with its own truncated GR (Mw 5 to the zone's Mmax), fitted by Weichert on the declustered catalogue.
  - **Points:** a band 40 km wide whose top is Slab2 between 50 and 160 km. Planes at 45° and 135° to the slab top ("subhorizontal y subvertical", Warren 2014, not read).
  - **Spatial distribution of each zone's rate**, two branches at 0.5 each:
    - "Uniforme": the zone's rate spread evenly over all its points, an area source;
    - "Suavizado / no uniforme": each point's rate proportional to the concentration of nearby catalogue hypocentres (Fig. 72).
  - **Not stated in the report:** the kernel and bandwidth of the smoothed branch (the crustal background states Frankel 1995 with a 50 km Gaussian, p. 127; the in-slab states none), the point spacing, and how the points spread in depth through the 40 km band.
  - In Fig. 74 the three models (CB15 0.34, Montalva 0.34, Youngs 0.32) are drawn after "Uniforme" only. The simplest reading is that they apply to both branches.
- **Ours (is-09, run.yaml): smoothed seismicity only.** No zones and no uniform branch.
  - Each class's rate (shallow and intermediate in-slab; the Jujuy nest apart) comes from the full catalogue (D-STA-07).
  - It is spread on a 0.1° grid by an adaptive kernel: power 2, the distance to the 7th neighbour (chosen by a 2010 split test), 2.5 km floor, 500 km cap. The kernel runs over the Mw ≥ 5 events of the catalogue declustered by nearest-neighbour (pattern `nn`).
  - Depths per cell from the catalogue below the Slab2 top (three hypocentres; layer from the slab top to top + 0.44 × thickness), including the slab above 50 km.
- **What that means at a cluster.** Their uniform half dilutes a cluster to the zone average; our kernel keeps it. Under Calama, 25 % of our zone-5 rate (slab top 50–160 km) falls within 100 km of the city on 14 % of the zone's area. Their uniform half gives that circle 14 % of their zone rate; their smoothed half would give more, by a kernel the report doesn't state.
- **SA(1.0) and 2475 yr, from the same preview** (ordered cascade, version "factor"; ours / CSN, and the groups):
  - At **SA(1.0) 475 yr** the ratio is lower, × 1.15–1.40 at the eight sites, and the interface leads it:
    - interface sources × 1.16–1.57 and interface models × 1.01–1.19;
    - the in-slab fades inland: models × 1.11 at Calama (× 1.85 at PGA), × 1.04 at Santiago; sources × 0.98–1.14.
  - At **PGA 2475 yr** the picture is that of 475 yr (Calama × 2.66, in-slab models × 1.99). Huasco coast and Fray Jorge coast start from the CSN's capped 1.4 g.
  - The group "port and rebuild error" (× 0.69–0.98) is almost all the refit of their interface rates, which the interface source steps then make up. Read the two together where the refit is large (Concepción).
- **SA(1.0) site cascades** (Pablo, 13 Dec): `preview_haz22/figs/site_<city>_SA10.png` for all eight sites; the four asked for are Huasco coast, Fray Jorge coast, Calama, Santiago centro.

  | site | CSN → ours (SA(1.0) 475 yr) | ratio |
  |---|---|---|
  | Huasco coast | 0.43 → 0.59 g | × 1.38 |
  | Fray Jorge coast | 0.42 → 0.56 g | × 1.35 |
  | Calama | 0.25 → 0.35 g | × 1.40 |
  | Santiago centro | 0.26 → 0.30 g | × 1.15 |

  - **At 1 s the in-slab models no longer raise our hazard; the CSN's set is the higher one.** In-slab alone, ours against CSN (g):
    - Calama 0.30 against 0.34; Santiago 0.17 against 0.20; Huasco coast 0.27 against 0.37; Fray Jorge coast 0.27 against 0.38.
    - The step "in-slab models" is −3 to −8 %. Only CB15's switch to soil adds (+5 to +20 %).
    - Youngs is no longer low (0.23–0.37 g, at or above its set's mean). Montalva is still low inland (0.14 g at Calama, 0.11 at Santiago).
  - What remains at 1 s:
    - interface: Vs30 (CB15) +7 to +11 %, Leonard → Strasser +2 to +7 %, Mmax +4 to +7 %;
    - the shallow slab on the coast (+7 to +10 %);
    - in-slab sources at Calama (+11 %);
    - the refit of their rates is −5 to −12 %, as at PGA.

## Report WATERFALL_01

Final run `haz-22` (not haz-18); all three closures exact at the eight sites (capped published values aside).

### Half page
On haz-22 (final run; tables of 14 Dec 00:02). All three closures exact: start = CSN published; end = haz-22's own total, within 4e-6 at PGA and 2e-6 at SA(1.0); ladder end = haz-22's interface. PGA 475 yr unless said; Vs30 800 against the CSN's 900.

**Ours against the CSN's published value:**

| site | CSN → ours | ratio |
|---|---|---|
| Iquique | 0.53 → 0.94 g | × 1.80 |
| Huasco coast | 0.90 → 1.48 g | × 1.65 |
| Fray Jorge coast | 0.85 → 1.40 g | × 1.65 |
| Valparaíso | 0.69 → 1.12 g | × 1.62 |
| Concepción | 0.57 → 0.88 g | × 1.54 |
| Copiapó | 0.44 → 0.73 g | × 1.68 |
| Calama | 0.38 → 0.94 g | × 2.45 |
| Santiago centro | 0.37 → 0.66 g | × 1.78 |

**The three largest interface factors** (Fig. 1, change of the interface hazard; the refit of their rates is left out as a rebuild error; the catalogue and rate-method rows rest on that refit, approximate in zones 2–3):

| site | 1st | 2nd | 3rd |
|---|---|---|---|
| Iquique | rate method +40 % | ground motion +15 % | catalogue −15 % |
| Huasco coast | ground motion +26 % | scaling +5 % | rate method +5 % |
| Fray Jorge coast | ground motion +25 % | scaling +6 % | Mmax +4 % |
| Valparaíso | ground motion +22 % | Mmax +5 % | scaling +3 % |
| Concepción | rate method +35 % | ground motion +21 % | zone edges +12 % |
| Copiapó | ground motion +16 % | Vs30 (CB15 to soil) +7 % | Mmax +6 % |
| Calama | rate method +39 % | Vs30 (CB15) +18 % | catalogue −16 % |
| Santiago centro | Vs30 (CB15) +13 % | Mmax +7 % | scaling +5 % |

**The two largest in-slab factors** (Fig. 2, change of the total hazard; the row "+ CSN in-slab" is left out, as it is their in-slab, not a difference):

| site | 1st | 2nd |
|---|---|---|
| Iquique | our in-slab above 50 km +9 % | in-slab models +8 % |
| Huasco coast | above 50 km +28 % | CB15 to soil +7 % |
| Fray Jorge coast | above 50 km +44 % | ours below 50 km +7 % (their in-slab n.r.) |
| Valparaíso | above 50 km +24 % | ours below 50 km +8 % |
| Concepción | above 50 km +6 % | CB15 to soil +2 % (their in-slab n.r.) |
| Copiapó | ours below 50 km +8 % | models +8 % |
| Calama | in-slab models +53 % | CB15 to soil +21 % (sources +19 %) |
| Santiago centro | in-slab models +22 % | CB15 to soil +12 % (sources +8 %) |

**By period** (ordered cascade; × factors by group, the Vs30 steps with the ground motion). SA(0.3) is the short period the CSN publishes. haz-22 has no SA(0.3), so ours there is csn-02's own jobs on haz-22's sources (calcs 812–817).

| site | PGA ratio | PGA: interface models | PGA: in-slab models | SA(0.3) ratio | SA(0.3): interface models | SA(0.3): in-slab models | SA(1.0) ratio | SA(1.0): interface models | SA(1.0): in-slab models |
|---|---|---|---|---|---|---|---|---|---|
| Iquique | 1.80 | 1.17 | 1.15 | 1.76 | 1.25 | 1.13 | 1.32 | 1.09 | 1.03 |
| Huasco coast | 1.65 | 1.16 | 1.02 | 1.71 | 1.34 | 1.07 | 1.38 | 1.19 | 1.01 |
| Fray Jorge coast | 1.65 | 1.14 | 0.94 | 1.69 | 1.32 | 1.05 | 1.35 | 1.19 | 0.98 |
| Valparaíso | 1.62 | 1.16 | 1.00 | 1.63 | 1.29 | 1.05 | 1.32 | 1.16 | 1.00 |
| Concepción | 1.54 | 1.24 | 1.00 | 1.61 | 1.36 | 1.01 | 1.28 | 1.16 | 1.00 |
| Copiapó | 1.68 | 1.20 | 1.15 | 1.69 | 1.29 | 1.11 | 1.36 | 1.12 | 1.02 |
| Calama | 2.45 | 1.04 | 1.85 | 2.31 | 1.04 | 1.71 | 1.40 | 1.01 | 1.11 |
| Santiago centro | 1.78 | 1.12 | 1.36 | 1.58 | 1.13 | 1.28 | 1.15 | 1.05 | 1.04 |

- **The in-slab sources on the coast** (Huasco, Fray Jorge, Valparaíso; mostly the slab above 50 km): × 1.34–1.54 at PGA, × 1.14–1.21 at SA(0.3), × 1.06–1.14 at SA(1.0).
- **The in-slab models inland, without CB15's switch to soil** (Calama / Santiago): × 1.53 / 1.22 at PGA, × 1.25 / 1.07 at SA(0.3), × 0.92 / 0.97 at SA(1.0).
  - CB15's switch grows at short periods: + 21 / 12 % at PGA, + 37 / 19 % at SA(0.3), + 20 / 7 % at SA(1.0).
- **So:**
  - at PGA and SA(0.3), inland, the in-slab models lead, part of it CB15's soil switch at our Vs30;
  - at SA(0.3) on the coast the interface models lead (+21 to +24 %);
  - at SA(1.0) the CSN's in-slab set is the higher one, and the interface sources and the Vs30 steps carry the gap.
  - A cross-check from the pipeline's own tables (haz-18 `csn.csv`) shows the same flip with period: our set against the CSN's is × 1.55 at Calama at PGA and × 0.88 at SA(1.0).

**Coast and inland.** On the coast the gap is mostly the shallow slab (above 50 km), which the CSN's model has no room for. Inland, at Calama and Santiago, it is the intermediate-depth in-slab, and mainly its ground-motion models (Pablo, 13 Dec).
- Sources swapped first, under their models with CB15 as rock: in-slab sources × 1.19 at Calama and × 1.08 at Santiago.
- In-slab models, their set as run → ours: × 1.85 and × 1.36; × 1.53 and × 1.22 without CB15's switch to soil at our Vs30.
- Behind that:
  - Montalva flat above Mw 7 (× 1.08–1.15 to Mw 8) and reading the hypocentral distance;
  - Youngs a third or less of Parker;
  - Parker's depth term full from 67 km, Zhao's only at 100 km;
  - CB15 near Parker as soil.
- Calama's in-slab rate, four times Santiago's, puts its 475-yr level in the upper tail (ε 1.7–2.5), where these differences weigh most.
- Two cautions:
  - their in-slab is inferred by difference and exists only under their models, so the split holds in this order, not in an order-free one;
  - CB15's soil switch can be read as the model or as an artefact of our Vs30.

**The shallow slab depends on the order** (Huasco coast / Fray Jorge coast, PGA 475 yr; version "factor").
- The step "+ our in-slab above 50 km" is +28 / +44 % forward, +14 / +16 % reverse, and +23 / +31 % as a Shapley value.
- In forward order the slab above 50 km is added while the in-slab is still evaluated with the CSN's models, and in reverse with ours. On the coast the CSN set, Montalva above all, gives these shallow, close events far more ground motion than Parker and Zhao.
  - Switching the in-slab models alone cuts the step to +14 / +15 %.
  - The rest of the reverse background (our interface models and crust; their in-slab below 50 km instead of ours) moves it a few points.
- Shapley values of the other factors (Huasco / Fray Jorge):
  - interface sources +11.0 / +8.7 %;
  - in-slab below 50 km +10.6 / +11.1 %;
  - interface models +8.1 / +7.6 %;
  - CB15 to soil +1.7 / +1.6 %;
  - port +0.4 / +0.4 %;
  - crust +0.2 / 0.0 %;
  - in-slab models −1.2 / −5.5 %.

**The in-slab sources: area source against smoothed seismicity.**
- The CSN's in-slab (bravo_2026 §8.2, pp. 125–126; Fig. 74, p. 129):
  - zones 4–7, each with its own GR from Mw 5 to its Mmax, on points in a 40 km band below the Slab2 top between 50 and 160 km;
  - each zone's rate spread over its points half "uniforme" (evenly, an area source) and half "suavizado" (by the concentration of nearby hypocentres; kernel not stated).
- Ours: smoothed seismicity only, no zones. An adaptive kernel (7th neighbour) on a 0.1° grid, the slab above 50 km included.
- At a cluster their uniform half dilutes the rate to the zone average. Within 100 km of Calama lie 25 % of our zone-5 in-slab rate and 14 % of the zone's area.
- This likely accounts for part of the +19 % of our in-slab sources at Calama; without their files it can't be measured.

**Each model against its set's mean** (each family alone, our sources, the eight sites; CB15 as soil):
- Interface, ours:
  - Abrahamson–Gülerce at the mean (0.97–1.06);
  - Parker below it on the coast (0.88–0.96) and above it inland (1.08–1.29);
  - Zhao the reverse (1.02–1.13 on the coast, 0.70–0.91 inland).
- Interface, CSN:
  - Montalva highest on the coast (1.39–1.53);
  - Zhao high on the coast (1.24–1.42) and low inland (0.64–0.82);
  - CB15 and Idini lowest on the coast (0.57–0.76), above the mean inland (CB15 1.15–1.37);
  - Youngs low everywhere (0.69–0.81).
- In-slab, ours: Parker above the mean everywhere (1.08–1.23), Zhao below (0.75–0.92).
- In-slab, CSN:
  - Montalva highest on the coast (1.24–1.37) and at the mean inland (0.96–1.06);
  - CB15 at or above the mean (0.94–1.21);
  - Youngs lowest everywhere (0.51–0.77).

### Order effect of the shallow slab (14 Dec, Pablo's question)
From `waterfall.csv`, PGA 475 yr, version "factor"; the counterfactual states from `waterfall.state`. The step "+ our in-slab above 50 km" at Huasco coast / Fray Jorge coast, in each background:

| background | Huasco coast | Fray Jorge coast |
|---|---|---|
| forward: after our in-slab below 50 km, CSN models (CB15 rock) | +28.4 % | +44.1 % |
| the same with our in-slab models | +13.7 % | +15.1 % |
| the same with our interface models and crust too | +9.7 % | +10.5 % |
| reverse: all ours except the in-slab below 50 km (theirs) | +13.9 % | +16.4 % |
| first: all theirs | +33.1 % | +51.6 % |

Shapley values +22.9 / +31.1 %. The in-slab model set is what sizes this step; the half page carries the reading.

### Done
- Phase B: `waterfall.py haz-22` (20 s) wrote the final tables and figures. They are equal to the preview's (largest difference 0), with the end now checked against haz-22's own total.
- SA(0.3) added on Pablo's request (14 Dec): six local jobs at SA(0.3) (calcs 812–817, 22 min of OpenQuake).
- Site cascades at PGA, SA(0.3) and SA(1.0) for the eight sites.
- Pablo's questions of 13 Dec answered and recorded in the Phase A addendum:
  - the CB15 site step in the in-slab;
  - in-slab depths and Mmax;
  - the per-model disaggregation at Calama and Santiago;
  - depth term against magnitude scaling;
  - which depth and distance each model reads;
  - the CSN's in-slab source model.

### Outputs (run ids, paths)
- Tables: `runs/compare/csn-02/tables/waterfall.csv` (every step, site, IMT PGA / SA(0.3) / SA(1.0), 475 and 2475 yr, both in-slab versions, ordered, reverse, each-first and Shapley values, closures) and `gmm_branches.csv`. Also `rebuild.csv`, `rebuild_choices.csv`, `disagg_inslab.csv`.
- Figures (`runs/compare/csn-02/figs/`):
  - `fig1_interface`, `fig2_inslab`, `fig3_bridge`, `fig4_gmm`;
  - `cascade_steps`;
  - `site_<city>` (PGA), `site_<city>_SA03`, `site_<city>_SA10`.
- Further figures in `preview_haz22/figs/`: `gmm_calama_split`, `gmm_santiago_split`, `gmm_depth`.
- Jobs: calcs 803–809 (Phase A), 810–811 (disaggregation), 812–817 (SA(0.3)); haz-22 trees 698, 714, 826, 699.

### Figures to look at
- `figs/cascade_steps.png` and `figs/fig3_bridge.png` (PGA) against the CSN published map; `figs/site_<city>*.png` at the three periods; `fig1_interface.png`, `fig2_inslab.png`, `fig4_gmm.png`.
- The 13 Dec mock-ups are not in the repo; the layout follows the brief and Pablo's requests (vertical cascades, ground motion striped in each family's colour).

### Decisions with Pablo
In the Phase A report above (Decisions and addendum), in his words.

### Defaults taken
- SA(0.3) and not SA(0.2): the CSN publishes SA(0.3), not SA(0.2). haz-22 has SA(0.2) but not SA(0.3), so SA(0.3) runs on csn-02's own jobs with haz-22's sources and settings. The end at SA(0.3) is not checked against a haz-22 table (there is none); csn-02's trees equal haz-22's at PGA and SA(1.0) within 3e-5.
- Fig. 1 to 4 drawn at PGA 475 yr, as the brief. The other periods are in the tables and the site cascades.

### Questions for Pablo
None new.

### Requests for other sessions
None.

### Learnings (proposed lines)
- CB15's soil term grows at short periods (+21 % at PGA, +37 % at SA(0.3) on the Calama total). Any comparison of `csn_exact` at our Vs30 against the CSN's 900 carries it.
- The in-slab model sets rank differently with period: ours higher at PGA and SA(0.3) inland, the CSN's higher at SA(1.0).

### Left to do
- For Tuesday: ask F. Bravo for their declustered, classified interface events per zone (the refit) and their in-slab source files (the uniform half against the cluster at Calama).
