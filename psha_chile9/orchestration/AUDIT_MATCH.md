# AUDIT_MATCH: a blind audit of the merged catalogue (orchestrator, 13 Dec)

Pablo, 13 Dec: "me gustaría demasiado hacerle un audit al catalog merge algorithm. Solo un audit a ciegas del catálogo merged ... sería terrible que tenga las tasas infladas por no mezclar dos fuentes de información."

A **new** session. Blind means: judge the merged catalogue by its output against the source catalogues and independent references, with methods of your own. Do not read `src/psha9/catalog/match.py`, the catalogue notes (`docs/methods/CATALOGUE.md`), `orchestration/CAT*.md` or the review files before your report is written. You may read the column descriptions of the output tables and the list of source files.

## Brief AUDIT_MATCH_01

**Inputs (read only):**
- The source catalogues in `data/raw/catalog/` (each agency or compilation as delivered).
- The merged and classified catalogue of the final run: `runs/catalog/cat-34` (merged), `cat-35` (classified, with class weights and Mw).
- The completeness table of the final run: `runs/stats/stats-18/` (the periods the rate fits use).

**Questions, in order of what they do to the rates:**
1. **Missed merges (inflate rates).** One earthquake kept as two or more events.
   - Take independent single-event lists as anchors: ISC-GEM (from 1904), GCMT (from 1976), ComCat. For every anchor event of Mw ≥ 4.5 in the domain, count the merged events within a window you choose and justify (time and distance, widened for large events and for old ones). More than one is a candidate duplicate; none is a candidate miss.
   - Without anchors: every pair of merged events with Mw ≥ 4.5 both, closer than your window. Decide for each from its source records (shared agency event ids, the same origin in two compilations, magnitude and depth): one earthquake, two, or unclear. Aftershocks seconds apart can be real; say how you tell them apart.
   - Historical events (before 1964): the same earthquake entered twice by two compilations (different date conventions, local vs UTC time, rounded coordinates).
2. **Wrong merges (deflate rates).** Two real earthquakes merged into one: merged events whose source records disagree in time, place or magnitude beyond their errors.
3. **Rate effect.** For every candidate (1 and 2), its class weights and Mw; then the change in the weighted counts that the fits use, per class and for the interface margin, at Mw ≥ 5, 6, 7 and 8, inside the completeness periods of `stats-18`. That is the number Pablo needs: how much of each rate could be a matching error.

**Method rules:**
- Your windows and criteria are written before you look at the result they give, with a reason (a published offset study, the location errors of the agencies, or a measured distribution of offsets between independent catalogues). If you change one after seeing a result, say so.
- Every candidate in a table: ids, source records, your call, the reason, the weights.
- Count the clear cases and the unclear ones apart; never resolve an unclear one by guessing.
- No change to code, configs, data or runs. Trials in `trials/audit_match/`.

**Report:** `orchestration/AUDIT_MATCH.md`, under "Report AUDIT_MATCH_01", with the headings of `CLAUDE.md`. First lines: the rate effect per class at Mw ≥ 5 and ≥ 6, clear and unclear apart. Only after the report: compare your list with the record of the hand review of 17 Nov (psha_chile8 `catalog/A6/duplicates_2026-11-17.md`, `data/raw/catalog/manual/duplicates.csv`) and say which of your candidates it already decided.

## Report AUDIT_MATCH_01

**Rate effect of the matching errors found** (counts as the stats-18 fits use them: cat-35 weights, stats-18 units and completeness, Mw-error factor; shown as the change of the observed cumulative rate; "+" means the rate is too low now because of a wrong merge, "−" means it is too high because of a duplicate):

| class (fit units) | Mw ≥ 5 clear | Mw ≥ 5 unclear | Mw ≥ 6 clear | Mw ≥ 6 unclear |
|---|---|---|---|---|
| interface (margin unit) | 0 | +0.03 % (W4) | 0 | +0.29 % (W4) |
| in-slab (3 units) | 0 | 0 | 0 | 0 |
| crustal (4 areas) | 0 | −0.23 % (M5, wider check only) | 0 | 0 |

At Mw ≥ 7 the only non-zero figure is interface unclear, +2.7 % (W4); at Mw ≥ 8 everything is 0. No clear matching error changes any fitted rate. The few clear errors are outside the fit units or below Mw 5. Outside the fit units: outer rise has one clear duplicate at Mw ≥ 5 (M1, 1986; outer rise has 270 weighted events since 1964) and one unclear crossing (W3, 2025). The crustal "outside" area has one unclear duplicate of Mw 6.1 (M2, 2025). The merged catalogue shows no sign of rates inflated by sources left unmerged: I found no case where an earthquake is kept twice inside a fit unit.

### Done

Method, written before any result in `trials/audit_match/PREREG.md` (13 Dec 00:35; changes made after seeing results are listed under "Rule changes" below):

1. **Windows from a measured offset distribution.** Pairs of origins that ISC itself grouped into one event (ISC prime against GUC, NEIC, GCMT, EHB, ISC, CENT, ISS, BCIS origins; 50 154 pairs, events with M ≥ 4.5). Window = max(2 × q99, 10 s / 30 km) by epoch and size:

   | epoch | M < 6.5: T, D | M ≥ 6.5: T, D |
   |---|---|---|
   | 1904–1963 | 49 s, 1067 km | 60 s, 1663 km |
   | 1964–1975 | 15 s, 236 km | 10 s, 103 km |
   | 1976–1989 | 19 s, 189 km | 45 s, 159 km |
   | 1990–2009 | 20 s, 229 km | 45 s, 419 km |
   | 2010–2026 | 14 s, 128 km | 82 s, 161 km |

   Before 1904: 400 days and 500 km, both Mw ≥ 7, decided by hand. The 1904–1963 distances are large because the ISS and early ISC locations scatter. GUC origins have the longest tail after 1964 (q99 327 km and maximum 946 km in 1990–2009), and the window cuts 0.1 to 0.3 % of same-event pairs (figure below).
2. **Keys that need no window.** ISC event id: ISC-GEM, ISC and csn_isc carry it, and ComCat's `iscgem…` ids too; ISC-EHB records map to it through their origin id. GCMT, ComCat and CSN records map through an identical ISC origin (≤ 1 s, ≤ 10 km): 2786 of 2787 GCMT, 42 406 of 43 385 ComCat, 10 513 of 55 537 CSN. Across 86 671 ISC events, **2** are split over two merged events (both found below as M1 and W3); every other ISC event sits whole in one merged event.
3. **Anchor test** (Mw ≥ 4.5, epicentre in the box; merged events in the window with Mw ≥ anchor Mw − 1):

   | anchor | anchors | none in window | one | two or more |
   |---|---|---|---|---|
   | ISC-GEM (from 1904) | 3744 | 3 | 3732 | 9 |
   | GCMT (from 1976) | 2785 | 4 | 2776 | 5 |
   | ComCat (without its ISC-GEM copies) | 14 940 | 310 | 14 594 | 36 |

   Every "two or more" went to the pair calls below. The misses are not matching errors. In 28 cases the matched event's chosen location lies just outside the box (15.4–15.5° S, west of 80° W, south of 58° S) and it is in `outside_box.csv`. 212 are ComCat Md ≥ 4.5 events of 1991–2001 that the catalogue holds without an Mw (`no_mw`). The rest are held by an event whose Mw is more than 1 lower, or whose chosen origin lies beyond the window.
4. **Pair test.** Every pair of merged events both Mw ≥ 4.5 within the window (27 pairs), plus the anchor pairs, the split ISC events, every 1904–1963 pair both Mw ≥ 6 within 36 h and 300 km (94 pairs; 15 near a whole number of hours, 4 h 42 min 45 s or a day), the 10 pairs before 1904, and two added checks. The first added check takes events whose every origin is local (CSN, Potin, GUC; 99 events of Mw ≥ 4.5) against any event of Mw ≥ 4.5 within T at any distance. The second doubles the windows and widens the local check to 120 s. In total **199 pairs**. Calls:
   - **two earthquakes: 190.** A single-event list holds both: ISC-GEM in 102 pairs (all 94 of 1904–1963), ISC's own hypocentre in 72, ComCat in 48 (several lists in most pairs). These are mostly aftershocks seconds apart: Valparaíso 1985, Arequipa 2001, Maule 2010, Iquique 2014, Illapel 2015. The 1993-05-24 doublet (Mw 6.8 and 7.0, 5 s apart) is listed twice by ISC-GEM and Centennial too.
   - **one earthquake: 1** (M1). **two with crossed records: 1** (W3).
   - **unclear: 7** pairs, which are 4 candidates (M2, M3, M4, M5).
5. **Wrong merges.** 164 merged events of Mw ≥ 4.5 were screened. 25 have one source twice (W1), 117 have a member record beyond the window (W2), 9 have Mw-type magnitudes more than 1.0 apart, and 36 hold two ISC ids. Calls: **not wrong 159**. Of these, 138 have all keyed records in one ISC event. 19 join two unreviewed ISC copies of one earthquake (2025–26; 0–2 s apart, ComCat, CSN and GCMT list one). 4 have a duplicate inside the source itself (Potin, ComCat, CSN). 1 is RM2018 "Mejillones 1994" dated 12 Oct, which is 10 Dec with day and month swapped. The rest are **wrong 2** (W1, W2) and **unclear 3** (W3, W4, W5). The 9 magnitude spreads are all one agency's odd value inside one ISC event. RM2018 gives dates only, so its time offsets up to a day are expected.
6. **Counting.** My count reproduces `stats-18/fmd_counts.csv`: interface 1725.0 against 1723.0, crustal 344.1 against 340.2, backarc exact. The in-slab units come out 3–5 % high, for a reason I did not chase; no in-slab candidate reaches Mw 5. The factor the fits apply is exp(−½(β σ)²), β = 0.95 ln 10, σ = `mw_sigma`; it reproduces `sigma_kinds.csv`.

**Candidates that are not "two" / "not wrong"** (full tables: `trials/audit_match/candidates_missed.csv`, `candidates_wrong.csv`):

| id | merged events | Mw | source records | call | reason | weights |
|---|---|---|---|---|---|---|
| M1 | cl19861128203448 (extra copy), cl19861128203450 | 5.3, 5.2 | A: ComCat usp00030fh (hrv Mw 5.3). B: ISC-GEM 482545, ISC 482545, GCMT B112886A, ComCat iscgem482545 | **one, clear** (after rule R4) | ISC event 482545 holds A's NEIC origin; A's hrv Mw 5.3 is the Harvard CMT of B (GCMT 5.22); 2.6 s, 151 km | outer rise 1.0 both (45.7° S) |
| M2 | cl20250704154739 (extra copy?), cl20250704154747 | 6.1, 5.6 | A: GUC-only ISC event 646809689 (ML 6.1, stated error 92 km, unreviewed). B: ISC 643593883 (NEIC prime, 10 agencies), ComCat us7000qamr, CSN 2025/07/306632 | **unclear** (lean one) | 6 s, 315 km; CSN's website and ComCat list one earthquake | A crustal 1.0 "outside"; B outer rise 1.0 |
| M3 | cl19580509042031, cl19580509044033 | 6.4, none | A: Centennial 2168, ISC 884338 (CGS, CENT 04:20:31). B: ISC-GEM suppl. 884340, ISC 884340 (ISC, ISS, MOS 04:40:33) | **unclear** | both carry PAS M 6.75; 20 min 2 s and 45 km apart; B has no Mw | in-slab 1.0 both; no effect (no Mw on B, in-slab counted from 1964) |
| M4 | cl16000219100000, cl16000219160000 | 7.9, 7.1 | Cabello 14, 15 (CERESIS) | **unclear** | same day, 10:00 and 16:00, 13 km | in-slab 1.0 / 0.91; no effect (before 1830 only Mw ≥ 8.5 counts) |
| M5 | cl20100227085205 (and four neighbours) | 5.2 | GUC-only ISC event 600327308 (ML 5.1), 08:52:05 | **unclear** (found only by the wider check) | one hour after Maule; ComCat aftershocks at 08:51:38 (27 s, about 100 km) and 08:53:27; none within 27 s | crustal 0.98 (forearc), interface 0.02 |
| W1 | cl20140401234645 (Iquique mainshock) | 8.1 | Potin 75756 (23:46:40.4, no magnitude) and 75757 (23:46:45.5, CSN W 8.2), ISC-GEM, ComCat, GCMT, GCCEL, RM2018 | **wrong, clear by the rule** | Potin lists two, 5 s and 37 km apart; no other list has a second event | interface 1.0; the lost event has no magnitude, so no counted effect |
| W2 | cl20250904041009 | 5.9 | CSN 315610 (04:10:09, Mw 4.7), ComCat us7000qtpi (04:10:08.7, mb 5.0) and us7000qtpj (04:10:19.9, Mww 5.9), GCMT; CSN 315607 (04:10:18) is in no event | **wrong, clear** | ComCat and CSN each list two earthquakes, 11 s apart | in-slab 1.0 (Jujuy nest); lost event Mw 4.7, no effect at Mw ≥ 5 |
| W3 | cl20250502130940, cl20250502130947 | 5.9, 4.0 | ComCat us7000pwkz (13:09:40, mb 5.7) and us7000pwl0 (13:10:08, mb 5.6); IDC 643473418 (13:10:06); ISC 643235304 (NEIC 13:09:40), GUC, CSN | **two, records crossed** (unclear as a wrong merge) | A holds the first earthquake plus the IDC origin of the second; B holds the NEIC origin of the first (same time and place as A) and takes Mw 4.0 from GUC ML; the second earthquake's mb 5.6 is on B only through ComCat | outer rise 1.0 both; fixing it would give B about Mw 5.8 |
| W4 | cl18591005120000 | 7.0 | Cabello 120 (1859-10-05, Mw 7.51), RM2018 "Copiapo 1959" (1959-10-05, Mw "~7.0") | **unclear** | 100 years apart, same day, month and place; ISC-GEM has no such event in Oct 1959 | interface 1.0. If two earthquakes: +1.36 counted at Mw ≥ 5–7 (1859 at 7.5, 1959 at 7.0). If one: no matching error, but the merge put RM2018's 7.0 in place of Cabello's 7.51 |
| W5 | cl20170424214558 | 5.1 | Potin 94794 (21:45:58.7, Ml 5.5) on the 21:46:24 event (ISC 616345068, GCCEL, ComCat us10008kcr) | **unclear, no count change** | the Potin record most likely belongs to cl20170424214604 (21:46:04, Mw 5.6), which exists | interface 0.89 / in-slab 0.11 |

Clear: M1, W1, W2. Unclear: M2, M3, M4, M5, W3, W4, W5. Their counted weights at Mw ≥ 5 / 6 / 7 / 8 in the fit units:
- clear: 0 everywhere. M1 is outer rise; W1 has no magnitude; W2 is Mw 4.7.
- unclear: interface +1.36 / +1.36 / +1.36 / 0 (W4, if two earthquakes), which is +0.009 per year, or +0.03 / 0.29 / 2.7 %. Crustal −0.83 / 0 / 0 / 0 (M5, if a duplicate), which is −0.016 per year, or −0.23 %. Everything else 0.

**Rule changes after seeing results** (each written into the scripts; the as-written calls are kept in the column `call_written`):
- Agency level. The pair evidence ("an agency lists both") is taken per reporting agency inside ISC events, not per downloaded file. I decided this before the first pair run, but the patch did not apply then, so that run used the file level; both runs gave the same 47 "two" and 2 "unclear".
- R1: an ISC-GEM id that is not in the ISC bulletin download is not a second ISC event (it made 16 pre-1964 events look like two ISC events).
- R2: in ISC's unreviewed period (no ISC-agency origin after 2024-10-31), one agency's origins in two ISC events are versions, not two earthquakes (GFZ, AUST and MOS made 15 events look wrong). There the call comes from ComCat, GCMT and CSN, and from whether ComCat has another event near any of the records.
- R3: two records of one source within 1 s with the same magnitude and type are one origin, whatever the distance (Potin 48 km, ComCat 12 km, CSN 31 km).
- R4: ComCat's ISC-GEM copies are not ComCat's own events for "lists both" (already in the anchor rule; it changes only M1 from unclear to one).
- Added after seeing the GUC offset tail, before its result: the local-only time check. Added after the main results: doubled windows and the 120 s local check (55 more pairs, 49 "two", M5 new).
- In the first runs a leftover line called "two" whenever both events had different ISC ids. It changed no call in the main pair set. I removed it and reran before the calls above.

**Seen before my calls, by accident:**
- The first two rows of `cat-34/windows.csv` (header print).
- The first two rows of `cat-34/merges.csv` (cl20250904041018 into cl20250904041009, and cl20260925152910 into cl20260925152906, "reviewed (duplicates.csv)") and its reason labels ("reviewed" 22, "single-agency ISC copy" 22).

The first of those rows is W2. I called W2 wrong from CSN's and ComCat's own lists, against that hand merge.

### Outputs (run ids, paths)
- No run; trial, not used. Everything is in `trials/audit_match/`.
- Pre-registration: `PREREG.md`.
- Measured windows: `windows_measured.csv`, `offsets_isc.csv`, `gcmt_centroid_q99.csv`.
- Keys: `k_split.csv`, `k_multi.csv` (the record table `recs_keys.pkl` is deleted, see Defaults).
- Anchors: `anchors.csv`, `anchor_misses.csv`.
- Pairs: `pairs_raw.csv`, `dup_candidates.csv`, `hist_pairs.csv`, `timeonly_pairs.csv`, `sensitivity_pairs.csv`.
- Wrong merges: `wrong_candidates.csv`, `wrong_calls.csv`.
- **Final tables:** `candidates_missed.csv` (199 pairs: ids, sources, Mw and weights of both, call, reason) and `candidates_wrong.csv` (164 events).
- Rate effect: `rate_effect.csv`, `effect_candidates.csv`.
- Scripts: `offsets.py`, `build.py`, `keys.py`, `audit.py`, `run_audit.py`, `dups.py`, `hist.py`, `wrong.py`, `evalwrong.py`, `timeonly.py`, `sens.py`, `counts.py`, `effect.py`, `rates.py`, `consolidate.py`; the `chk*.py`, `show.py`, `iscev.py`, `pairrec.py` and `w1src.py` scripts are for looking at single events. Run from the repo root with `PYTHONPATH=trials/audit_match`, env `psha9`.

### Figures to look at
- `trials/audit_match/figs/offsets.png`: fraction of same-event origin pairs (ISC grouping, M < 6.5) farther apart than a given time and distance, per epoch, with my windows dashed. Compare the dashed lines with the tails. The windows leave out 0.1–0.3 % of same-event pairs after 1964, and about 0.6 % before 1964.

### Decisions with Pablo (in his words)
- None in this session. The request: "me gustaría demasiado hacerle un audit al catalog merge algorithm. Solo un audit a ciegas del catálogo merged".

### Defaults taken
- Domain of the anchors: the catalogue box (58–15.5° S, 80–60° W).
- ComCat anchors: the preferred magnitude of any type, without ComCat's ISC-GEM copies.
- "Interface margin": the stats-18 unit `interface`. Classes: the fit units (interface; intraslab_shallow, intraslab_intermediate, jujuy_nest; forearc, arc, backarc, patagonia). Outer rise, crustal "outside" and the Antarctic interface are reported apart, as event counts.
- Extra copy of a duplicate: the copy with fewer sources.
- Lost event of a wrong merge: the merged event's weights at the lost record's Mw-type magnitude (W2: CSN Mw 4.7). W3's second event is taken as Mw 5.8 from mb 5.6 (rough; outer rise, no effect on the fits). W4 as two earthquakes: 1859 at Cabello's 7.51 (σ 0.5) and 1959 at 7.0 (σ 0.3).
- Before 1904, Cabello listing two dated entries counts as two earthquakes, except the same-day pair M4.
- The intermediate pickles (300 MB) are deleted; `build.py` then `keys.py` rebuild them in about 15 s. `trials/audit_match/` is not in the `.gitignore` whitelist; to track it, add `!/trials/audit_match/` (that keeps the .py and .md files; the CSV tables and the figure need their own lines).

### Questions for Pablo
1. **W4, Copiapó 1859 and RM2018 "Copiapo 1959".** Our RM2018 table dates the event 1959-10-05 with Mw "~7.0" (paper not read). Is that a typo for 5 Oct 1859? Recommendation: check `ruiz_2018` section 4.1. If it is a typo, the merge is right, and the open point is only the Mw: RM2018's 7.0 has replaced Cabello's 7.51, so the event is not counted at Mw ≥ 7.5 since 1830 (about −0.8 % of the interface rate at Mw ≥ 7). If 1959 is real, an event is missing (+2.7 % at Mw ≥ 7).
2. **Magnitudes, outside this brief.** The anchors showed two things that do not come from matching but touch the rates:
   - 212 ComCat Md ≥ 4.5 events of 1991–2001 sit in the catalogue without an Mw.
   - Some events take a local ML well below an Mw in their own records: 2014-04-03 05:28 has ISC-GEM Mw 5.72 and ISC mb 5.6 but catalogue Mw 4.7 from GUC ML.

   Recommendation: a short blind audit of the Mw choice, for events whose records hold an Mw-type value (ISC-GEM, GCMT, ComCat Mww) more than 0.5 away from the chosen Mw.

### Requests for other sessions
- CAT, single-entry corrections through the overrides file, all with no effect on the fitted rates:
  - Merge M1 (1986-11-28).
  - Look at M2 (2025-07-04) and M5 (2010-02-27 08:52:05).
  - Split W2 (2025-09-04: CSN 315607 at 04:10:18 is in no event, and the 04:10:09 foreshock, Mw 4.7, is lost).
  - Uncross W3 (2025-05-02).
  - Move Potin 94794 from cl20170424214558 to cl20170424214604 (W5).
- CAT: 28 events just inside the box by their anchor's epicentre are in `outside_box.csv` because the chosen origin is outside. Most are at 15.4–15.5° S, which is the margin's north limit, so a few could belong in seg7.

### Learnings (proposed lines)
- The ISC event id is a free check of any merge. ISC-GEM, ISC and csn_isc carry it, ISC-EHB maps to it by origin id, and GCMT, ComCat and CSN map to it by an identical origin.
- After ISC's last reviewed month (Oct 2024 in this download), ISC events are often duplicated and agencies send several origin versions. "One agency lists both" is no evidence there; use ComCat, GCMT and CSN.
- ComCat holds ISC-GEM copies (`iscgem…`, `iscgemsup…`) as separate events. They are not ComCat's own solutions.
- RM2018 gives dates only, and two of its dates disagree with the catalogue: Copiapó 1859/1959, and Mejillones 1994 with day and month swapped.

### Left to do
- Nothing from this brief except the comparison with the hand review, below.

### Comparison with the hand review of 17 Nov (read after the report above was written)

Read: psha_chile8 `catalog/A6/duplicates_2026-11-17.md` and `data/raw/catalog/manual/duplicates.csv` (22 reviewed merges, the rule for single-agency ISC copies, and the list of pairs kept as two).

**Already decided by the hand review:**
- **W2, 2025-09-04.** Merged there: cl20250904041018 (CSN 315607, the Mw 5.9 at 04:10:18) into cl20250904041009, because the Mw 5.9 was counted twice. The reason says the 04:10:09 foreshock (Mw 4.7–5.0) "stays in the kept event". So the review knew it absorbs a second earthquake below Mw 5, which is what I found; the merge itself removed a real duplicate. My request "split W2" should read: keep the merge; the foreshock is lost by choice, with no effect at Mw ≥ 5. One output point: CSN 315607 does not appear in `cat-34/links.csv` under any event, while the IDC record of the 2025-05-02 hand merge does appear under its kept event.
- **W3, 2025-05-02.** Merged there: cl20250502131005 (IDC 643473418) into cl20250502130940, read as "IDC copy 25 s after ComCat us7000pwkz". I read it differently. The IDC origin (13:10:05.8) is 2.5 s and about 15 km from ComCat's second event us7000pwl0 (13:10:08.3), so it belongs to the second earthquake. The count is unchanged either way, because the second earthquake exists as cl20250502130947, but that event carries the first earthquake's NEIC origin and Mw 4.0. Outer rise, no effect on the fits.
- **M4, 1600-02-19.** The review leaves the 1600 Huaynaputina entries as the source gives them (before the completeness periods). This agrees with my "no rate effect".
- **The rule for single-agency ISC copies** (join the nearest multi-source event within 10 s and 100 km) is what produced the 19 events I called "not wrong: unreviewed ISC duplicate" (rule R2). Our readings agree.
- **Pairs kept as two by the review that are also in my list**, all called "two" by me too: 1993-05-24 23:51; 2001-06-24 05:05:09/05:05:18 (and 05:05:23); 2010-02-27 10:05 and 13:52; 2010-03-10 09:04; 2010-09-26 06:20; 2014-04-01 23:57/23:58; 2015-10-02 16:22; 2016-06-22 03:54; 2017-04-24 21:38; 2017-04-28 15:33. The review's 2001-06-24 03:04, 2001-07-07, 2014-03-22, 2019-02-06 and 2020-09-06 are not in my list: one event of each pair is below Mw 4.5, or the pair is outside my windows.
- **Cabello double entries.** 1833, 1847, 1868 and 1877 are already merged by the review, so they did not appear as pairs. My pre-1904 pairs (1600, 1715/16, 1822, 1849–51, 1868–70, 1877/78) do not include them.

**Not in the hand review (new):**
- M1, 1986-11-28: ComCat-only copy of the ISC-GEM/GCMT event; outer rise.
- M2, 2025-07-04: GUC-only copy 315 km away, beyond the rule's 100 km. It has the same pattern as the review's Drake Passage CSN copies of 2025-05-02, which were merged by hand.
- M3, 1958-05-09: historical; no effect.
- M5, 2010-02-27 08:52:05: GUC-only, after Maule.
- W1, 2014-04-01: Potin double record in the Iquique mainshock. The review only says, in general, that 27 Potin records without magnitude remain.
- W4: Copiapó 1859 and RM2018 "Copiapo 1959".
- W5, 2017-04-24: Potin record on the neighbouring aftershock.

None of the new ones changes a fitted rate by a clear error. W4 is the only one that touches a fit unit (Question 1).
