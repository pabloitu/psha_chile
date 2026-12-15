# Rebuild the deck `presentations/261104_catalog_review/pres.tex` (v2)

Work alone until the PDF is finished and checked. Do not ask questions; where something is unclear, take the
most reasonable choice and record it in `presentations/261104_catalog_review/NOTES_v2.md`.

## 0. Setting

- Repo root: `/data/PyCharmProjects/psha_chile`. Python: `conda run -n psha_renta python ...`. No git commands.
- Write only inside `presentations/261104_catalog_review/` (tex, `figures/`, `figs/` for plotting scripts,
  `NOTES_v2.md`). Never modify `results/`, `cat_handler_2/`, `psha_chile6/`, `psha_chile7/` or any catalog.
  Exception: regenerating `psha_chile7/outputs/a2/v3/fig/` from existing results (see 4.3), nothing else.
- First copy the current `pres.tex` to `pres_v1.tex` and `pres.pdf` to `pres_v1.pdf`.
- Background to read before writing (in this order):
  `presentations/261104_catalog_review/EXPLAINER_large_events.md`,
  `psha_chile7/a2/PROJECT_CONTEXT.md`, `MAGNITUDES.md`, `ROUND3.md`, `DEPTHS.md`, `CLASSES.md`, `RECLASSIFY.md`,
  `cat_handler_2/DECISIONS.md` (items 25, 28, 29, 32, 34, 35), `cat_handler_2/params.py`, `cat_handler_2/classify.py`,
  `psha_chile7/FORECAST_v2.md`, `psha_chile7/README_final_tornado.md`, `psha_chile7/TORNADO_final.md`.
- Numbers for the new catalog: `results/cat_handler_2/frozen/2026-11-04/classify.json`,
  `results/cat_handler_2/slides/numbers.json`. CLASSES.md counts are from 3 Nov: do not copy them.

## 1. Audience and writing rules (the previous version failed here)

The audience is a seismologist who co-authored the catalog paper (Cabello et al. 2025) and Ruiz & Madariaga (2018).
He knows subduction seismology, Slab2, CERESIS, ISC-GEM, GCMT, magnitude scales, b-values, completeness and
declustering better than we do. The deck exists to (1) show him the hazard model briefly, (2) show that the GMMs
dominate the uncertainty while catalog decisions matter less, and (3) put the catalog decisions and the magnitude
problem in front of him so he can judge them. Most slides in the catalog part should end in a concrete question
for him.

- No explaining of basics. Never write what GR, b, Mc, Slab2, declustering or a tornado plot is.
- Every bullet carries a fact, a number, a decision or a question. Delete any bullet that only announces,
  summarises or motivates ("we show", "this highlights", "key", "robust", "comprehensive", "importantly",
  "in order to", "it is worth noting"). No closing summary bullets on figure slides.
- At most 4 bullets per slide, normally under 12 words each. Telegraphic style is fine.
- Name things as the code and catalog do, using the display names: interface, Antarctic interface,
  intraslab (code `intra_slab`, slab top < 50 km), intermediate-depth (`slab_deep`, slab top ≥ 50 km,
  median 118 km), Jujuy nest (`deep_nest`), forearc, intra-arc, backarc, Patagonia crustal, outer rise,
  sub-slab, unresolved.
- The in-slab family is called **intraslab** on the slides. It is not "intermediate depth". It holds three
  classes: the shallow intraslab class (slab top < 50 km), intermediate-depth, and the Jujuy nest.
- Questions to him go in a small coloured block titled "Question" (define one `\newenvironment{question}`)
  at the bottom of the slide, one or two lines.
- Facts to verify before the meeting go in `\note{}` (speaker notes), not on the slide.
- Every number on a slide must come from a file listed here or a script you ran. Record the source per slide
  in NOTES_v2.md.

## 2. Layout rules

- 16:9 beamer, keep the CambridgeUS theme, logo and title page. Drop the "Today" block on the outline slide.
- Figures dominate: on figure slides the figure takes at least 60 % of the area, and figure text must be readable.
  Readable means: after rasterising the page at 100 dpi, axis labels are legible. Otherwise crop, choose
  another figure, or regenerate the figure at slide size.
- Prefer `columns` or one centred figure over `textpos`. If you use `\figat`/`\figcap`, nothing may overlap the
  title bar, the text or the footer.
- Same figure heights and alignment on comparable slides (e.g. all source-model slides: text left 35 %,
  figures right).
- New figures: matplotlib, colours and class names from `cat_handler_2/palette.py` (NAME and the colour
  dicts), font size ≥ 9 pt at the size they appear, `dpi=200`, saved into `figures/`, made by scripts in
  `figs/` (short names, few comments).
- Keep the PDF reasonably small: downsample any raster figure over 2 MB to 200 dpi at its slide size.

## 3. Model, results and sensitivity part (slide numbers refer to the old deck)

**Old 2 (outline).** Keep, without the block.

**Old 4, "Inputs and source families". Rewrite.** Keep `tect_faults_slab` on the right. Text: one line per
input and one per family, with numbers.
- Catalog: Cabello et al. (2025), 1513–2022; 64 439 agency rows → 50 214 events after our deduplication
  (numbers.json). Our classification into families (catalog section).
- Interface: Nazca megathrust on Slab2, 10–50 km; full margin or 4 segments; Antarctic interface south of
  46.15°S (one line, details in backup).
- Intraslab: intraslab, intermediate-depth, Jujuy nest; smoothed seismicity.
- Crustal: smoothed background (forearc, intra-arc, backarc, Patagonia) plus faults (Maldonado et al. 2021;
  slip rates Santibáñez et al. 2019), including Magallanes–Fagnano (details in backup).
- Families combined as independent Poisson sources. Check every number against the configs in `psha_chile6/`
  and `psha_chile7/` before writing it.

**Old 5, logic tree. Simplify.** Keep the figure from `gfz_2602` p.37. Replace the table and bullets with
four lines: interface 2 geometries × 2 rates × 3 (a,b) × 4 GMMs; intraslab 4 GMMs; crustal 3 φ × 5 fault MFDs ×
3 fault Mmax × 4 GMMs; GMMs (subduction: AG20, Parker, Kuehn, Montalva 2017; crustal: ASK14, BSSA14, CB14,
CY14; equal weights, Vs30 800 m/s). The old GMM slide (old 13) is deleted, so the GMM names live here. The
figure shows a full/declustered node that the final model does not have: add `\note` and one footnote line
"final model: full-catalog rates".

**Old 6, interface. Turn into two slides: segmentation (a decision for him) and the fits.**
- Slide A, "Interface: segment the margin or not?". The point: help him decide.
  - Figure left: segment geometry (`psha_chile6/outputs/interface/mmin_haz-5.5/figures/s00_geometry.png`,
    cropped to the map if needed). Find the segment boundary latitudes in the interface config and write them.
  - Figure right: new bar chart `figs/seg_effect.py`. Change of PGA at 475 yr from segmentation per city, north
    to south, from `psha_chile6/outputs/hazard/rock800_tornado/_tornado/bars.csv` (axis
    "geometry: segmented", set C). Expected: Copiapó −15 %, Antofagasta −12 %, La Serena −9 %, Concepción −9 %,
    Puerto Montt −6 %, Santiago −5 %, Iquique −3 %, Puerto Aysén +2 %.
  - Bullets: segment Mmax = largest historical event per segment (9.5 in 1960, 9.1 in 1730, 8.5 in 1819 and
    1922, 8.8 in 1877; check the order against the config) versus the full margin with a tapered corner at 9.6.
    The effect in rates: sum of the segments vs full margin at N(≥8) and N(≥9). Recompute from the interface build
    outputs (`psha_chile6/outputs/interface/mmin_haz-5.5/`, or the MFD csv there). October values: N(≥8)
    0.054 vs 0.051/yr, N(≥9) 0.0019 vs 0.0046/yr, so segmentation removes most M≥9 outside the south. Also the
    seismic/geodetic moment ratio per segment, if the build records it (full margin: catalog moment ≈ 98 %
    of geodetic).
  - Question: "Segment or not, and with which boundaries? Is the segment Mmax from history defensible?"
- Slide B, "Interface fits". Choose the clearest 1–2 of: `psha_chile6/outputs/fits/interface_summary.png`,
  `psha_chile6/outputs/fits/interface/seg0_full.png` and `seg1..4`, `psha_chile6/outputs/forecast_slides/
  fc05_fitobs_interface.png`, `fc04_bfloor_interface.png`, `psha_chile6/outputs/interface/mmin_haz-5.5/figures/
  s04_mfd.png`, `s03_b_stability.png`. Look at each image before choosing. Prefer the newest, and one panel per
  segment plus the full margin if legible. Bullets: b and floor of the full margin and segments, from the
  build record. Full-catalog rates are used: declustered b of 0.69–0.73 is inconsistent with the global 0.96
  (Bird & Kagan) (FORECAST_v2 item 7). One footnote: "fits on the catalog of Oct 2026, before the magnitude
  correction".

**Old 7, "Intraslab sources".** Title and naming as in section 1. Bullets only: the three classes with their
counts at M ≥ 5.5 (classify.json: intra_slab 189, slab_deep 814, deep_nest 70); smoothed seismicity; truncated
GR with pooled b; Mmax observed + 0.2; point sources at Slab2 depth. Better figures, chosen by looking at
them: `psha_chile6/outputs/forecast_slides/fc08_maps_intraslab.png`, `fc05_fitobs_intraslab.png`,
`psha_chile6/outputs/fits/intraslab_summary.png`, `fits/intraslab/*.png`. One map plus one fit figure.

**Old 8, crustal background.** Newer and more readable figures: `fc08_maps_crustal.png`,
`fc05_fitobs_crustal.png`, `psha_chile6/outputs/fits/crustal_summary.png`, `fits/crustal/*.png`,
`psha_chile7/outputs/forecast/figures/mc_*` (the completeness study of the crustal classes, Oct). Bullets:
classes and their counts at M ≥ 5.5; crustal depth cap 30 km, Pampean backarc 50 km at 27–33.5°S; background
capped at M 6.0 within 5 km of faults.

**Old 9, crustal faults.** Do not start with the equation: bullets first, equation small at the bottom or
removed. Fix the figure placement: `faults_labeled` and `cr_cap_north` side by side, same height, top-aligned,
no overlap with the text.

**Old 10, 11 (Antarctic interface, Magallanes–Fagnano) and old 13 (GMM slide):** move to the backup, unchanged.

**Results.**
- Old 15 becomes two slides.
  - Slide 1, the map first, full slide. Look for the most recent hazard map in `psha_chile6/outputs/`
    (e.g. `s1/05_hazard.png`, check what it is), `psha_chile5/outputs/report/rock800/`,
    `presentations/260908_esc_istambul/`. If the only map is `haz_faults` (Sep 2026, Vs30 250 m/s), use it with
    that caption, stated plainly.
  - Slide 2: three representative curves, large (each ≥ 6 cm tall), from
    `psha_chile6/outputs/hazard/rock800_final/_report/fr_curves_<city>_PGA.png`: Iquique (interface and
    intraslab), Santiago Centro (intraslab controls), Pucón (crustal controls). One line under each.
- Old 16: delete the table. Replace it with a stacked horizontal bar chart (`figs/shares.py`): share of
  interface / intraslab / crustal in the PGA 475-yr hazard per city, north to south. Annotate the PGA value
  at the end of each bar. Use `rock800_final/_report/fr_summary.csv`; if it splits crustal into background and
  faults, show both. If `fr_shares_period.png` already shows exactly this at PGA, you may use it instead, but
  check readability. Two bullets at most (from the data).
- Old 17 (map) is replaced by the map slide above.

**Sensitivity.**
- Old 19, overview tornado: keep (`paper_overview.png`). Rewrite the bullets with numbers from `bars.csv` /
  `summary.txt` in `rock800_tornado/_tornado/`.
- Old 20: more cities. Two slides with three cities each, from `_tornado/paper_<city>.png`: Iquique, Copiapó,
  Santiago Centro | Valparaíso or La Serena, Concepción, Puerto Montt. Under each panel, one line: the largest
  GMM row and the largest catalog row with their % (compute from bars.csv, set C).
- Keep the message of this section in one line on the first tornado slide: GMMs are the largest term (in-slab
  up to 27 %, interface 21 %, crustal 14 %); catalog-driven rows ((a,b), floors, completeness, segmentation)
  stay below about 15 %. Verify these numbers.

## 4. The catalog section (new, the core of the meeting)

Build it from the files below. Each item is one slide unless stated. Figures in brackets are candidates: open
them and use the most readable.

### 4.1 Catalog and large events

1. **"From Cabello et al. (2025) to our catalog"** [`results/cat_handler_2/slides/01_pipeline.png`]. Numbers
   (numbers.json): 64 439 agency rows → 50 214 events; 22 % of rows were duplicates across agencies; 7 937 events
   north of the domain dropped; 5 456 Potin relocations; 2 546 default depths refilled. Frozen catalog
   2026-11-04 (sha 27e584a2). Families at M ≥ 5.5 (classify.json): interface 1 048, intraslab 1 075, crustal
   144, excluded 413.
2. **"Large earthquakes: three eras, three sources"** [`psha_chile7/outputs/a2/checks_1104/c1_map_m7.png`,
   `results/cat_handler_2/slides/11_large_events.png`, `06_map_families.png`]. The eras table of the explainer
   (1513–1899 CERESIS-GEM, depths assigned; 1900–1963 ISC-GEM, mostly default depths; 1964 on GCMT).
3. **Great events, two slides (before 1900 / from 1900).** Generate the tables with `figs/great_table.py` from
   `results/cat_handler_2/catalog_marked.csv`: rows with `great == 1` and a non-empty `label`. Columns: date,
   label, Mw, lat, lon, class (display name), Mw source (`mag_ref`), class source (`class_ref`). Write them to
   `great_pre1900.tex` / `great_post1900.tex`, `\scriptsize` booktabs, and `\input` them. The definition of
   "great" goes in the slide subtitle: interface M ≥ 8.0, intraslab M ≥ 7.6, crustal M ≥ 6.0. Each row's
   `note` goes into `\note{}`, not on the slide.
4. **"Historical events are classified by position, not depth".** From the explainer: over a slab top shallower
   than 65 km with no mechanism → interface (36 of 41 historical interface events); over a deeper slab →
   unresolved (1687 M7.2, 1850 M7.0, 1870 M7.4); Ruiz & Madariaga overrides where they disagree (Santiago 1647 →
   intraslab, Pica 1768 → intermediate-depth, 1879 and 1949 → Patagonia crustal). Question: the 12 pre-1900
   CERESIS events carry depth status `free` with round CERESIS depths (88.4, 64.5, 47.9 km) and so decide
   classes (1715, 1716, 1782, 1692 → intermediate-depth; 1894, 1861 → backarc). Treat all pre-1900 CERESIS depths
   as assigned? `psha_chile7/outputs/a2/checks_1104/a_ceresis_*.csv` holds the check made today: report what it
   says.

### 4.2 Classification and depths

5. **"Classification rules"** [`psha_chile7/outputs/a2/classes/K1_classification_space.png`,
   `results/cat_handler_2/slides/07_map_decisions.png`, one cross-section from `slides/sections_slide/`].
   Read `classify.py` for the rule order and write it as a compact numbered list or diagram, with the thresholds
   from `params.py`: interface if slab top < 50 km (65 km for unknown depths before 1964); crustal cap 30 km
   (Pampean backarc 50 km, 27–33.5°S); forearc to 70 km; nest box; outer rise; mechanism cone. Trusted depths
   decide by depth, unknown depths by position. Counts per class from classify.json.
6. **"What was changed on 4 Nov, and what is still open"** [`slides/08_counts_old_new.png`, `09_moves.png`,
   `K2_excluded_by_rule.png`, `K3_triple_junction.png`]. DECISIONS 35: Antarctic rules extended to 46.15°S
   (+7 events), unknown-depth arc events with no slab beneath → intra-arc (+28), Pampean cap 50 km (+135 backarc).
   Open: 2 434 unknown-depth events are interface only because the slab top beneath them is < 50 km (367 of them
   M ≥ 5.5, 198 M ≥ 6; rule `unk_nomech`, see `class_rule_counts.csv`); 3 332 unresolved events (296 M ≥ 5.5) enter
   no fit. Question about both.
7. **"Depth status"**: a table with all seven statuses, their meaning, share of events (numbers.json:
   free 50.2 %, relocated_cabello 22.3 %, fixed 10.9 %, relocated_potin 10.9 %, filled 5.1 %, assigned 0.6 %,
   missing ~0) and whether the classification trusts them (trusted: relocated_cabello, relocated_potin, free,
   filled; unknown: fixed = agency default, missing, assigned = historical). Check the definitions in
   `cat_handler_2` before writing. [`slides/03_depth_status.png` or `checks_1104/c2_depth_status.png`]
8. **"Default depths: the sources are exhausted"** (DEPTHS.md). 2 526 filled from another agency, Potin or
   GCMT; 2 525 remain in the fitted families, 2 383 of them interface, 336 with M ≥ 5.5; they are teleseismic
   defaults (USGS 33/35 km, ISC 35/0/10/33 km, ISC-GEM 15–35 km). Re-matching without a magnitude limit finds a
   free depth for 117 (4.6 %). Next source: ISC-EHB. A cheap sensitivity: move the 336 to intraslab and refit.
   Question: which of the two, or both?

### 4.3 Magnitudes: problem, correction, effect on the fits

Source: `psha_chile7/a2/MAGNITUDES.md` (read all of it), figures `psha_chile7/outputs/a2/homog/annex/A1–A7`,
`outputs/a2/mag/M3_source_mix.png`, `outputs/a2/v3/fig/`, tables `outputs/a2/v3/compare_floors.csv`.
`v3/fig/*.png` are older than `v3/real_fits.csv` (rerun on the 2026-11-04 freeze). Find in `run2.py` /
`report2.py` the step that only redraws figures from existing results. If there is one, run it with
`A2_TAG=v3` and the catalog from MAGNITUDES.md. If redrawing needs a full refit, do not run it: use the old
figures and add `\note{figure from the 3 Nov freeze}`.

9. **"The same earthquake gets a different Mw depending on the agency row"** [A1 + `M3_source_mix.png`].
   23 710 matched events (time and distance only; control shifted by 1 h: 13 matches). Same event: NEIC mb Mw
   0.3–0.5 above ISC mb Mw, 0.3–0.4 above CSN ML Mw; CSN Mc 0.6 below NEIC mb. The agency that sets the magnitude
   changes with time and size, so the offsets turn into completeness steps and a b that changes with the floor.
10. **"Four causes"**: (1) the NEIC mb values in the file are 1.03·mb + 0.28, not Table 3 eq. IV
    (1.04·mb − 0.02): +0.3 for all 15 500 rows; an independent fit to GCMT reproduces the published equation
    within 0.08. (2) ISC mb saturates: −0.37 to −0.40 against GCMT at Mw 5.5–6.5. (3) Md, Mc and unspecified m are
    taken as Mw: off by 0.2–0.6. (4) Heaping: the ML slope 0.80 piles events into every fourth 0.1 bin.
    [`A2_corrections.png`]. Symptom: in Cabello's catalog the 1964–1999 network records more intraslab-family
    M ≥ 5.5 per year (11–12) than the modern one (9.4) [A7]. Wording for (1): neutral, he is a co-author. Present
    it as "file vs paper", with the question "Which relation produced the NEIC mb rows?". `\note`: Pablo checks
    Table 3 of the paper by hand before the meeting.
11. **"Targeted correction: keep what validates, fix what fails"**: the table of MAGNITUDES §3 (scale, rows,
    action, check) in 5 rows, plus dithering. Then the validation table of §4 (Cabello vs corrected), shortened to
    the 5 most telling rows.
12. **"b no longer depends on the floor"** [`A6_b_floor_before_after.png`]. Table: interface 1.05–1.13 (was up to
    1.25 at M5.2); intraslab 1.25–1.35 (1.6–1.75); intermediate-depth 1.17–1.28 (2.0). Table-free b-positive
    since 2000: 1.06 / 1.10 / 1.14.
13. **"Rates: N(M≥6) unchanged, N(M≥7) of the intraslab family ×1.5–2.5"**. The table of MAGNITUDES §5 (class,
    floor, b range, N(≥6), N(≥7), shape test), from `v3/compare_floors.csv`. Rename the classes to display names.
    New figure `figs/mfd_before_after.py`: for interface, intraslab and intermediate-depth, observed cumulative
    annual rates and the fitted GR at floor 5.5, Cabello (`v2/real_fits.csv`) against corrected
    (`v3/real_fits.csv`), one method combination (C4/B2 if present, otherwise the most common one). State it on
    the slide. If the fit tables do not contain what the figure needs, skip the figure and keep the table.
    One line: the hazard model has not yet been rerun with the corrected catalog.
14. **"Completeness in time"** [`v3/fig/C1_real_mc_by_period_raw.png`, `A7_rates_per_period.png`]: the spread
    across the eight Mc estimators shrinks (interface 1980–99: 3.7 → 1.6; 2000–06: 2.8 → 0.8; intermediate-depth
    2000–06: 2.4 → 0.4). Not fixed: 2007–2013 (short-term incompleteness after Maule and the Iquique sequence)
    and before 1980.
15. **"What the correction does not fix"**: interface b falls from ~1.05 to 0.8 between M5.5 and 6.5 on GCMT
    magnitudes (taper or completeness of the early periods?); intermediate-depth still fails the shape test,
    driven by 1900–1963 M ≥ 6.4 (CERESIS, ISC-GEM, unmodified); intra-arc; absolute Mw at M4–4.5 only to ±0.2
    (CSN Mw vs USGS Mw differ by 0.3); CSN ML stays 0.3 above ISC mb for the same events.

### 4.4 Closing

16. **"Known issues in the catalog"**: 47 missed duplicate pairs at M ≥ 5.5 at 50–90 km (e.g. Arauco 2011
    ids 96047/96048, San Juan 2021 205471/205472); 2014-04-01 23:58 M7.0, 11 min after Iquique (real event or
    GCMT sub-event?); Pica 1768 M7.7 is a lower bound; Valdivia 1960 foreshock time and longitude assumed.
17. **"Questions for you"**: one slide collecting all questions of the deck, numbered, each one line.
18. Thank-you slide: keep it.

Backup: keep the existing backup slides and add Antarctic interface, Magallanes–Fagnano, the GMM slide,
the M ≥ 7 tables of the explainer (names only where they exist), `v3/fig/C4_real_forest_n6.png`,
`C6_real_zones_raw.png`, `A3_synthetic_selection.png`, `A4_relations_vs_cabello.png`, `A5_change_per_event.png`,
two cross-sections from `slides/sections_slide/`.

## 5. Compile and check (do not skip)

1. `latexmk -pdf -interaction=nonstopmode pres.tex`. Zero errors; fix every overfull box > 5 pt that is
   visible.
2. `pdftoppm -r 80 -png pres.pdf check/p` and look at every page image yourself. For each page confirm:
   nothing overlaps; nothing runs off the slide; figure text is legible; no figure is smaller than it needs to be;
   the title matches the content. Fix and repeat until clean.
3. Reread all slide text against section 1. Delete any bullet that carries no fact, number, decision or question.
4. Cross-check every number in the catalog section against its source file and list the sources per slide in
   NOTES_v2.md.
5. NOTES_v2.md also lists: choices made without asking, figures you could not find or regenerate, anything to
   verify by hand (at least: the NEIC mb Table 3 check; the CERESIS free-depth list; which hazard map was used).
6. Finish with the page count, the PDF size, and the NOTES_v2.md summary.
