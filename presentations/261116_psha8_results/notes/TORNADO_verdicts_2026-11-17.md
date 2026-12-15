# Tornado input for the deck (copied 17 Nov from psha_chile8, for the presentation conversation)

Source: `psha_chile8/hazard/out/verdicts_2026-11-17.md` and `.csv` (HAZ, 17 Nov; calcs 522–642). The table copy is `TORNADO_verdicts_2026-11-17.csv` in this folder. Do not edit numbers here: if HAZ updates the table, copy it again.

Figures to use (in `/data/PyCharmProjects/psha_chile/psha_chile8/hazard/out/`; style in `hazard/FIGURE_STYLE_tornado.md`):
- `tornado_prelim/<city>.png`: reduced tornado per city, for slides
- `tornado_full/<city>.png` / `.pdf`: every level, for review with the co-authors
- `tornado_matrix/matrix.png`: cities × levels
- `curves/<city>.png`, `curves/all.png`: hazard curves per tectonic setting with the tornado envelope
- `shares/contribution.png`: share of each tectonic setting at PGA 475 yr
- `gmm_sets/`: PGA 475 per GMM set and family
- crustal pattern GK74 vs NN: `psha_chile8/model/crustal/figs/2026-11-16e/pattern_gk.png`, `pattern_nn.png`

Suggested slides: verdict rule; one verdict table per family (interface, in-slab, crustal, GMMs); layers three vs one; topics for the team (one slide, the eight questions); cities to change.

---

# Tornado verdicts, 17 Nov

Table: `hazard/out/verdicts_2026-11-17.csv`, from `hazard/verdicts.py` on `out/tornado_prelim/<city>.csv` (calcs 522–642; interface 16c, in-slab 16c + 16d, crustal 16g). No new runs.

- **Rule (Pablo, 17 Nov):** a level goes in when the spread of its branches, the reference included, is ≥ 10 % of the total PGA 475 yr at one city. The reference is arbitrary, so this is the same as ±5 % around the middle of the level. ⚠ marks a spread of 9–11 %.
- **Verdicts:**
  - **branch:** goes into the tree.
  - **fixed:** a criterion or the line sets the value; the range is stated.
  - **comparison:** shown, but not part of the tree.
  - **team:** to discuss with the co-authors.
- Max = the largest change of one branch (city); spread = the largest spread at one city; family = the family-alone change of the same branch.

## Interface

| level | max % (city) | spread % | family % | verdict | note |
|---|---|---|---|---|---|
| declustering (rates) | −11.4 (Puerto Montt) | 20.8 | −15.1 | **team** | GK74 +9.8, NN −11.4; see topic 1 |
| segmentation | −18.8 (Puerto Montt) | 18.8 | −25.1 | branch | 0.5 / 0.5 |
| (a, b) uncertainty | +9.9 (Puerto Montt) | 18.5 | +12.3 | branch | 5th / ML / 95th |
| rupture scaling | +8.4 (Puerto Montt) | 15.5 | +10.4 | branch | 1/3 each |
| rate model | +13.2 (Puerto Montt) | 13.2 | +16.4 | branch | seismic / geodetic 0.5 / 0.5 |
| b per segment | −12.4 (Puerto Montt) | 12.4 | −18.4 | branch | unless the fit failure at 32–26° S fixes the shared b (topic 6) |
| geodetic coupling χ | −5.9 (Puerto Montt) | 11.5 | −6.9 | branch | against χ 0.8 |
| Mmax pad | −2.6 (Copiapó) | 4.7 | −4.1 | fixed +0.2 | one Mmax rule |
| GMM truncation | −2.7 (Concepción) | 4.3 | −3.1 | fixed | modelling decision, probably high |
| MFD shape | −0.4 (Concepción) | 0.4 | −0.4 | fixed, tapered | |

## In-slab

| level | max % (city) | spread % | family % | verdict | note |
|---|---|---|---|---|---|
| (a, b) uncertainty | +8.1 (Calama) | 15.1 | +9.6 | branch | |
| spatial pattern | +12.2 (Calama) | 12.2 | +14.5 | fixed, one algorithm | one declustering algorithm for every family (Pablo, 17 Nov); GK74 or NN to choose |
| declustering (rates) ⚠ | +9.8 (Calama) | 9.9 | +11.4 | **team** | topic 1 |
| GMM truncation | −4.5 (Calama) | 7.5 | −5.6 | fixed | modelling decision, probably high |
| layers | −3.7 (Santiago centro) | 3.7 | −6.5 | fixed, three layers | the model: physically more accurate (double seismic zone), though small (Pablo, 17 Nov); see "Layers" below |
| rupture scaling | −2.8 (Calama) | 2.8 | −3.4 | fixed, Strasser | |
| Mmax pad | −1.1 (Calama) | 2.0 | −1.2 | fixed +0.2 | |
| lower depth | −1.4 (Calama) | 1.4 | −1.6 | fixed 0.475 | 95 % of the events (C14) |
| MFD shape | −0.4 (Calama) | 0.4 | −0.5 | fixed, tapered | |

## Crustal

| level | max % (city) | spread % | family % | verdict | note |
|---|---|---|---|---|---|
| with faults | −74.6 (Puerto Aysén) | 74.6 | −89.8 | comparison | the model has faults; the no-fault run gives each city's fault share, an output of the hazard model |
| LOFS secondary traces | −48.2 (Puerto Aysén) | 48.2 | −51.7 | branch | multi-fault only; probably in |
| fault database | +43.6 (Puerto Aysén) | 43.6 | +45.4 | **team** | A is the model; B and B-mm fail the arc count test |
| aseismic coefficient ψ | −13.9 (Puerto Williams) | 25.2 | −13.9 | branch | |
| seismogenic thickness | +23.8 (Puerto Williams) | 23.8 | +23.8 | branch | |
| fault Mmax pad, single-fault | −22.4 (Puerto Aysén) | 22.4 | −24.2 | **team** | topic 3 |
| max. jump distance | +5.2 (Hornopirén) | 5.2 | +6.5 | fixed 15 km | UCERF3 rules |
| fault linkage | +3.7 (Hornopirén) | 3.7 | +4.8 | **team** | topic 4 |
| GMM truncation | −1.4 (Puerto Aysén) | 2.0 | −1.4 | fixed | modelling decision |
| spatial pattern | +1.4 (Puerto Aysén) | 1.4 | +1.5 | fixed, one algorithm | same algorithm as the in-slab; see "Crustal pattern" below |
| background rates | −0.3 (Pucón) | 0.3 | −0.6 | fixed, full catalogue | |
| class Mmax pad (both systems) | −0.1 (Antofagasta) | 0.1 | −2.2 | fixed +0.2 | |
| background MFD | 0.0 | 0.0 | −0.1 | fixed, tapered | |

## GMMs

| level | max % (city, model) | spread % | verdict |
|---|---|---|---|
| IF · GMM-FIT | −41.3 (Concepción, Youngs97) | 44.3 | branch: its models (topic 2) |
| IS · GMM-FIT | −34.6 (Calama, Youngs97) | 40.3 | branch: its models (topic 2) |
| CR · GMM-1R (= crustal GMM-FIT) | +8.7 (Pucón, CB14) | 13.6 | branch: its four models |
| IF / IS · GMM-1R, GMM-CSN, GMM-GEM | 27–44 | 27–44 | comparison |
| CR · GMM-GEM | −8.5 (Puerto Aysén, Bindi14) | 8.5 | comparison |
| CR · GMM-CSN | +106.5 (Pucón, Arteta23) | 106.5 | comparison; see the Arteta note |

**Arteta et al. (2023), crustal GMM-CSN (pinned):** used alone, it raises crustal PGA 475 by 2–5 times at Concepción, Pucón and Puerto Montt, and up to +534 % within the setting at Puerto Montt. The increase sits far from the faults, which looks wrong (applicability, distance metric). It is shown only as a comparison, and is a topic for the collaborators.

## Questions answered

- **Crustal jump:** the largest gap between two fault traces that a multi-fault rupture may jump in the UCERF3 path rules: 15 km in the model, 5 and 10 km as rows. A 20 km jump was dropped because it chains the whole Liquiñe–Ofqui system into 860 km ruptures. It matters only at Hornopirén (+5.2 %), so it stays fixed at 15 km.
- **Crustal background rows:** the smoothed-seismicity point sources outside the faults.
  - **background rates:** full-catalogue fits against the GK74 and NN declustered fits.
  - **background MFD:** tapered against the line cut at Mmax.
  - **class Mmax pad:** observed maximum + 0 / 0.2 / 0.4, in each fault system.
  - **spatial pattern:** the GK74 against the NN declustered kernel.
  - All of them stay at or below 1.4 % of the total: where the background matters, the crustal share is small.
- **Fault Mmax pad:** single faults only (the segmented system), Leonard (2014) + 0 / 0.2 / 0.4.
  - It is not the class Mmax: that is a separate row, and it does not touch the single faults.
  - The moment is balanced, so a larger Mmax moves moment into fewer, larger events and lowers PGA 475 (−22 % at Puerto Aysén).
  - Leonard is the only scaling relation. Wells and Coppersmith was dropped, and the class-maximum variant was rejected: it would need about 38 m of slip on a 35 km fault (REPORT_S3).
  - The +0.2 / +0.4 rows are about the size of the Leonard scatter, so they already stand in for a change of scaling relation.
- **Layers, three against one:** Calama is not where the effect is strongest. What matters is the weight of the top slice under each city (within 100 km, by events), since one layer moves those hypocentres down by 10–15 km:

  | city | top-slice weight | bottom-slice weight | layers, family % |
  |---|---|---|---|
  | Pucón | 0.68 | 0.13 | −5.5 |
  | Puerto Montt | 0.53 | 0.23 | −2.7 |
  | Santiago centro | 0.47 | 0.10 | −6.5 |
  | Iquique | 0.42 | 0.31 | −3.8 |
  | Calama | 0.22 | 0.40 | −1.5 |
  | La Serena | 0.11 | 0.41 | +1.4 |

  - Where the lower plane is heavy (Calama to La Serena, 22–32° S), one layer at top + 0.243 × thickness sits near the weighted mean and the effect is small.
  - Iquique, with both planes (0.42 / 0.31), is already in the city set.
  - No extra run is needed: the largest effect on the total is 3.7 % (Santiago).
  - Three layers stays the model: it is physically more accurate, even though its effect is small (Pablo, 17 Nov).
  - For the paper: a catalogue with better depth resolution could separate the two planes of the double seismic zone.

- **Crustal pattern, GK74 or NN** (it does not matter for the hazard; choose the clearer map): `model/crustal/figs/2026-11-16e/pattern_gk.png` against `pattern_nn.png`.
  - North of 44° S the two maps are almost the same, and south of 47° S (the Patagonia class) they are identical.
  - NN keeps a clear hotspot at Aysén (about 45.5° S, the 2007 fjord sequence) and a small one at about 40.7° S in the forearc. GK74 removes both as clusters.
  - Suggested: NN, the more visual in the south.
  - One algorithm for every family (Pablo, 17 Nov), so this choice also sets the in-slab pattern (12 % spread at Calama) and any declustered rates.
  - NN here is Zaliapin and Ben-Zion (2013): a threshold on log10 η from a two-Gaussian mixture (events from 1964), clusters as trees of links below it, the largest event kept. It is not the 2020 random-thinning version.

## Cities (probably, Pablo, 17 Nov)

- **Replace Puerto Williams** with a site close to the Magallanes–Fagnano fault on the Chilean side, around Lago Fagnano (Tierra del Fuego, Timaukel). The site is to be chosen; few people live there. It would show the hazard of the fault itself.
- **Add Punta Arenas** (−53.16, −70.91), to show that the hazard there is practically nil.
- Both need new jobs; nothing is changed in `hazard/config.py` until the sites are fixed (DECISIONS, Hazard runs: 14 cities, 30 Sep).

## Topics for the team

1. **Rate declustering, interface and in-slab:** the largest open item, with a spread of 21 % for the interface and 10 % for the in-slab. The Statistics and In-slab lines of DECISIONS say full catalogue, while the Interface line says "open".
2. **GMM calibration:** the set comes from the GM1 fits. Should the fit use all magnitudes, or large ones only?
3. **Fault Mmax:** is Leonard (2014) alone acceptable, or should other scaling relations be tried?
4. **Fault linkage:** single- against multi-fault moves the total by only 3.7 %, but the jump and secondary-trace levels exist only in multi-fault. Keep both systems at 0.5 / 0.5, or keep multi-fault alone?
5. **Fault database:** A or B (CSN).
6. **Interface b:** does the fit failure at 32–26° S fix the shared b?
7. **GMM truncation:** at what level?
8. **Arteta et al. (2023):** see the note above.

## Also open before the final run

- In-slab nodal planes: mix the B14 distributions per cell (IS), then rerun.
- Lowest level 0.005 g: interface and in-slab fall below it at Puerto Williams; with Punta Arenas and the Fagnano site, extend the levels down in the final run.
- Geodetic branch: why it moves 13 % now against 1.2 % in psha_chile6, to be confirmed by S1.
- The final run is not set up yet (2475 yr, final weights).
