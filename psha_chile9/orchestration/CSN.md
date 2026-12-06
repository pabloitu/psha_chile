# CSN session

## Brief CSN_01 (2 Dec): the CSN hazard model run on our setup

**Goal:** the hazard of the official CSN model (MASCSN26) at our sites and on our grid, with our site condition, next to ours. Pablo wants it at hand as a benchmark: our grid gives a mean PGA at 475 yr of up to 1.69 g on the coast of 26–31° S (30.63° S, 71.74° W; Copiapó 0.69 g), which he finds very high. One session, end to end. It is a comparison (Q-66): nothing in our model, its runs or its settings changes.

**Read first:**
- `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (Hazard runs, GMMs, D-HAZ-11); `orchestration/HAZ.md`, Report HAZ_02 ("The grid model", the 21 sites, how the jobs and the remote runs work: `src/psha9/hazard/`, `config/hazard.yaml`, `config/hosts.yaml`).
- What we hold of the CSN model: `refs/bravo_2026.pdf` (the MASCSN26 report; not published, do not copy from it into anything public), `data/restricted/` (list it), `config/model.yaml` set `csn` (its ground-motion set, Table 27 p. 105, without Contreras and Boroschek 2015), psha_chile8 `model/faults/mascsn.py`.

**Step 1, find the model's input files, and stop before downloading.** We need the CSN model as OpenQuake input (source model, logic trees, job settings). Look at what is already on disk, then at what the CSN distributes officially (its website and the report's data statement). Report to Pablo: what exists, where, the files and their sizes, the licence or restriction, and the OpenQuake version it was built for. Pablo asked for the download, so on his "go" fetch it from the official source only, into `data/restricted/mascsn26/` with a README (source, date, files, checksums); never into git. If no input files are distributed, stop and give the options (ask the CSN through Pablo; rebuild the sources from the report's tables, with an estimate of the work; or compare with the report's published values only).

**Step 2, their model as they ran it (the check that we run it right):** their sources, their logic trees, their site condition, at the cities the report tabulates or maps. Compare with the report's values and say how close it is. If the engine version differs from ours (3.26.2), say what had to change.

**Step 3, their model on our setup:**
- sites: our 21 sites (`config/hazard.yaml`) and, after the cities are checked, the 0.05° grid of `haz-05`;
- site condition: rock, Vs30 800 m/s, each model's default basin terms (D-HAZ-01); PGA at the grid; PGA, SA(0.2), SA(1.0) at the sites; 475 and 2475 yr; truncation as theirs, and say what it is;
- two cases: (a) their sources with their ground-motion models; (b) their sources with our fitted set (`fit`), read out of one run if their tree allows it. With our `haz-03` and `haz-05` (our sources with `fit` and with their set, already run) this makes the two-by-two table that separates sources from ground-motion models.
Before the long jobs: say how long, start in the background with a log. rs1 and rs28 are free of the grid; check for other jobs first.

**Step 4, the comparison:**
- one table at the 21 sites: PGA 475 and 2475 yr, the four cases, the ratio to ours, and the family shares where their sources allow the split;
- maps of their PGA 475 yr on our grid with the settings of our maps (`src/psha9/hazard/grid.py` as it is), and the ratio map ours / theirs;
- the coast of 26–31° S looked at closely: their interface and in-slab rates of Mw ≥ 7, 8 and 8.5 on that stretch against ours (`runs/interface/if-05/tables/rates.csv`; ours is high there through the moment-constrained model on the segments, D-HAZ-11), and their maximum on the grid and where it is.

**Defaults (list them in the report):** outputs in `runs/compare/csn-01/` with a `run.yaml`; the crustal part of their set is Arteta et al. (2023), flagged out of range for long ruptures (D-GMM-03): report their crustal result with the flag.

**Questions for Pablo:** the "go" of Step 1; anything in Step 2 that does not reproduce their published values.

**Out of scope:** the GEM model (later, same way); any change to our model; paper figures.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/CSN.md`."


## Report CSN_01 (2 Dec)

All four steps are done, and so is the GR comparison Pablo asked for afterwards (section "Their GR values against ours").

### Done
- **Step 1, the input.**
  - **Already on disk:** only their crustal faults (`data/restricted/faults/mascsn26/`, SCC 1 and 0.5), byte-identical to the CSN's files, and the report.
  - **Official source:** the CSN's Descargas page (`owl.csn.uchile.cl/MapaAmenazaSismica/MASCSN26_descargas.html`) offers the results (`MASCSN26.csv`), the report and the catalogue. For the OpenQuake input it names `github.com/frabravo/MASCSN26`, the first author's repository.
  - **Downloaded** (Pablo's go): the repository at commit 73b5a8d (10 files, 10.6 MB) and `MASCSN26.csv` (16.2 MB), into `data/restricted/mascsn26/` with `README.md` and `SHA256SUMS`. Every file matches the repository's hash. `data/` is not in git.
  - **What is distributed:**
    - the interface: three complex faults, 15–25, 25–36 and 36–45° S, truncated GR from Mw 5 (zone values of bravo_2026 Table 16, p. 56), Leonard 2014;
    - the faults at SCC 1 and 0.5;
    - 4 of the 7 background zones: Noroeste, Centro oeste, Sureste, Austral. Every point has b 1.0 and Mmax 7.0 or 7.6 (Austral). The report gives each zone's own b and Mmax 7 (Table 35, p. 122; §8.4, p. 127).
  - **What is not distributed:**
    - all of the in-slab;
    - the faults at SCC 0.75. They are exactly 0.75 × SCC 1, because SCC 0.5 is exactly half of SCC 1 in every bin;
    - the background zones Noreste, Central and Centro este, which cover the Andes east of about 70.9° W, Santiago included;
    - the logic-tree and job files and the engine version.
  - **Licence:** none stated anywhere.
  - **In-slab** (Pablo, 2 Dec): "Use the csv. But still run the existing sources, specially subduction to check how far away are their results."
- **Step 2, their model as they ran it.**
  - **Setup:**
    - what they distributed, at the 21 sites, on rock at Vs30 900 m/s (bravo_2026 p. 2), with their GMMs;
    - their GMM tree without Contreras & Boroschek (2015), which is not in OpenQuake: that is our set `csn`, interface 4 models at 0.25 instead of 5 at 0.2, crustal Arteta et al. (2023);
    - set against the nearest point of `MASCSN26.csv` (0.3–3.2 km away).
  - **Engine:** their files ran unchanged on our OpenQuake 3.26.2 (calcs 710 and 711, 69 s and 42 s). Two things changed, both ours:
    - the three fault branches got ids of their own, since the three files share all 130 ids;
    - the SCC 0.75 file was made as 0.75 × SCC 1.
  - **Settings the CSN does not state:** ours (D-GMM-05, D-HAZ-02): truncation 3σ, distances 600 km (interface) and 300 km (crustal), 10 km mesh, 0.1 bins. Their truncation is not given anywhere.
  - **The interface reproduces.** Our run of their interface and crustal over their published total, at the five sites where their interface carries nearly everything (Chañaral, Copiapó, La Serena, Valdivia, Puerto Montt):

    | | PGA | SA(0.3) | SA(1.0) | SA(3.0) |
    |---|---|---|---|---|
    | 475 yr | 1.06–1.12 | 1.05–1.11 | 1.01–1.06 | 0.95–0.98 |
    | 2475 yr | 1.06–1.10 | 1.05–1.10 | 1.03–1.06 | 0.97–0.99 |

    - At SA(3.0) their tree has no Contreras & Boroschek (bravo_2026 p. 131), so it is our `csn` set exactly. There we reproduce their total within 1–5 %; the rest is their in-slab.
    - At the shorter periods our run, without the Contreras & Boroschek branch (weight 0.2), lies 1–12 % above their total. So that model must sit well below the other four at short periods (Contreras & Boroschek 2015: not read).
  - **The crustal part does not reproduce.** In the far south their model is only the faults and the Austral background: no interface or in-slab within reach.

    | ours / theirs | PGA | SA(0.3) | SA(1.0) | SA(3.0) |
    |---|---|---|---|---|
    | Punta Arenas, Puerto Williams | 1.36–1.40 | 1.14–1.17 | 0.67–0.71 | 0.67–0.73 |
    | Pucón, Hornopirén, Puerto Aysén | 0.93–1.17 | 0.78–1.00 | 0.51–0.71 | 0.51–0.74 |

    - This is another spectral shape, not another rate: too high at PGA, too low at 1–3 s.
    - The likely cause is the crustal GMM as they ran it. Figure 74 (p. 129) names "Arteta et al. 2021", Table 27 (p. 105) Arteta et al. (2023). OpenQuake has two 2023 versions: one on Vs30 (ours) and one on H/V site parameters. Their truncation or distances could also play a part. Question 1.
- **Step 3, their sources on our setup** (Vs30 800; PGA, SA(0.2), SA(1.0); 475 and 2475 yr):
  - one job per family with the union of their GMMs and our `fit` set, each set read out by its models (calcs 712 and 713);
  - Vs30 800 against 900 raises their interface PGA by 1–2 %;
  - the grid: 0.05° of `haz-05`, PGA, 4 chunks per family, 8 jobs (calcs 714–721), 1 h 19 min here;
  - grid against the 21-site runs (nearest grid point, 1.4–3.4 km away): interface −2.1 to +2.6 %; crustal −5 to +14 %, largest at Pucón, beside the Liquiñe–Ofqui faults, as in `haz-05`.

### The comparison at the 21 sites (Step 4)
Totals, mean PGA (g). "ours" is `haz-03`; "CSN published" is `MASCSN26.csv` at Vs30 900, their full tree. The last column is the share of their total that their distributed sources do not carry, at SA(3.0), where our run equals their tree: in-slab, the three missing background zones and, in the south, the crustal mismatch.

| site | ours fit 475 | ours, CSN GMMs 475 | CSN published 475 | ours fit / CSN | ours fit 2475 | CSN published 2475 | ours fit / CSN | not in distributed sources, SA(3.0) 475 |
|---|---|---|---|---|---|---|---|---|
| Arica | 0.54 | 0.50 | 0.41 | 1.31 | 1.00 | 0.71 | 1.40 | 55 % |
| Iquique | 0.86 | 0.79 | 0.53 | 1.64 | 1.56 | 0.99 | 1.58 | 40 % |
| Calama | 0.60 | 0.52 | 0.38 | 1.57 | 1.08 | 0.63 | 1.73 | 78 % |
| Mejillones | 1.15 | 1.13 | 0.63 | 1.83 | 2.14 | 1.29 | 1.66 | 23 % |
| Antofagasta | 1.04 | 0.97 | 0.56 | 1.87 | 1.95 | 1.11 | 1.76 | 23 % |
| Chañaral | 1.01 | 0.95 | 0.62 | 1.63 | 1.87 | 1.18 | 1.59 | 4 % |
| Copiapó | 0.69 | 0.65 | 0.44 | 1.59 | 1.28 | 0.80 | 1.61 | 8 % |
| La Serena | 1.09 | 1.09 | 0.61 | 1.79 | 1.93 | 1.15 | 1.68 | 12 % |
| Los Vilos | 1.14 | 1.12 | 0.67 | 1.71 | 2.04 | 1.27 | 1.61 | 19 % |
| Valparaíso | 1.16 | 1.16 | 0.69 | 1.68 | 2.10 | 1.34 | 1.57 | 18 % |
| Santiago centro | 0.51 | 0.49 | 0.37 | 1.39 | 0.93 | 0.64 | 1.47 | 45 % |
| Santiago Peñalolén | 0.49 | 0.46 | 0.36 | 1.36 | 0.91 | 0.64 | 1.41 | 56 % |
| Talca | 0.57 | 0.65 | 0.40 | 1.41 | 1.06 | 0.71 | 1.50 | 33 % |
| Concepción | 0.93 | 1.03 | 0.57 | 1.62 | 1.76 | 1.16 | 1.52 | 14 % |
| Pucón | 0.33 | 0.65* | 0.38 | 0.87 | 0.61 | 0.68 | 0.90 | 61 % |
| Valdivia | 0.59 | 0.85* | 0.48 | 1.22 | 1.18 | 0.96 | 1.22 | 4 % |
| Puerto Montt | 0.41 | 0.60* | 0.35 | 1.19 | 0.83 | 0.69 | 1.21 | 6 % |
| Hornopirén | 0.44 | 0.51* | 0.53 | 0.83 | 0.85 | 1.05 | 0.81 | 77 %† |
| Puerto Aysén | 0.37 | 0.41* | 0.38 | 0.97 | 0.70 | 0.80 | 0.88 | 77 %† |
| Punta Arenas | 0.05 | 0.63* | 0.06 | 0.87 | 0.10 | 0.12 | 0.87 | 51 %† |
| Puerto Williams | 0.10 | 0.63* | 0.09 | 1.12 | 0.18 | 0.18 | 0.96 | 53 %† |

\* crustal Arteta et al. (2023), out of range for long ruptures (D-GMM-03). † the crustal part not reproduced (Step 2), not missing sources.

- **Ours over theirs:** 1.3–1.9 × their published total from Arica to Concepción at 475 yr (1.4–1.8 at 2475 yr), 1.2 at Valdivia and Puerto Montt, 0.8–1.1 farther south.
- **Their shares at PGA** cannot be split cleanly: their interface alone, without the Contreras & Boroschek branch, exceeds their total at most coastal sites (`tables/theirs.csv`, columns `*_share`).

**The interface two-by-two** (mean PGA, g, Vs30 800; our sources `haz-03`; their sources this run; the same GMMs in each pair):

| site | 475: ours, fit | theirs, fit | ours / theirs | ours, CSN | theirs, CSN | ours / theirs | 2475: ours, fit | theirs, fit | ours / theirs |
|---|---|---|---|---|---|---|---|---|---|
| Arica | 0.40 | 0.32 | 1.23 | 0.39 | 0.32 | 1.21 | 0.80 | 0.68 | 1.19 |
| Iquique | 0.68 | 0.54 | 1.25 | 0.63 | 0.51 | 1.24 | 1.34 | 1.11 | 1.20 |
| Calama | 0.23 | 0.17 | 1.33 | 0.24 | 0.18 | 1.32 | 0.45 | 0.35 | 1.29 |
| Mejillones | 0.99 | 0.76 | 1.31 | 0.89 | 0.69 | 1.29 | 1.95 | 1.56 | 1.25 |
| Antofagasta | 0.97 | 0.67 | 1.44 | 0.87 | 0.62 | 1.41 | 1.86 | 1.37 | 1.36 |
| Chañaral | 0.92 | 0.75 | 1.22 | 0.83 | 0.70 | 1.19 | 1.77 | 1.45 | 1.22 |
| Copiapó | 0.62 | 0.49 | 1.28 | 0.58 | 0.47 | 1.24 | 1.20 | 0.95 | 1.27 |
| La Serena | 0.83 | 0.71 | 1.17 | 0.75 | 0.66 | 1.14 | 1.57 | 1.38 | 1.14 |
| Los Vilos | 0.97 | 0.78 | 1.24 | 0.88 | 0.72 | 1.22 | 1.81 | 1.52 | 1.20 |
| Valparaíso | 0.96 | 0.83 | 1.17 | 0.88 | 0.76 | 1.16 | 1.85 | 1.61 | 1.15 |
| Santiago centro | 0.37 | 0.30 | 1.24 | 0.36 | 0.30 | 1.22 | 0.72 | 0.58 | 1.24 |
| Santiago Peñalolén | 0.31 | 0.25 | 1.24 | 0.32 | 0.26 | 1.22 | 0.61 | 0.49 | 1.23 |
| Talca | 0.49 | 0.37 | 1.35 | 0.47 | 0.36 | 1.31 | 0.96 | 0.70 | 1.37 |
| Concepción | 0.88 | 0.69 | 1.28 | 0.81 | 0.64 | 1.27 | 1.71 | 1.43 | 1.20 |
| Pucón | 0.19 | 0.20 | 0.97 | 0.21 | 0.21 | 0.98 | 0.39 | 0.40 | 0.97 |
| Valdivia | 0.56 | 0.57 | 0.98 | 0.53 | 0.53 | 0.99 | 1.15 | 1.18 | 0.98 |
| Puerto Montt | 0.38 | 0.39 | 0.98 | 0.37 | 0.38 | 0.98 | 0.79 | 0.81 | 0.98 |
| Hornopirén | 0.23 | 0.24 | 0.95 | 0.23 | 0.25 | 0.95 | 0.47 | 0.48 | 0.96 |
| Puerto Aysén | 0.11 | 0.10 | 1.10 | 0.12 | 0.11 | 1.09 | 0.23 | 0.22 | 1.03 |

- **Sources against GMMs:**
  - with the same GMMs, our interface sources give 1.14–1.44 × theirs from Arica to Concepción, and 0.95–0.98 × theirs from Pucón to Hornopirén;
  - with the same sources, the GMM set (fit against CSN) moves the interface by 0.89–1.11 in both models.
  
  The interface difference is the sources.
- **Ours fit over their published total**, for example at Mejillones (1.83):
  - interface sources × 1.31;
  - our fitted GMMs over their set × 1.11;
  - their Contreras & Boroschek branch, about × 1.1 (Step 2);
  - the rest is our in-slab and crustal, which carry more than theirs.

**The grid, their published values** (`MASCSN26.csv` linear onto our 0.05° grid; `tables/grid.csv`):
- **Their maximum on our grid:** 0.95 g at 43.58° S, 74.84° W (Isla Guafo). On their own grid, which reaches out to sea, it is 1.19 g at 29.36° S, 72.26° W, offshore.
- **On 26–31° S:** their maximum is 0.88 g at 28.88° S, 71.54° W. At our maximum (30.63° S, 71.74° W, 1.69 g) they have 0.84 g: × 2.0.
- **Ours (fit) over theirs, PGA 475 yr** (`figs/ratio_475.png`):

  | region | median | 5–95 % | highest |
  |---|---|---|---|
  | north of 38° S | 1.46 | 1.14–1.76 | 2.2 |
  | 26–31° S | 1.48 | 1.13–1.78 | 2.02 |
  | 38–46° S | 1.12 | 0.74–1.45 | |
  | south of 46° S | 1.21 | 0.59–3.6 | |

  South of 46° S ours is up to 15 times theirs west of 72° W between 47 and 51° S, where their published value is low.
- **2475 yr:** their published PGA stops at 1.4 g, the top of their levels, at 454 of our grid sites; there it is a lower bound. Their SA(0.3) stops at 3.5 g.

**The grid, their sources on our setup** (interface and crustal as distributed, no in-slab; Vs30 800; `figs/interface_ratio_475.png`, `figs/csn_sources_475.png`):
- **Our interface over theirs, with the same GMMs (fit), PGA 475 yr**, where theirs is at least 0.02 g:

  | region | median | 5–95 % | highest |
  |---|---|---|---|
  | north of 38° S | 1.27 | 1.16–1.56 | 1.82 (about 24.5° S) |
  | 26–31° S | 1.26 | 1.17–1.38 | 1.42 |
  | 38–46° S | 0.99 | 0.95–1.27 | |

  South of 45° S their interface ends (zone 3); ours goes on to 45.55° S and the Antarctic plane.
- **At our maximum** (30.63° S, 71.74° W; ours 1.69 g in all):
  - interface: ours 1.40 g against theirs 1.06 g with the fit GMMs (× 1.32), and 1.27 against 0.96 g with the CSN GMMs (× 1.32);
  - our in-slab adds 1.13 g there;
  - their published total is 0.84 g.
- **The maximum of their sources on our grid:**
  - 1.12 g with their GMMs (1.28 g with fit), at Isla Guafo (43.58° S, 74.84° W). Their published value there is 0.95 g: the Contreras & Boroschek branch and Vs30 900;
  - on 26–31° S: 1.00 g (fit 1.11 g) at 28.88° S, 71.54° W, the same place as the maximum of their published values on that stretch.

**The coast of 26–32° S: rates per year of Mw ≥ 7, 8, 8.5** (`tables/coast_rates_summary.csv`):
- Bands are our seg4 (26–29.9° S) and seg3 (29.9–32° S) (D-IF-03). Their interface is counted from OpenQuake's own ruptures of their file, by rupture centre.
- Ours: segments from `if-05/tables/rates.csv`; full margin as rates.csv times the share of its ruptures centred in the band.

| band | | CSN | ours, tree | ours seg, moment-constrained | ours seg, seismic | ours margin, seismic | ours margin, moment-constrained |
|---|---|---|---|---|---|---|---|
| 26–29.9° S | Mw ≥ 7 | 0.049 | 0.058 | 0.081 | 0.062 | 0.045 | 0.044 |
| | Mw ≥ 8 | 0.0057 | 0.0097 | 0.021 | 0.0070 | 0.0056 | 0.0057 |
| | Mw ≥ 8.5 | 0.0017 | 0.0031 | 0.0066 | 0.0012 | 0.0023 | 0.0025 |
| 29.9–32° S | Mw ≥ 7 | 0.026 | 0.046 | 0.072 | 0.064 | 0.023 | 0.023 |
| | Mw ≥ 8 | 0.0037 | 0.0068 | 0.016 | 0.0057 | 0.0027 | 0.0028 |
| | Mw ≥ 8.5 | 0.0016 | 0.0008 | 0.0004 | 0.0004 | 0.0011 | 0.0012 |

- **26–29.9° S:**
  - our full-margin branches match theirs at Mw ≥ 8;
  - our tree is 1.7 × theirs at Mw ≥ 8 and 1.8 × at Mw ≥ 8.5;
  - the moment-constrained segment branch alone is 3.6 × and 3.9 × theirs (D-HAZ-11).
- **29.9–32° S** (our maximum site is here):
  - both segment branches are 2.5–2.8 × theirs at Mw ≥ 7: seg3's own rate;
  - the moment-constrained branch is 4.4 × theirs at Mw ≥ 8;
  - at Mw ≥ 8.5 we are lower (seg3 Mmax 8.5).
- **In-slab:**
  - theirs is not distributed. Their zone 6 (about 25–31° S, read by eye on Figure 13, p. 37; Table 16) gives 0.028 per yr of Mw ≥ 7 for the whole zone and none above Mw 7.4;
  - ours (`is-04` tree, point sources in the band) gives 0.026 on 26–29.9° S and 0.015 on 29.9–32° S, with Mw ≥ 8 at 0.0009 and 0.0005.

### Their GR values against ours on 26–32° S (Pablo, 2 Dec: "I'm just worried about the big 1.4g and 1.69g total ... Can you pull the GR values, and compare them against ours?")
- **Their GR:**
  - interface zone 1 (15–25° S): a 4.83, b 0.84, Mw 5–9.3;
  - zone 2 (25–36° S): a 5.57, b 0.92, Mw 5–9.3;
  - zone 3 (36–45° S): a 4.38, b 0.78, Mw 5–9.6;
  - in-slab zone 6 (about 25–31° S): a 5.46, b 0.97, Mw 5–7.4 (bravo_2026 Table 16, p. 56).
- **Ours:**
  - seg4: b 0.86 own (0.92 shared), Mmax 8.7;
  - seg3: b 0.93 own (0.92 shared), Mmax 8.5;
  - tapered GR on the full catalogue (`stats-11`).
- **Rates per year per degree of latitude** (`figs/gr_coast.png`, `tables/gr_coast.csv`; ratios ours / CSN):

  | | Mw ≥ 5 | Mw ≥ 6 | Mw ≥ 7 | Mw ≥ 8 | Mw ≥ 8.5 |
  |---|---|---|---|---|---|
  | interface 26–29.9° S (seg4), CSN | 0.84 | 0.10 | 0.0125 | 0.0015 | 0.00044 |
  | ours, tree | × 1.12 | × 1.13 | × 1.19 | × 1.71 | × 1.86 |
  | ours, segments seismic / segments moment-constrained / full margin | × 1.12 / 1.12 / 1.11 | × 1.19 / 1.29 / 1.01 | × 1.28 / 1.66 / 0.91 | × 1.22 / 3.59 / 1.01 | × 0.67 / 3.84 / 1.47 |
  | interface 29.9–32° S (seg3; our 1.69 g site), CSN | 0.83 | 0.10 | 0.0125 | 0.0018 | 0.00077 |
  | ours, tree | × 1.80 | × 1.75 | × 1.74 | × 1.88 | × 0.52 |
  | ours, segments seismic / segments moment-constrained / full margin | × 2.55 / 2.46 / 1.10 | × 2.54 / 2.46 / 1.01 | × 2.46 / 2.76 / 0.88 | × 1.54 / 4.40 / 0.78 | × 0.27 / 0.24 / 0.78 |
  | in-slab 26–32° S, CSN | 0.68 | 0.070 | 0.0046 | 0 | 0 |
  | ours, tree | × 2.14 | × 1.44 | × 1.49 | (0.00024) | 0 |

  At Mw 5 the moment-constrained segment branch equals the seismic fit; the budget adds above Mw 7.
- **Where the difference is:**
  - **Our full margin is their model:** within 0.8–1.5 at every magnitude on both bands.
  - **seg4:** close to theirs up to Mw 7 (seismic fits × 1.1–1.3). Above Mw 8 our moment-constrained branch is 3.6–3.8 × theirs (D-HAZ-11).
  - **seg3** (the 1.69 g site): our segment fits are 2.5 × theirs from Mw 5 to Mw 7, with the same b (0.93 against 0.92). The difference is the a-value. It carries the interface 1.40 g against 1.06 g with their sources (same GMMs).
  - **In-slab:** ours is 2.1 × theirs at Mw 5 and 1.5 × at Mw 6–7, and reaches Mw 8.2 where theirs stops at 7.4. Besides the GR, 23 % of our in-slab rate on 26–32° S is shallower than 50 km; theirs starts at 50 km.
- **Against the catalogue** (`stats-11/fits.csv`, the record check of D-STA-16):
  - seg3's fit expects 8.7 events of Mw ≥ 7 in the catalogue windows; 3.8 are observed (observed / fitted 0.43). seg4 expects 10.5, observed 6.6 (0.63);
  - the CSN's Mw ≥ 7 rate on those bands is 0.44 and 0.71 of ours: about what our own catalogue shows;
  - at Mw ≥ 8 our seismic fits meet the record (seg3 1.05 expected, 0.99 observed; seg4 1.87, 1.67).

### Outputs (run ids, paths)
- `data/restricted/mascsn26/`: `README.md`, `SHA256SUMS`, `github_73b5a8d/` (the repository), `csn/MASCSN26.csv`.
- `runs/compare/csn-01/`:
  - `run.yaml`;
  - `sources/faults_scc{10,075,05}.xml`;
  - `jobs/`: `theirs_if`, `theirs_cr` (calcs 710, 711), `ours_if`, `ours_cr` (712, 713), `grid_if_c01`–`c04`, `grid_cr_c01`–`c04` (714–721);
  - `tables/`: `theirs.csv` (Step 2), `sites.csv` (Step 3, long), `summary_pga.csv` (the two tables above), `coast_rates.csv`, `coast_rates_summary.csv`, `grid.csv`;
  - `tables/gr_coast.csv` (the MFDs per degree, every branch and the tree mean);
  - `figs/`: `csn_published_475`, `ratio_475`, `interface_ratio_475`, `csn_sources_475`, `gr_coast` (.png, .pdf);
  - `queue_local.log`.

  The datastores stay in `~/oqdata` (local runs, as `hazard.remote` does for `local`).
- Code and settings:
  - `src/psha9/compare/csn.py` (new). It reuses `hazard.jobs` (trees), `hazard.remote` (queue), `hazard.post` (reading by labels) and `hazard.grid` (map constants) unchanged;
  - `config/compare.yaml` (new);
  - `tests/test_compare.py` (2 pass: the fault branches scaled with unique ids; the rupture count by band adds up to the GR rates).

### Figures to look at (paths, and what to compare with)
- `runs/compare/csn-01/figs/csn_published_475.png`: their published PGA 475 yr on our grid, in the layout and scale of `runs/hazard/haz-05/figs/grid/fit_475.png` (theirs at Vs30 900).
- `runs/compare/csn-01/figs/ratio_475.png`: ours (fit) over theirs as published; red where ours is higher.
- `runs/compare/csn-01/figs/interface_ratio_475.png`: our interface over theirs, both with the fit GMMs: the sources alone. Compare with `ratio_475.png`: the interface sources explain about 1.3 of the about 1.5 on the northern coast.
- `runs/compare/csn-01/figs/csn_sources_475.png`: their distributed sources with their GMMs on our grid. Compare with `csn_published_475.png`: no in-slab, three background zones missing, Arteta flag.
- `runs/compare/csn-01/figs/gr_coast.png`: cumulative MFDs per degree of latitude on seg4, seg3 (interface) and 26–32° S (in-slab). CSN black, our tree thick, our branches thin. Our full margin lies on theirs; our seg3 lies 2.5 × above from Mw 5.

### Decisions with Pablo (in his words)
- (2 Dec) Step 1, the download of the repository and `MASCSN26.csv`: "Go".
- (2 Dec) The in-slab, not distributed: "Use the csv. But still run the existing sources, specially subduction to check how far away are their results."
- (2 Dec) On the questions (email to the CSN, note on the `csn` set): "I dont want. I'm just worried about the big 1.4g and 1.69g total. That's it. We shouldnt get such a big difference honestly. Can you pull the GR values, and compare them against ours?" (the GR section above).

### Defaults taken
- Official source of the input: the GitHub repository, because the CSN's Descargas page names it for the input files.
- SCC 0.75 branch: 0.75 × SCC 1 (exact, as SCC 0.5 = 0.5 × SCC 1 in every bin); the three fault branches get ids of their own (`scc10_`, `scc075_`, `scc05_`).
- Their GMM weights without Contreras & Boroschek: equal weights of the rest (set `csn`), as they did at SA(3.0) (p. 131).
- Settings the CSN does not state are ours: truncation 3σ, distances 600 / 300 km, mesh 10 km, bins 0.1, `pointsource_distance` 100 km, levels 0.001–6 g, `strict = false`.
- Idini et al. (2017) site class sI (rock) at Vs30 900 and 800.
- Step 2 compared at the nearest point of their grid (0.3–3.2 km). The grid maps interpolate their values linearly onto ours.
- Their in-slab zone 6 taken as about 25–31° S by eye (Figure 13), its rates given for the whole zone.
- Our full margin's share of a band from the rupture centres of one file (seismic, central (a, b), Strasser scaling).
- Runs on this machine: rs1 and rs28 did not resolve (VPN down), and the jobs are small.
- Ratio maps: the layout of `hazard/grid.py`, diverging colours (red: ours higher), log scale 0.5–2. The interface ratio is drawn where their interface PGA is at least 0.02 g, the bottom of our PGA scale, since their interface ends at 45° S.
- Code as a new stage `compare` (`src/psha9/compare/`, `config/compare.yaml`), as the comparison needs its own run folder.

### Questions for Pablo
- None open. The two I asked (an email to the CSN about their crustal part and the missing files; a note on our `csn` set without Contreras & Boroschek) were declined: "I dont want." The findings stand as stated in Step 2:
  - their crustal part is not reproduced (far south 1.4 × theirs at PGA, 0.7 × at 1–3 s);
  - our `csn` set is about 10 % above their tree at PGA on the coast.

### Requests for other sessions
- None.

### Learnings (proposed lines)
- MASCSN26's OpenQuake input is `github.com/frabravo/MASCSN26`, named by the CSN's Descargas page. It holds the interface, the faults at SCC 1 and 0.5 and 4 of 7 background zones. Not in it: the in-slab, SCC 0.75 (= 0.75 × SCC 1), 3 background zones, logic trees, job file, engine version.
- `MASCSN26.csv` stops at the top of their levels (PGA 2475 yr 1.4 g, SA(0.3) 3.5 g): a lower bound wherever it shows that value.
- Their interface reproduces at SA(3.0), where their GMM tree is our `csn` set; at PGA our `csn` set lies about 10 % above their tree, which also has Contreras & Boroschek (2015).
- A queue started as `cd X && nohup … &` keeps the caller waiting: the backgrounded list holds the caller's output. Use `cd X; nohup … &`.
- Rates on a stretch of a complex fault: count OpenQuake's own ruptures by their centre (`nrml.to_python`, `iter_ruptures`, about 40 s per file). Over the whole fault they add up to the MFD.

### Left to do
- Nothing for this brief.

## Addendum (4 Dec): the largest limitations of CSN_01
Pablo, 4 Dec: "Ya necesito que evalúes todo el trabajo del CCN y el reporte sobre todo y que busques las limitaciones más grandes del trabajo. Por ejemplo ... no creo que esté ni clasificando ni metiendo la amenaza de los intraplacas debajo de la interfaz."

Ranked by how much each changes the conclusions. Includes what HAZ and CAT found after CSN_01 (2–3 Dec).

1. **In-slab below the interface: absent from their model, and given too little weight in this report.**
   - **Their rule** (bravo_2026 p. 28):
     - interface: within ±10 km of Slab2 where Slab2 is shallower than 50 km;
     - intermediate in-slab: within 40 km below Slab2 where Slab2 lies at 50–160 km;
     - crustal: above the Moho, outside that layer.

     An event inside the plate below the interface (Slab2 above 50 km, the event more than 10 km below it) is in none of these classes. So it is in no zone: the declustered catalogue's hypocentres go to the zones by their class (p. 38). Only their hand reclassifications can keep it: Tables A1 and A2, the large historical events and Mw > 5.5 since 2011 by mechanism.
   - **Their sources:** in-slab point sources start where Slab2 reaches 50 km (p. 125), about 50 km inland at 30.6° S, and stop at 38° S (p. 38). Under the coast and offshore they have no in-slab source at all.
   - **Their catalogue under their own rule** (`CAT_MASCSN26.csv`; Slab2 at the epicentre; Moho test left out; before the hand reclassifications):
     - on 26–32° S the events below the interface are as many as their whole in-slab class: 259 against 273 at Mw ≥ 5, 24 against 22 at Mw ≥ 6;
     - on 18–46° S: 587 against 1 326 at Mw ≥ 5;
     - some are interface events placed too deep (their band is ±10 km; ours ±15 km over the depth errors, D-CLS-03). Either way they are in no source.
   - **Ours** (`intraslab_shallow`, D-CLS-07; cat-23):
     - on 26–32° S this class holds 39 % of the in-slab weight at Mw ≥ 5 and 46 % at Mw ≥ 6;
     - it includes La Ligua 1965 (Mw 7.4, 68 km) and 1953 (Mw 7.4, 66 km, 37.1° S); by their stated rule both fall below the interface.
   - **Effect on our hazard** (HAZ, `trials/inslab_coast/`, D-IS-13):
     - our in-slab sources shallower than 50 km are 16 % of the in-slab rate but 18–57 % of the coastal in-slab PGA 475 yr;
     - at Fray Jorge coast, our 1.69 g point, the in-slab falls from 1.13 to 0.48 g without them.
   - **What CSN_01 got wrong:**
     - the report gave this one line ("23 % shallower than 50 km");
     - the chat answer of 2 Dec called the in-slab "a second, smaller part of the gap" and said the 1.69 g "comes mostly from our seg3 rate". That was wrong in weight. At Fray Jorge, the interface pruning takes the total from 1.69 to 1.60 g, and the in-slab from 50 km down takes it on to 1.32 g; seg3 at its record would take the interface from 1.29 to 1.06 g (HAZ). Shallow in-slab and seg3 are of the same order there.
2. **Only their interface was verified; the totals are not like for like.**
   - **Not distributed:** their in-slab, 3 of 7 background zones, the logic tree and the job file.
   - **Step 2** showed that we run their interface right (1–5 % at SA(3.0), five sites). Their crustal does not reproduce and stays unexplained (no email to the CSN, Pablo 2 Dec).
   - **Every total** (1.3–1.9 ×, `ratio_475.png`) sets our model against `MASCSN26.csv`, which differs from our setup in more than the sources:
     - Vs30 900 (1–2 %);
     - Contreras & Boroschek (about × 0.9 on theirs at PGA);
     - settings we cannot see (truncation, distances, mesh);
     - at 2475 yr, a cap at 1.4 g on 454 grid sites, so our 2475-yr ratios there are upper bounds.
   - **The two-by-two** that separates sources from GMMs is complete only for the interface.
3. **The interface was compared as rates, not as hazard factors.**
   - CSN_01 compared GR rates per degree and concluded "our full margin is their model" and "the difference is seg3's a-value".
   - HAZ's factor-by-factor bridge (`trials/interface_bridge/`) splits the ratio of 1.17–1.46 into:
     - the scaling relation, ours over Leonard 2014: +8 to +11 % everywhere;
     - the MFD: +14 to +15 % from Arica to Antofagasta, −6 to −7 % from Taltal south;
     - our tree (segments, moment-constrained rates): +6 to +24 % from Taltal to Constitución;
     - their zone edges: +3 to +26 % (Taltal, Constitución, Concepción);
     - Mmax: +4 to +5 % in the north.
   - CSN_01 saw none of the scaling, zone-edge or Mmax effects.
   - Rates at Mw 5 do not drive the hazard: a slice of Mw 5–7 moves it by 1–4 % (HAZ). seg3's excess that matters lies at Mw 7–8 (7.7 expected, 2.8 observed; HAZ `trials/seg_fits/`).
4. **Catalogue treatment not separated from the model.**
   - **Theirs:** GR on a Knopoff-declustered catalogue (p. 30: 100 km, 130 days) with their magnitudes.
   - **Ours:** the full catalogue, our conversions and class weights.
   - **So the Mw 5 ratios of CSN_01 (seg3 × 2.5, in-slab × 2.1) mix all three with the model:**
     - CAT: the CSN magnitudes lower our interface rates by about 7 %, through the conversions near Mw 5;
     - HAZ: the Illapel sequence is not seg3's cause (without its first year seg3 still expects 2.1 × its record), and our class weights give about a third of each split event to the shallow in-slab under the coast.
   - **Their in-slab** was compared only through Table 16 and zone limits read off Figure 13. The limits hold (p. 38: zones split at 18, 25 and 31° S); the spatial pattern (uniform and smoothed halves) was not compared.
5. **No conclusion on the crustal part or south of 38° S.**
   - Their crustal does not reproduce (1.4 × at PGA, 0.7 × at 1–3 s), Arteta et al. (2023) is flagged (D-GMM-03), and 3 background zones are missing.
   - The southern comparisons (Pucón to Puerto Williams; ratios up to 15 at 47–51° S) carry no conclusion.
6. **Our side has moved since 2 Dec.**
   - CSN_01's "ours" is `haz-03` / `haz-05`, before the interface pruning (D-IF-05, D-IF-14: −2 to −17 % on the interface north of 37° S) and before the in-slab row from 50 km (D-IS-13).
   - Our `csn` GMM set is their tree without Contreras & Boroschek, about 10 % above it at PGA on the coast.
   - CSN_01's ratios describe the model as it was on 2 Dec.
- **Smaller:** our margin's share per band from one scaling file (Strasser); their grid interpolated linearly onto ours; their 1.19 g maximum lies at sea, off our grid.

## Note (5 Dec): do they give a reason for leaving out in-slab events under the interface?
Pablo, 5 Dec: "¿Dan alguna razón de por qué se olvidan de esa sismicidad?"

No. Read: bravo_2026 chapters 2–4, 5.1 and 8, Tables A1–A2; poulos_2019; leyton_2009. Martin (1990) not read (not in `refs/`).

- **bravo_2026:**
  - p. 6–7: the source types are defined by depth. The interface reaches from the trench to about 50 km (citing coupling-depth studies, Tichelaar & Ruff 1993 and others). Intermediate in-slab events are those deeper than 50 km. In-slab events shallower than 50 km are not a category in their text.
  - p. 28: the classification rule is given without a reason for the 50 km limit or for the 10 and 40 km bands. It does not say what happens to an event below the interface band.
  - p. 37–38: the zones are taken from Martin (1990), as used later by Leyton et al. (2009) and Poulos et al. (2019). No other argument is given.
  - p. 48–49 (in-slab zones) discusses only that historical in-slab events are hard to identify. Their limitations section (p. 65) covers only faults.
  - Tables A1–A2 (p. 139–141) reclassify large events and Mw ≥ 5.5 since 2011 by mechanism. The text does not say which zone takes an in-slab event under the interface; their in-slab sources start where Slab2 reaches 50 km (p. 125–126).
- **Where the limit comes from:**
  - poulos_2019 p. 68: interface zones run from the trench to 60 km and in-slab zones from 60 to 160 km. Events are split by zone, so in-slab events under the coupled zone counted as interface (my reading). The zonation was chosen so that results stay comparable with Martin (1990) and Leyton et al. (2009).
  - leyton_2009 p. 152: future work listed there includes a better separation of interface and in-slab events using the coupling depth, and new zones.
- **So:** the 50 km limit is inherited from Martin's zonation to keep results comparable, and none of the three papers gives a reason for leaving out in-slab events under the coupled zone. MASCSN26 changed the event classification (the ±10 km band) but not the zones. In Poulos these events went into the interface rate; in MASCSN26 they go into neither.
