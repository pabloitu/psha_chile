# Earthquake catalogue of the Chile PSHA model: data sheet

**Runs:** `runs/catalog/cat-15` (the built catalogue) and `runs/catalog/cat-16` (the same events with their classes), 22 Nov 2026, final for this round. Each run folder holds `run.yaml` with the date, the inputs read and a copy of the settings.

**What it is:** one record per earthquake, 1513 to 9 Nov 2026, in the box 58–15.5° S, 80–60° W (an event is kept if any of its origins is inside, D-CAT-06): 200 400 events, 116 623 with an Mw, 15 749 of Mw ≥ 4.5. Each event has one location, one depth with its error, one Mw with its error, a mechanism where one exists, and (cat-16) a weight for each tectonic class.

## Files

| file | content |
|---|---|
| `cat-15/catalog.csv` | the catalogue: one row per event, the columns below up to `in_domain_17g` |
| `cat-16/catalog.csv` | the same rows with the class columns added; depths of events with a literature class and no measured depth are filled from `depth_assigned` |
| `cat-16/classes.csv` | the class columns alone, by `event_id` |
| `cat-15/overrides_applied.csv` | each row of the overrides file and what it changed |
| `cat-15/merges.csv`, `links.csv`, `events_matched.csv` | which source records make each event (the matching) |
| `cat-15/magnitudes.csv`, `relations.csv`, `relations.json`, `mw_offsets.csv` | every native magnitude of each event, and the conversions to Mw |
| `cat-15/dropped_records.csv`, `outside_box.csv`, `no_location.csv`, `removed_exists_false.csv` | records left out and why |
| `cat-16/class_shares.csv`, `class_band.csv`, `class_geometry.csv` | the tables behind the class weights of events without a usable depth |
| `cat-16/figs/` | check figures |

## Columns

**Identity, time and location**

| column | unit | meaning |
|---|---|---|
| `event_id` | – | `cl` + origin time `yyyymmddhhmmss` (+ a suffix if two share it) |
| `time` | UTC, ISO 8601 | origin time |
| `lon`, `lat` | degrees, WGS84 | epicentre |
| `loc_src`, `loc_src_id` | – | source of the epicentre and its record id there (`potin`, `csn`, `isc`, `ehb1`/`ehb2`/`cent_ehb` ISC-EHB, `iscgem`, `gccel`, `cabello`, `comcat`, `gcmt`, `centennial`; `a6` the overrides file) |
| `inside_network` | true/false | a local-network event inside the network (36–18° S, from 1982, not in the backarc, within 50 km of a teleseismic record; D-CAT-12, 13), which takes the local order of sources |
| `offshore` | true/false | epicentre at sea, more than 20 km from the coast |
| `nonquake` | text | the source's flag for a non-earthquake (explosion, mining), empty otherwise (D-CAT-10) |
| `loc_flags` | `;`-list | notes on location and depth (e.g. `depth_from_another_source`, `sigma_offshore_floor`, `depth_unknown`, `a6_*` for an override) |
| `in_box` | true/false | inside the box (true for every row) |
| `in_domain_17g` | true/false | inside the model domain of psha_chile8, kept for the comparison only |

**Depth**

| column | unit | meaning |
|---|---|---|
| `depth` | km | hypocentre depth; empty if no source measured one |
| `depth_sigma` | km | its 1σ error |
| `depth_sigma_kind` | – | where σ comes from: `reported` (the error the source gives for that origin, at least 5 km), `table` (no error reported: the D-CAT-14 table with its floors), `low quality` (a depth with a stated error above 20 km or a rule: at least 20 km, used last), `literature` (an overridden depth) |
| `depth_src`, `depth_src_id` | – | source of the depth and its record id; `assigned` see below |
| `depth_kind` | – | `measured`, `low quality`, `assigned`, `unknown` |
| `depth_of_loc_src` | km | the depth given by the location source, when the depth was taken from another one |

**Magnitude**

| column | unit | meaning |
|---|---|---|
| `mw` | – | moment magnitude (Hanks and Kanamori 1979; D-MAG-02); empty for 83 777 small events without a usable native magnitude |
| `mw_sigma` | magnitude units | its 1σ error |
| `mw_kind` | – | `direct` (a measured Mw), `proxy` (converted from a native magnitude), `iscgem`, `centennial`, `cabello`, `rm18` (Ruiz and Madariaga 2018), `a6` (overrides), `none` |
| `mw_src`, `mw_src_id`, `mw_agency`, `mw_type` | – | source, record id, agency and magnitude type of the value used |
| `native_value` | – | the native magnitude converted |
| `relation_id` | – | the conversion used (`relations.csv`) |
| `mw_raw` | – | Mw before rounding to 0.1 |
| `mw_flags` | `;`-list | notes (e.g. `outside_fitted_range`, `relation_of_GUC_ML`, `gcmt_lowered`, `no_mw`) |

**Mechanism** (GCMT, then ComCat, then before 1976 the literature, D-CAT-16)

| column | unit | meaning |
|---|---|---|
| `mech_src`, `mech_id` | – | source and record id |
| `strike1`, `dip1`, `rake1`, `strike2`, `dip2`, `rake2` | degrees | the two nodal planes (Aki and Richards) |
| `mrr`, `mtt`, `mpp`, `mrt`, `mrp`, `mtp` | N m | moment tensor |
| `mech_m0`, `mech_mw` | N m; – | scalar moment and its Mw (M0 = 10^(1.5 Mw + 9.1)) |
| `mech_flag` | – | `m0_listed_differs_from_tensor`, `nodal_planes_only` |
| `a6_class_hint` | – | the class given by the literature in the overrides file (interface, in-slab, crustal, outer rise) |

**Classes** (cat-16 only; method in `docs/methods/CLASSIFICATION.md`, decisions D-CLS-01 to 10)

| column | unit | meaning |
|---|---|---|
| `w_interface`, `w_inslab`, `w_crustal`, `w_outer_rise`, `w_nonquake` | 0–1 | the event's weight in each class; they add up to 1 (to 1e-4). Rates sum the weights; they are used as computed, never rounded (D-CLS-05) |
| `cls` | – | label: the class with weight ≥ 0.8, else `split` |
| `cls_auto` | – | the same label from the rules alone (differs only for events with a literature class) |
| `rule` | – | which rule set the weights: `depth`, `depth_split` (from the depth and its error against Slab2), `nodepth_share` (no depth: the class shares of its slab-depth and latitude bin), `nodepth_deep`, `nodepth_no_slab`, `no_slab`, `no_slab_deep`, `outer_rise`, `antarctic`, `great_no_depth`, `hint` (literature), `non_earthquake` |
| `basis` | – | what the class rests on: `depth` (a measured depth with σ under 20 km), `rule` (a rule, without such a depth), `literature` (the overrides file), `source flag` (a non-earthquake) |
| `sub_interface` | – | `interface` (Nazca) or `antarctic_interface` (south of 45.55° S), where `w_interface` > 0 |
| `sub_inslab` | – | `intraslab_shallow` (slab top above 50 km at the epicentre), `intraslab_intermediate`, `jujuy_nest`, `deep_focus`, where `w_inslab` > 0 |
| `sub_crustal` | – | `forearc`, `arc`, `backarc`, `patagonia`, or `outside` the crustal source area, where `w_crustal` > 0 (D-CLS-07, 10) |
| `top`, `thk`, `unc` | km | Slab2 at the epicentre: depth of the slab top, slab thickness, depth uncertainty; empty where there is no slab |
| `d` | km | `depth` − `top` |
| `mech_kind` | – | `interface-like` (mechanism close to slip on the Slab2 plane, m ≤ 1), `other`, `no slab`, `none` |
| `mech_m` | – | misfit m of the mechanism to interface slip (D-CLS-04) |
| `n_candidates` | – | number of classes the event could belong to |
| `depth_assigned`, `depth_assigned_sigma` | km | depth given to an event with a literature class and no measured depth (D-CLS-02); never read by the rules |

## Sources and their order

The source catalogues, as downloaded on 10–11 Nov 2026 and on 22 Nov (ISF depth errors), are in `data/raw/catalog/` with their queries and checksums (`MANIFEST.csv`; `data/raw/README.md`). Each property has its own order of sources (location, depth, magnitude, mechanism; D-CAT-05, 12, 14, 16, 18; D-MAG-01 to 12 in `orchestration/DECISIONS.md`; settings in `config/catalog.yaml`). Historical events before 1904 come from Cabello et al. (`cabello_2025`); instrumental events from 1904 (D-CAT-02).

## Single-event changes

Every value corrected by hand comes from a source that was read and is a row of `data/raw/catalog/manual/overrides_A6.csv` (event, property, old and new value, σ, reference, page, reason; D-CAT-17); `cat-15/overrides_applied.csv` shows what each row changed. Earthquakes listed twice and merged by hand are in `data/raw/catalog/manual/duplicates.csv`.

## How to cite

The catalogue: this work (paper in preparation; citation to be added), runs `cat-15` / `cat-16` of 22 Nov 2026. Cite the source catalogues it is built from (`data/raw/README.md`) and, for single events, the reference given in the overrides file.
