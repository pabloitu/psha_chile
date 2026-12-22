# FIG_C: figures of paper C (the catalogue paper)

## Brief

Session FIG_C on 18 Dec (brief given in the chat): every figure of paper C redrawn by one command from the final runs.
Step 1 state and run ids; step 2 inventory; step 3 one command; step 4 tuning with Pablo, one figure at a time.

## Done

Steps 1–3 done. Step 4 (tuning) not started: it waits for Pablo, starting with figure 1.

- **Step 1.** The session runs on pansito, not rs80. That is where `FINAL_MODEL.md` keeps the final runs.
  - `psha_chile9` is a folder of the outer repo `psha_chile` (branch `psha9`, HEAD `c6129d7`).
  - I cloned the paper repo (over ssh, Pablo 18 Dec) to `psha_chile/papers/catalogue`: branch `main`, one commit, `337aa4e Initial Overleaf Import`.
  - `papers/` was missing from the outer `.gitignore`, so I added it.
  - `sync.sh` has no exclude list. It copies only `data runs refs trials figures/out` inside `psha_chile9`, so `papers/` is never synced and there was nothing to add.
  - `config/fig.yaml` now points to the final runs of `FINAL_MODEL.md`:
    - build `cat-46`, classes `cat-47`, statistics `stats-28`;
    - also `data` `data-09` → `data-13` and `geodetic` `stats-11` → `stats-28` (Pablo: "as you consider"). Both runs have the same files as before.
- **Step 2.** The inventory is below. All scripts read `fig.yaml`.
  - New script `figures/catalog/class_map.py`: it draws the paper's `class_map.png` with the run's own `class_figs.fig_map`, from `cat-47`'s files.
  - Figure 3 is corrected from the `cat-46` settings (see "Figure 3" below).
- **Step 3.** `figures/catalog/build_paper_c.py` redraws, copies and writes the provenance and the caption numbers. One run takes 2 min 10 s, and no figure needs a cache.
  - Every script now prints its caption numbers with the run id.
  - Run as `python figures/catalog/build_paper_c.py [figure numbers] [--copy]`.

## Outputs (run ids, paths)

Runs read: `cat-46`, `cat-47`, `stats-28`, `data-13`, all with tag `final-2026-12g`.

| # | paper file | script | runs | time |
|---|---|---|---|---|
| 1 | `sources_maps.png` | `figures/catalog/sources_maps.py` | raw source files at the dates of `cat-46` | 48 s |
| 2 | `sources_time.png` | `figures/catalog/sources_time.py` | same | 9 s |
| 3 | `cat_rules.png` | `figures/catalog/rules.py` (writes `catalog_rules.png`) | `cat-46` settings | 1 s |
| 4 | `mw_relations.png` | `figures/catalog/mw_relations.py` | `cat-46` | 4 s |
| 5a | `cat_margin_cartoon.png` | `figures/catalog/margin_cartoon.py` (writes `margin_cartoon.png`) | `cat-47` settings | 1 s |
| 5b | `cat_depth_sketch.png` | `figures/catalog/depth_weight.py` (writes `depth_weight.png`) | `cat-47` band width | 1 s |
| 6 | `class_band.png` | `figures/catalog/class_band.py` (run function `fig_band`) | `cat-47` | 4 s |
| 7 | `class_map.png` | `figures/catalog/class_map.py` (new, run function `fig_map`) | `cat-47` | 10 s |
| 8 | `section_20.30S/30.30S/35.00S.png` | `figures/catalog/class_sections.py` (run function `fig_sections`, all 14 sections) | `cat-47` | 27 s |
| 9a | `class_shares.png` | `figures/catalog/class_shares.py` | `cat-47` | 2 s |
| 9b | `class_sensitivity.png` | `figures/catalog/class_sensitivity.py` | `cat-46` classified in memory, checked against `cat-47` | 12 s |
| S1 | `mc_time.png` | `figures/stats/mc_time.py` | `stats-28`, `data-13` | 3 s |
| S2 | `large_cumulative.png`, `mag_time_tables.png` | `figures/stats/large_events.py` | `stats-28`, `data-13` | 10 s |

All outputs are written to `figures/out/<topic>/` and copied to `papers/catalogue/figures/`. The paper repo also gets:

- `figures/PROVENANCE.md`: one line per file, with the figure, the script, the commit (`c6129d7 dirty`), the runs with their tags, and the date;
- `notes/caption_numbers.md`: the printed numbers, grouped by script.

## Figure 3: the correction, from the `cat-46` settings

I checked the diagram against `settings.locate` in `runs/catalog/cat-46/run.yaml` and `psha9.catalog.locate.locate`, then against `depth_src` per case in the `cat-46` catalogue. After 1964 the depth has three orders, not two:

1. **Outside the network, or inside it with a local depth shallower than 30 km** (`potin_shallow`; outside order): GCCEL, ISC-EHB L1/L2, ISC, ComCat, Potin/CSN, low quality last. The old diagram labelled this column "offshore" and left out Potin/CSN.
2. **Inside the network, offshore**: more than 20 km from the coast, local depth ≥ 30 km (sea order). GCCEL, ISC-EHB L1/L2, Potin/CSN, ISC, ComCat. This is the column the brief describes as "offshore depths outside the network". In the code it applies to offshore events inside the network.
3. **Inside the network, on land** (inside order): Potin/CSN, GCCEL, ISC-EHB L1/L2, ISC, ComCat.

The depth for 1904–1963 was also wrong. The old diagram showed ISC, but ISC depths never count before 1964 (`old_ok`). The order is Centennial relocated (free depth), ISC-GEM quality A/B, Centennial (free depth), then low quality last.

`rules.py` now checks each epicentre and depth column against its order in the build run's settings and fails if they differ. The period and place labels are read from those settings. The Mw column is still drawn from the script; only its old-period order and its years are checked.

## Figures to look at

- `papers/catalogue/figures/cat_rules.png`: compare with `git -C papers/catalogue show HEAD:figures/cat_rules.png`. The paper used the slide version; it now gets the page version (6.9 in).
- `papers/catalogue/figures/class_map.png`: same content as `runs/catalog/cat-47/figs/class_map.png`, at 300 dpi.

## Decisions with Pablo

- "use ssh, not https" (clone of the paper repo).
- "Sure, as you consider where data should live": `data` → `data-13` and `geodetic` → `stats-28` in `fig.yaml`.
- "please stop asking me permissions, just do it": from now on, commands start with an allowlisted program.

## Defaults taken

- Figure 4 is drawn by `figures/catalog/mw_relations.py`, the house-style port of the run's `fig_relations` (same data, same conversion code, page width). It does not call the run's function. The paper's earlier copy was the run's own figure.
- Figure 3 in the paper is the page version `catalog_rules.png`, not the slide version.
- `sources_maps.py` now reads each raw source file at the date `cat-46` read it (`frozen`, `frozen_events`): the ISC, CSN-in-ISC and ISC-EHB events of 22 Nov instead of 10 Nov.
- `margin_cartoon.py` and `depth_weight.py` read the classification settings from `cat-47`'s `run.yaml`, not from `config/catalog.yaml` (identical today). The sketch event (47 ± 12 km, slab top 40 km) stays in the script.
- `class_band.py`, `class_sections.py` and `class_sensitivity.py` use the run code, which reads `config/catalog.yaml`. It equals the settings of `cat-46` and `cat-47` (no change under `config/catalog.yaml` or `src/psha9/catalog` since `final-2026-12g`).
- Completeness (S): the paper list has `mc_time`, `large_cumulative` and `mag_time_tables`. `large_per_era` is drawn but not copied.
- No cache. Only `sources_maps` takes more than 30 s (48 s).

## Questions for Pablo

None about the science.

## Requests for other sessions

- `fig.yaml` is shared. FIG sessions of other papers now read `data-13` and `stats-28` (geodetic). `interface`, `inslab` and `crustal` still point to `if-05`, `is-04` and `cr-21`, but `FINAL_MODEL.md` has `if-13`, `is-10` and `cr-28`. Those are not used by paper C.

## Learnings

- `psha_chile9` has no git of its own. Run git from `psha_chile` (or with `git -C psha_chile9`, which is scoped to that folder).

## Files to commit

- **psha_chile (outer repo):**
  - `.gitignore`
  - `psha_chile9/config/fig.yaml`
  - in `psha_chile9/figures/catalog/`: `build_paper_c.py` (new), `class_map.py` (new), `rules.py`, `sources_maps.py`, `sources_time.py`, `mw_relations.py`, `margin_cartoon.py`, `depth_weight.py`, `class_band.py`, `class_sections.py`, `class_shares.py`, `class_sensitivity.py`
  - in `psha_chile9/figures/stats/`: `mc_time.py`, `large_events.py`
  - `psha_chile9/orchestration/FIG_C.md`
- **papers/catalogue (`chile_catalog_paper`):**
  - in `figures/`, modified: `cat_depth_sketch.png`, `cat_rules.png`, `class_band.png`, `class_map.png`, `mw_relations.png`
  - in `figures/`, new: `PROVENANCE.md`, `sources_maps.png`, `sources_time.png`, `class_shares.png`, `class_sensitivity.png`, `mc_time.png`, `large_cumulative.png`, `mag_time_tables.png`
  - `notes/caption_numbers.md`
  - The sections and the margin cartoon came out identical to the copies already there.

## Left to do

- Step 4: tune the figures with Pablo in the order of the table, starting with figure 1.
  - Write the `FIGURES_C.md` status in `papers/catalogue/notes/` as each figure is accepted.
  - Figures 6–9 and S are never marked final.
- Known style items for the tuning: M_w upright with a subscript w (figures 3 and 4, the section labels "M 7.1", the run-style figures 6–8); panel letters a, b, c; the run-style figures 6–8 are 9.2–11 in wide and are not in the house style.
- Figure 5b waits for the mechanism panel of the new classification.

## Report, 18–19 Dec: step 4, figures 1–4

### Done
- Figures 1 and 2 final (Pablo, 18 Dec); 3, 4 and S4 tuned (19 Dec). Status in `papers/catalogue/notes/FIGURES_C.md`.
- Figure 1 (`sources_maps.py`, rewritten): ten panels, two rows by role (instrumental locations; Mw reference, reviewed, historical); CSN = Potin to 16 Jul 2020 then CSN web; CSN in ISC left out; Cabello only before 1904; UTM 19 S on the frame of the other maps (union of `utm_panels`); basemap averaged when read, sea grey behind the transparent corner; latitudes, longitudes inside the first panel of each row; headers above the panels (bold letter, name, count in the box, years); magnitude legend in the house box in panel j.
- Figure 2 (`sources_time.py`): same panels, order and colours; period limits of figure 3 as dashed lines with their years above the axes (1964, 1976, 1982 moved apart with elbows); legend inside; letters bold.
- Figure 3 (`rules.py`, rewritten): a grid, periods as columns, M_w / epicentre / depth / mechanism as rows, network sub-rows on top, the first choice in medium weight, fallbacks after it; chains read and checked from the build's settings; mechanisms (order of `locate.mechanisms`). 19 Dec: on `cat-53`, one depth order in the network (`locate.inside_depth`), two depth sub-rows.
- Figure 4 (`mw_relations.py`, rewritten): paper version with three scales (ISC m_b, CSN M_L, ISC M_S; 89 % of the converted M_w ≥ 4.5), no residuals; supplement version S4 (`mw_relations_all.png`) with all six and the residuals (16–84 % band); points sized and made opaque by M_w; relations dotted beyond their data; depth groups by their limits.
- Fonts: Ubuntu 0.83 with its licence in `figures/fonts/`, registered by `figures/style.py` `apply()`; family and folder in `config/fig.yaml` (`font_family`, `font_dir`). Paper C scripts call `style.apply()`.
- `config/fig.yaml`: `build` → `cat-53` (19 Dec, the catalogue of paper C, REV_CAT_RULES); `classes` stays `cat-47`, `stats` `stats-28` until the new classification. `class_sensitivity.py` now reads the catalogue its classes run read (`cat-47` → `cat-46`), so it stays consistent whatever `build` is.

### Findings passed to REV_CAT_RULES (done there, `cat-52`, `cat-53`)
- The 30 km rule and the land / sea depth split (undocumented reason; 1,546 of 1,654 shallow network events of M_w ≥ 4.5 took a global depth).
- CSN M_L of the ISC Bulletin carries CSN's M_w for large events (Maule ML 8.8, Tarapacá 7.9; equal to GUC MW in 51 of 256); Potin's file held CSN moment magnitudes not read (270 events converted instead).

### Defaults taken
- Figure 1 counts are events in the collection box; the frame is 17–54.4° S (Pablo: keep box counts).
- Figure 4 tags show the relation's overall σ; group σ in `caption_numbers.md`.

### Requests for other sessions
- Orchestrator: `fig.yaml` `build` is `cat-53` while `classes` / `stats` are the closed `cat-47` / `stats-28`; figures 6–9 and S stay on the closed runs until the classification of `cat-53` (`cat-54`).

### Files to commit (this round)
- **psha_chile:** `psha_chile9/config/fig.yaml`; `psha_chile9/figures/style.py`; `psha_chile9/figures/fonts/` (new, 10 `.ttf` + `LICENCE.txt`); in `psha_chile9/figures/catalog/`: `sources_maps.py`, `sources_time.py`, `rules.py`, `mw_relations.py`, `depth_weight.py`, `margin_cartoon.py`, `class_shares.py`, `class_sensitivity.py`, `build_paper_c.py`; `psha_chile9/orchestration/FIG_C.md`.
- **papers/catalogue:** `figures/sources_maps.png`, `sources_time.png`, `cat_rules.png`, `mw_relations.png`, `mw_relations_all.png` (new), `class_sensitivity.png`, `cat_margin_cartoon.png`, `cat_depth_sketch.png`, `class_shares.png`, `PROVENANCE.md`; `notes/caption_numbers.md`, `notes/FIGURES_C.md` (new).

### Left to do
- Figure 5 (margin cartoon; the sketch waits for the new classification), then 6–9 and S on the classification of `cat-53` when it exists.

### Open for 20 Dec (Pablo, 19 Dec night): the depth order inside the network
Pablo wants rules no seismologist would question, stated so it is clear we know what we do; rolling back `cat-53`'s depth order is allowed. Facts gathered (FIG_C, 19 Dec):
- Offshore: local depths ~13 km shallow against GCCEL (−12.8 ± 5.6 km, 93 events): relocations first is measured.
- Shallow coastal interface events with Potin depths of 0–4 km (Illapel 2015 aftershocks, M_w 6.5–6.8): measured reason to prefer a relocation there.
- On land, 30–70 km: spread against GCCEL ISC-EHB L1 4.4 km (95), Potin 4.8 km (382), CSN in ISC 6.7 km (X3 table, land and sea mixed): no measured advantage of ISC-EHB; `cat-53` moved 974 such events (M_w ≥ 4.5) from the local depth to GCCEL / ISC-EHB on principle only.
- ≥ 70 km: 7 (ISC-EHB L1) and 14 (Potin) pairs: undecided. GCCEL is the reference of the X3 table, so "GCCEL first" is assumed, not tested. Riedel-Hornig favours the local depth but shares its stations.
- "GCCEL good for shallow, ISC-EHB for deep": not measured in any file read; GCCEL comes before ISC-EHB in every order.
Options to weigh: (a) keep `cat-53` with an honest justification (relocations first, local agrees on land); (b) local first on land at any depth, relocations first offshore and for near-surface coastal local depths (one rule each, both measured); (c) order by each depth's σ. Needs the ISC-EHB and GCCEL papers read before the text names their methods.
