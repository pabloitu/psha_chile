# Paper C: figure selection (17 Dec, research-article framing)

Limit: 10 display items in the main text. Selection: 9 figures + 1 table.
Final runs: `cat-46` (built), `cat-47` (classified, ± 15 km), `cat-49` (NonLinLoc depths), `cat-50` (± 20 km), `cat-51` (± 12.5 km), tag `final-2026-12g`.
Status: "drawn" = a figure of the final run exists in `runs/catalog/cat-4x/figs/`; "redraw" = script exists in `figures/`, last drawn on an older run; "new" = no script yet.

## Main text

| # | What it shows (one sentence) | Section | Source | Status |
|---|---|---|---|---|
| T1 | The source catalogs: period, attributes taken from each, licence. | Data | `data/raw/README.md`, `MANIFEST.csv` | new (table) |
| 1 | The study region and the catalog: epicentres by class, the collection box, the Chilean domain and the slab contours. | Data | `cat-47/figs/class_map.png` (`figures/catalog/class_maps.py`) | drawn; add box and domain |
| 2 | Which source gives the location, depth and magnitude of the events through time. | Methods: merging | `figures/catalog/sources_time.py` | redraw on cat-46 |
| 3 | The conversions to Mw: native magnitude against reference Mw for each scale, and the residuals. | Methods: magnitudes | `cat-46/figs/mw_relations.png` | drawn |
| 4 | Depth uncertainty: the kind of error each depth carries, by period and source. | Methods: depths | `figures/catalog/depth_sigma_kinds.py` | redraw on cat-46 |
| 5 | How events are classified: trench-normal sections at three latitudes, events colored by class, with the slab top. | Methods: classification | `cat-47/figs/sections/` (14 drawn; choose 3, e.g. 20.3, 30.3, 35.0° S) | drawn; compose 3 panels |
| 6 | Why a ± 15 km band: depth minus slab top of interface-like thrusts with the best depths, overall and by latitude, magnitude and period. | Results: validation | `cat-47/figs/class_band.png` | drawn |
| 7 | Result: share of each class by magnitude (Mw ≥ 5, 6, 7) and latitude, and where the events without a single class are (depth quality, period, latitude). | Results | numbers computed 17 Dec from cat-47; `figures/catalog/classes_ns.py` as a base | new (two panels) |
| 8 | Result: sensitivity of the class totals to the band (± 12.5, ± 15, ± 20 km) and to the depth source (NonLinLoc). | Results | `figures/catalog/class_bands.py`, `class_sensitivity.py`; cat-47/49/50/51 | redraw |
| 9 | Completeness: Mc through time, and the historical steps against the count of large events. | Results / Methods | `figures/stats/mc_time.py`, `large_events.py` | redraw on the final stats run |

## Tentative (swap in, or supplement)

| What | Source | Note |
|---|---|---|
| Depth minus slab top by slab-depth bin: summed weights, weight-1 events, events with a mechanism | `cat-47/figs/class_depth.png` | strongest alternative to Fig. 6; supplement if 6 stays |
| Acceptance tests of the magnitudes (b against fit floor, rate through time) | `cat-46/figs/mw_acceptance.png` | supplement; main only if a reviewer asks for the Mw check |
| Shares used for events without a usable depth | `cat-47/figs/class_shares.png` | supplement (method detail) |
| Converted against regional Mw | `cat-46/figs/mw_converted_vs_regional.png` | supplement |
| All 14 trench-normal sections | `cat-47/figs/sections/` | supplement |
| Jujuy nest, Antarctic plane, mechanisms | `figures/catalog/nest.py`, `mechanisms.py` | supplement |
| Map of Mw sources | `cat-46/figs/map_mw.png` | supplement |

## Not in the paper
- `mw_b_floor.py`, `stats/compare_catalogs.py`: compare with other catalogs (decision of 16 Dec: no comparison).
- `mw_csn_outliers.png`: singles out CSN values.
- `compare_17g_*`: internal comparison with the older model.
- FMD, b-value, rates and declustering figures (`figures/stats/fmd_*`, `declustered_*`): paper A.

## To do before drawing
- Figures 7 and 8 carry the paper's findings; they need a script and the choice of region (collection box or Chilean domain).
- All figures in Seismica style: `$\\rm{M_w}$`, panels labelled a, b, c; `docs/FIGURE_STYLE.md`.
