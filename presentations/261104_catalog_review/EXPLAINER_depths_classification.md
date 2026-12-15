# Catalog explainer, part 2: depth status and classification rules

Catalog: `results/cat_handler_2/frozen/2026-11-04/catalog.csv` (sha256 27e584a2…, 50 214 events M > 3.9, south of
17°S). Code: `cat_handler_2/prepare.py` (depth status), `cat_handler_2/classify.py` and `params.py` (classes).
All counts in this file were computed on the frozen catalog on 4 Nov.

## 1. Depth status

### 1.1 How an event's depth is chosen (prepare.py, step `locate`)

1. **Dedup.** Rows of different agencies that describe one earthquake form a group, and the group becomes one
   event. The location row is chosen by LOC_PREF: a CSN row relocated by Cabello first, then ISC-GEM, ISC, USGS,
   CSN, GCMT and CERESIS-GEM.
2. **Status of that depth.** Each event gets the first status that applies:
   - `relocated_cabello`: the row is one Cabello took from Potin's relocation.
   - `assigned`: Cabello's `obs_depth` field is set, i.e. a historical depth assigned by CERESIS
     (DECISIONS 13).
   - `missing`: no depth.
   - `fixed`: the depth equals one of the agency's default values, or CSN reports a zero depth error.
   - `free`: everything else.
3. **CSN rows not relocated by Cabello** take Potin's location and depth when a Potin event not used by
   Cabello matches one to one (5 s, 30 km, |dM| ≤ 1): `relocated_potin`.
4. **Refilling `fixed` and `missing`.** The first source that works:
   - another row of the same group with a free depth (its location and depth);
   - Potin (10 s, 50 km, location and depth);
   - a GCMT centroid that GCMT solved for (FREE depth type; depth only).

   A refilled event gets status `filled`.
5. **GCMT-located events** take the ComCat location (`GCMT_TO_ANSS`). If ComCat's depth is not a USGS default,
   that depth becomes the event depth with status `free`.

**Default depths (`FIXED_DEPTHS`, config.py)** were found as spikes in each agency's depth histogram: an
integer depth with at least 30 rows and 5× the median of its neighbours (±3 km).

| agency | default depths (km) |
|---|---|
| ISC | 0, 10, 33, 35, 100, 150, 169, 181, 195, 200, 222, 250, 251, 262 |
| USGS | 0, 5, 10, 33, 35, 100, 150, 200 |
| ISC-GEM | 15, 20, 25, 30, 35 |
| GCMT | 12, 15 |
| CSN | 0, 10, 150, 200, 220, 230, and any depth with error 0 |
| CERESIS-GEM | **none listed** (see 1.4) |

### 1.2 What each status means and whether the classifier trusts it

| status | meaning | events | M ≥ 5.5 | trusted |
|---|---|---|---|---|
| free | agency depth, not at a default value | 25 306 (50.4 %) | 1 761 | yes (interface band ±15 km) |
| relocated_cabello | Cabello's CSN rows relocated by Potin | 11 224 (22.4 %) | 101 | yes (band ±11 km) |
| relocated_potin | CSN rows we matched to Potin | 5 456 (10.9 %) | 52 | yes (band ±11 km) |
| fixed | agency default depth, not refilled | 5 416 (10.8 %) | 483 | **no** |
| filled | default or missing depth replaced (group, Potin or GCMT) | 2 526 (5.0 %) | 48 | yes (band ±15 km) |
| assigned | CERESIS historical depth (obs_depth) | 284 (0.6 %) | 233 | **no** |
| missing | no depth (the two R&M additions) | 2 | 2 | **no** |

`UNKNOWN_DEPTH = fixed, missing, assigned`. An event with an unknown depth is classified by **position**
(slab-top depth below the epicentre, the arc polygon, the trench) and its mechanism. It never goes through a
depth test.

### 1.3 By era (M ≥ 5, `checks_1104/c2_depth_status_m5.csv`)

| era | relocated (Cabello + Potin) | free | filled | fixed | assigned | missing |
|---|---|---|---|---|---|---|
| before 1900 | 0 | 15 | 0 | 0 | 103 | 1 |
| 1900–1963 | 0 | 396 | 0 | 207 | 174 | 1 |
| 1964–1999 | 0 | 3 288 | 218 | 743 | 0 | 0 |
| 2000 on | 964 | 2 592 | 170 | 406 | 0 | 0 |

Relocations exist only from 2000 on. Before 1964, half the M ≥ 5 events have no usable depth.

### 1.4 Points to verify (depths)

1. **CERESIS-GEM depths with status `free`: 266 events, 107 of them M ≥ 6.** CERESIS has no entry in
   FIXED_DEPTHS, so every CERESIS depth without `obs_depth` counts as real.
   - **Before 1900: 15 events.** Their depths repeat the round CERESIS values (88.4, 64.5, 47.9 km). Today's
     check (`checks_1104/a_ceresis_free_to_assigned.csv`) set them to assigned. Six would change class, all to
     unresolved: 1692, 1715, 1716 and 1782 (intermediate-depth now), 1861 and 1894 (backarc now).
   - **1900–1963: 251 events, not yet checked.** 105 of the 266 sit at round values (100, 150, 200, 33, 30 and
     20 km are the most common), with locations rounded to 0.5°. They decide classes: 134 of the 266 are
     intermediate-depth, mostly by these depths (e.g. 1929 M7.5 at 100 km, 1931 M6.8 at 150 km, 1956 M6.8 at
     100 km).
   - This connects to ROUND3, which found that the intermediate-depth shape test fails because of excess
     1900–1963 events of M ≥ 6.4, the historical magnitudes. Whether those depths are measured (ISS-era)
     or CERESIS estimates is a question for the seismologist.
   - Candidate rule: CERESIS depths at round values count as unknown. Its effect has not been run.
2. **Defaults that remain** (DEPTHS.md): 2 557 events in the fitted families have an unknown depth, 441 of
   them M ≥ 5.5. By family: interface 2 503, crustal 34 (all by hand or the no-slab arc rule), in-slab 20.
   Re-matching without a magnitude limit finds a free depth for only 117. ISC-EHB is the next source.

## 2. Classification rules

### 2.1 Principle

- One class per event, from its position against Slab2 (top depth and thickness at the nearest node within
  15 km), the intra-arc polygon, the trench, and the focal mechanism.
- Rules are tested **in order**, and the first match decides (`cls_rule` names it). Then come the hand
  decisions (`class_overrides.csv`, 18 rows: rule `override`, with the rule's own class kept in `class_auto`).
- The family follows from the class (`params.FAMILIES`):
  - interface: slab_interface, antarctic_interface;
  - intraslab ("in-slab" in the code): intra_slab, slab_deep, deep_nest;
  - crustal: forearc, intraarc, backarc, patagonia_crustal, unclassified;
  - everything else is excluded: outer_rise, sub_slab, unresolved.
- A crustal class needs a **trusted depth ≤ 30 km**, or ≤ 50 km east of the arc over the Pampean flat slab
  (27–33.5°S). Unknown depths never become crustal where a slab exists. The only exceptions are Cabello's
  "Crustal" remarks, the hand decisions, and `arc_unk_noslab`.

### 2.2 Thresholds (params.py)

| parameter | value | role |
|---|---|---|
| IF_MAX_TOP | 50 km | the interface exists where the slab top is shallower |
| IF_TOL | ±11 km (relocated), ±15 km (free, filled) | half-width of the interface band around the slab top |
| IF_MECH_MAX_TOP, MECH_EXTRA | 65 km, +10 km | an interface-like mechanism extends the interface deeper and wider |
| interface-like mechanism | a nodal plane within 35° of the slab, slip within 90° of the convergence azimuth 78° | `cone` rules |
| IF_MAX_TOP_HIST | 65 km | reach of the unknown-depth rule for assigned depths, and for default depths before 1964 (EARLY_YEAR) unless the default is > 70 km |
| CRUSTAL_MAX_Z | 30 km | crustal cap |
| PAMPEAN_MAX_Z | 50 km, 27–33.5°S, east of the arc | crustal cap over the flat slab |
| DEEP_TOL | 15 km | slab_deep from 15 km above the slab top where the top is ≥ 50 km |
| FOREARC_MAX_Z | 70 km | above a deep slab and deeper than this: slab_deep (mislocated), never crustal |
| PRE_YEAR | 1930 | intra_slab before 1930 → interface (old depths) |
| Jujuy nest | 0.8° around 24.0°S 66.9°W, 170–320 km | deep_nest |
| SOUTH_LAT, SLAB_GAP_LAT | 46.15°S, 44°S | Antarctic-plate rules south of the triple junction, and in the gap where Slab2 ends |
| PAT_WIDTH_KM, PAT_MAX_Z | 150 km, 60 km | antarctic_interface band landward of the Antarctic trench |

### 2.3 The rules in order, with counts (2026-11-04)

| # | rule | condition | class | events | M ≥ 5.5 |
|---|---|---|---|---|---|
| 1 | remark | Cabello flags "Crustal" | forearc / intraarc | 12 | 10 |
| 2 | nest | inside the Jujuy nest, trusted depth | deep_nest | 3 249 | 70 |
| 3 | pat_outer | south, seaward of the Antarctic trench | outer_rise | 3 | 2 |
| 4 | pat_interface | south, ≤ 150 km landward of it, ≤ 60 km or unknown depth | antarctic_interface | 48 | 17 |
| 5 | pat_crustal | south, trusted depth ≤ 30 km | patagonia_crustal | 32 | 1 |
| 6 | pat_deep | south, the rest | unresolved | 61 | 7 |
| 7 | outer_rise | seaward of the Nazca trench | outer_rise | 1 413 | 82 |
| 8 | arc_below | in the arc polygon, below the plate (top + thickness) | sub_slab | 415 | 15 |
| 9 | arc_slab | in the arc, trusted depth ≥ slab top − 15 km | slab_deep | 8 548 | 424 |
| 10 | arc_crustal | in the arc, trusted depth ≤ cap | intraarc | 853 | 20 |
| 11 | arc_noslab | in the arc, no slab, trusted deep | unresolved | 5 | 0 |
| 12 | arc_unk_noslab | in the arc, no slab, unknown depth | intraarc | 28 | 5 |
| 13 | backarc | east of the arc, trusted depth ≤ cap | backarc | 1 036 | 61 |
| 14–15 | no_slab, no_slab_deep | no Slab2 node within 15 km | unclassified / unresolved | 0 / 1 | 0 / 1 |
| 16 | below | below the plate | sub_slab | 374 | 21 |
| 17 | cone | top < 65 km, interface-like mechanism, within band + 10 km | slab_interface | 879 | 366 |
| 18 | band_forearc | top < 50 km, above the band | forearc (unresolved if > 30 km) | 2 029 | 19 |
| 19 | band_intraslab | top < 50 km, below the band | intra_slab | 3 743 | 135 |
| 20 | band_mech | top < 50 km, inside the band, non-interface mechanism | forearc above top, else intra_slab | 142 | 54 |
| 21 | band_nomech | top < 50 km, inside the band, no mechanism | slab_interface | 14 233 | 251 |
| 22 | deep_slab | top ≥ 50 km, depth ≥ top − 15 | slab_deep | 6 889 | 344 |
| 23 | deep_above | top ≥ 50 km, above that but > 70 km | slab_deep | 224 | 46 |
| 24 | deep_forearc | top ≥ 50 km, shallow (≤ cap) | forearc | 252 | 7 |
| 25 | deep_mid | top ≥ 50 km, between the cap and 70 km | unresolved | 627 | 48 |
| 26 | unk_cone | unknown depth, top < 65 km, interface-like mechanism | slab_interface | 44 | 37 |
| 27 | unk_normal | unknown depth, top < 50 (65), normal mechanism | intra_slab | 4 | 2 |
| 28 | unk_mech | unknown depth, top < 50 (65), other mechanism | intra_slab | 14 | 11 |
| 29 | unk_nomech | unknown depth, top < 50 (65), no mechanism | slab_interface | 2 434 | 367 |
| 30 | unk_deep | unknown depth, deeper slab or none | unresolved | 2 602 | 237 |
| – | pre_year | intra_slab before 1930 | slab_interface | 2 | 2 |
| – | override | class_overrides.csv | as decided | 18 | 18 |

Final classes (events): slab_interface 17 600, slab_deep 15 664, intra_slab 3 869, unresolved 3 329,
deep_nest 3 249, forearc 2 293, outer_rise 1 416, backarc 1 036, intraarc 885, sub_slab 789,
antarctic_interface 48, patagonia_crustal 36. Families at M ≥ 5.5: interface 1 048, intraslab 1 075, crustal 144,
excluded 413.

Median depths: slab_interface 27 km, intra_slab 49 km, slab_deep 118 km, deep_nest 203 km, forearc 9 km,
intraarc 8 km, backarc 16 km.

### 2.4 Display names (palette.NAME), and why two "intraslab" words

- **intraslab family** = the three in-slab classes together.
- **intraslab class** (`intra_slab`) = below the interface band where the slab top is < 50 km: the shallow
  in-slab events under the coast (median depth 49 km).
- **intermediate-depth** (`slab_deep`) = where the slab top is ≥ 50 km, plus the arc events at or below the slab
  (median 118 km).
- **Jujuy nest** (`deep_nest`).

On slides, use "intraslab family" and "intraslab class" explicitly when both appear.

### 2.5 What changed on 4 Nov (DECISIONS 35)

- **Antarctic rules in the Slab2 gap** (44°S to 46.15°S, outside the arc, no slab node): +7
  antarctic_interface.
- **Unknown depth in the arc with no slab beneath** → intraarc (rule arc_unk_noslab), not unresolved: +28.
- **Pampean crustal cap of 50 km**: +135 backarc.
- **Renames:** deep_unknown → sub_slab, patagonia_interface → antarctic_interface.

### 2.6 Where classification is weakest (questions for the seismologist)

1. **unk_nomech: 2 434 interface events (367 M ≥ 5.5) with no usable depth and no mechanism.** They are
   interface only because the slab top under the epicentre is < 50 km (65 km for historical and pre-1964
   events). Some are surely intraslab or forearc. This is about a third of the interface events of M ≥ 5.5.
2. **unk_deep: 2 602 unresolved (237 M ≥ 5.5).** Unknown depth over a slab top ≥ 50 km. They enter no fit
   (DECISIONS 22, 25); the fits treat them as a sensitivity.
3. **deep_mid: 627 unresolved (48 M ≥ 5.5).** Trusted depth of 30–70 km over a deep slab: lower crust or
   mislocated in-slab?
4. **band_nomech: 14 233 interface events (251 M ≥ 5.5)** are interface by depth alone: within ±11–15 km of the
   slab top, without a mechanism.
5. **CERESIS depths with status free** (section 1.4): they decide intermediate-depth and backarc classes before
   1964.
6. **Pampean cap at 50 km** (Smalley et al. 1993; Alvarado et al. 2009): is 50 km right, and is 27–33.5°S the
   right span?
