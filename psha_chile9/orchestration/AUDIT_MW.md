# AUDIT_MW: a blind audit of the Mw chosen for each event (orchestrator, 13 Dec)

From AUDIT_MATCH_01 (question 2): 212 ComCat events of 1991–2001 with Md ≥ 4.5 sit in the catalogue without an Mw, and some events took a local ML well below an Mw-type value in their own records (2014-04-03 05:28: ISC-GEM Mw 5.72, catalogue Mw 4.7 from GUC ML). Both lower the rates. Pablo, 13 Dec: "Ok, we can check the comcat events."

A **new** session. Blind as AUDIT_MATCH_01: judge the chosen Mw by the output and the source records. Do not read `src/psha9/catalog/` (magnitude choice and conversions), `docs/methods/CATALOGUE.md`, `MAGNITUDES.md`, `orchestration/CAT*.md` or the review files before your report is written. You may read the column descriptions of the output tables.

## Brief AUDIT_MW_01

**Inputs (read only):** the source catalogues in `data/raw/catalog/`; the merged and classified catalogue `runs/catalog/cat-34`, `cat-35` (with each event's member records and the chosen Mw, its type and σ); the completeness and counts of `runs/stats/stats-18/`; AUDIT_MATCH_01's tables in `trials/audit_match/` (record keys, ISC ids).

**Questions:**
1. **Events with an Mw-type value in their own records far from the chosen Mw.** For every merged event whose member records hold an Mw-type magnitude (ISC-GEM Mw, GCMT Mw, ComCat Mww / Mwc / Mwb / Mwr, CSN Mw, GCCEL) more than 0.5 from the chosen Mw: list both, the chosen type, and your call (chosen value defensible, or an Mw-type value ignored). Count by class and by Mw bin.
2. **Events with no Mw.** Every merged event with any magnitude ≥ 4.5 (any type) and no chosen Mw: why none (no conversion for its type, or another reason you can see in the output), and what a published conversion for that type and agency would give. Name the conversion and its paper; if none exists, say so.
3. **Rate effect.** As AUDIT_MATCH_01: the change in the weighted counts the fits use (cat-35 weights, stats-18 units and completeness, the Mw-error factor), per class and for the interface margin, at Mw ≥ 5, 6, 7, if the ignored Mw-type values were used and if the events without Mw got the published conversion. Clear and unclear apart.

**Method rules:** as AUDIT_MATCH_01 (criteria written before results, changes after a result said; every candidate in a table; unclear never resolved by guessing; no change to code, configs, data or runs; trials in `trials/audit_mw/`).

**Report:** `orchestration/AUDIT_MW.md`, under "Report AUDIT_MW_01", headings of `CLAUDE.md`, first lines the rate effect per class. Only after the report: read the magnitude notes and say which of your candidates follow a documented rule (and which rule), and which do not.

## Report AUDIT_MW_01

**Rate effect of the Mw choices found.** These are the counts as the stats-18 fits use them: cat-35 weights, stats-18 units and completeness, and the Mw-error factor. Each figure is the change of the observed cumulative rate if the candidates took the other Mw. "+" means the rate is too low now.

| class (fit units) | Mw ≥ 5 clear | Mw ≥ 5 unclear | Mw ≥ 6 clear | Mw ≥ 6 unclear | Mw ≥ 7 clear | Mw ≥ 7 unclear |
|---|---|---|---|---|---|---|
| interface (margin unit) | +0.13 % | +1.0 % | 0 | −2.0 % | 0 | −1.1 % |
| in-slab (3 units) | +0.21 % | +0.5 % | 0 | −0.1 % | 0 | **−12 %** (two 1971 events) |
| crustal (4 areas) | 0 | +3.8 % | 0 | −0.1 % | 0 | +5.2 % (one Potin-only value, 2014) |

**No event ignores a global moment-tensor Mw.** GCMT, ISC-GEM direct, NEIC Mww, Mwc and Mwb are never more than 0.5 from the chosen Mw. The clear effect comes only from events that have no Mw at all: 57 NEIC mb values of 1964–72 under the agency codes USCGS and NEIS, and 7 Potin ML values. With a published conversion, 8 of them count at Mw ≥ 5 (+0.13 % and +0.21 %). The unclear effect has three parts:
- 57 events whose only far value is an ISC-GEM **proxy** Mw (a converted mb or Ms, which ISC-GEM itself flags `s=p`). An example is the 2014-04-03 05:28 event of AUDIT_MATCH_01: ISC-GEM 5.72 is a proxy with σ 0.5.
- In-slab: two 1971 events, where a literature value (7.2 from the overrides, 7.1 from Centennial) stands against an ISC-GEM proxy of 6.0 and 6.3.
- Crustal: one Potin W 7.5, 2.5 min after the Iquique mainshock, which no other catalogue lists.

**The 212 ComCat Md events** (here 214, 1991–2008) are duration and coda magnitudes. I hold no published regression for them. Cabello 2025 takes them as Mw, and then only one reaches Mw 5.0. Candia 2026 removes them. Either way they change no rate at Mw ≥ 5.

### Done

Criteria written before any result in `trials/audit_mw/PREREG.md`. Changes made after seeing results are listed under "Rule changes" below.

1. **Mw-type values.** For every merged event I took its member records (`cat-34/links.csv`) and their magnitudes from the source files. I grouped the Mw-type values by the agency that computed them, so one agency counts once whatever file carries it:
   - GCMT;
   - ISC-GEM, split into direct (`s=d`) and proxy (`s=p`);
   - NEIC Mww, Mwc, Mwb, Mwr;
   - CSN: csn Mw and Mww; GUC MW, Mwr and Mww in ISC and csn_isc; ComCat guc; Potin `W` and `ww`;
   - GCCEL-only values.

   "Global" means GCMT, ISC-GEM direct, and NEIC Mww, Mwc and Mwb. The reference R of an event is the median of its global values. Without a global value, R is the median of all its values.
2. **Agreement tolerance.** A = max(0.3, 2 × SD of GCMT − NEIC Mww). The measured SD is 0.075 (n = 1007, mean 0.03), so A = 0.30. Other measured offsets from GCMT, as mean (SD):

   | value | mean | SD |
   |---|---|---|
   | CSN Mww | 0.00 | 0.09 |
   | CSN Mwr | +0.04 | 0.14 |
   | CSN Mw | +0.04 | 0.17 |
   | Potin W | −0.02 | 0.19 |
   | Potin ww | +0.03 | 0.14 |
   | NEIC Mwr | **+0.14** | 0.11 |
   | NEIC Mwb | −0.01 | 0.10 |
   | ISC-GEM direct | 0.00 | 0.01 |

   ISC-GEM direct after 1976 is the GCMT moment.
3. **Question 1.** 7726 catalogue events hold an Mw-type value. **98** have one more than 0.5 from the chosen Mw. Calls:

   | call | n | < 4.5 | 4.5–5 | 5–6 | 6–7 | 7–8 | interface | in-slab | crustal | outer rise | split | weights int / slab / crust / OR |
   |---|---|---|---|---|---|---|---|---|---|---|---|---|
   | defensible | 27 | 2 | 14 | 9 | 1 | 1 | 15 | 5 | 0 | 3 | 4 | 16.3 / 6.5 / 1.2 / 3.0 |
   | defensible, foreign record | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0.9 / 0 / 0.1 / 0 |
   | Mw-type ignored, clear | **0** | | | | | | | | | | | |
   | Mw-type ignored, one regional value | 5 | 1 | 1 | 3 | 0 | 0 | 0 | 3 | 0 | 0 | 2 | 1.1 / 3.6 / 0.3 / 0 |
   | unclear | 65 | 7 | 39 | 3 | 10 | 6 | 25 | 9 | 17 | 0 | 14 | 31.5 / 12.0 / 21.5 / 0 |

   Bins are by the chosen Mw; classes are by `cls`. Notes on the calls:
   - **Defensible (27).** In 11 events the chosen value agrees with the global value, and the far value is a single CSN Mw or Potin value (for example 2010-05-05 and 2011-04-17: GCMT 5.4, CSN Mw 6.1). In 16 events there are only regional values, mostly CSN Mwr against NEIC Mwr 0.6 lower. The rule keeps the chosen CSN value because it is within 0.3 of the median of the two. This only holds weakly, but it agrees with the measured NEIC Mwr offset of −0.14 from GCMT. Two of these 16 events have Mw ≥ 5.
   - **Foreign record (1).** cl20140401235758: chosen GUC ML 4.6, Potin W 7.0. Potin 75761 (23:57:58.1) is the Mw 7.0 aftershock (ComCat usc000nzwm, 23:57:58.8), and that aftershock is counted as cl20140401235804. Potin lists it twice (75761 and 75762, 6 s apart). The other records of the event (ISC 608051988, ComCat usc000p4a2, 23:57:31, mb 5.0) are another earthquake. The chosen 4.6 belongs to that earthquake.
   - **One regional value (5).** In all five the far value is a single Potin `ww`. Three of them are 4.00 or 4.50 against chosen ML proxies of 4.8–5.2 (2015-01-15 05:19, 2015-01-15 16:32, 2015-02-07). Potin `ww` = 4.00 occurs 22 times in 1238 values. In 7 of the candidates it sits 0.6–1.3 below every other value of the event. I cannot tell from the records whether 4.00 is a real value.
   - **Unclear (65):**
     - **57 "ISC-GEM proxy only".** 47 of them are after 1976. The chosen value is a proxy from ISC MS (mostly Ms 3.6–4.3, chosen 4.3–4.9) or GUC ML, and ISC-GEM's proxy is 5.1–5.4 (σ 0.2–0.5). In 7 events the direction is reversed: chosen 6.0–6.7 from MS against ISC-GEM 5.4–6.0 (2006-04-30, Maule aftershocks 2010-02-27 10:10 and 10:30, 1985-03-04, 1995-07-30, 2001-06-26). The other 10 are before 1976: 7 Centennial, 2 RM2018 and 1 override against an ISC-GEM proxy. These include 1960-05-22 18:56 (RM2018 7.8 against 8.72) and 1971-05-08 and 1971-06-17 (7.2 and 7.1 against 6.0 and 6.32). The rule was written for literature-vs-proxy cases before 1976; for proxy against proxy it gave no call, so these stay unclear.
     - **4 between A and 0.5** from R.
     - **3 where one agency's values disagree.** CSN Mwr or Mw against Potin `ww` 3.1 or 4.0.
     - **1 possibly foreign record.** This is AUDIT_MATCH_01's W2 (2025-09-04): CSN Mw 4.7 is the foreshock's record; GCMT 5.9 is right for the mainshock.
4. **Question 2.** 83 777 catalogue events have no Mw; **632** of them hold a magnitude ≥ 4.5 of any type. None of the 632 has a magnitude type the pipeline converts. `relations.csv`, read for this question only, has relations for GUC ML, ISC MS and mb, NEIC MS, MSZ, Ms_20 and mb, SJA ML, and CSN Ml and Mlv. Nine of them hold an Mw-type value that is not used. All 632 carry `mw_flags = no_mw`. By the type of their largest magnitude:

   | type (agency) | n | years | published conversion (held, read) | gives | call |
   |---|---|---|---|---|---|
   | duration and coda: Potin `c` 203, GUC md/MD 56, ComCat guc/san/sja md 6 | 265 | 1989–2006 | **none fitted.** `cabello_2025 p. 3`: no reliable regression for Md, Mc, m; "they will be considered as Mw". `candia_2026 p. 4`: Md 3.0–5.0 and Mcoda 3.5–4.8 removed for scatter. `potin_2024 p. 487`: CSN ML about 0.25 below coda magnitude on average | as Mw: 4.5–5.0; one reaches 5.0 | unclear |
   | type not stated, "M" or "UK" (GUC 73, ANT 50, PAS 28, LAO 9, SCB 5, SJA 4, others 14) | 183 | 1908–2026 | none possible without the type | – | no conversion |
   | **NEIC mb under its pre-1973 codes USCGS and NEIS** | 57 | 1964–72 | `cabello_2025 Table 3 IV p. 8`: Mw = 1.04 mb − 0.02, USGS mb in Chile, 4.5 < Mw < 6.5. Alternatives: `scordilis_2006 eq. 22 p. 232` (0.85 mb + 1.03, ISC/NEIC mb 3.5–6.2, σ 0.29); `poulos_2019 Table 1 p. 67` (1.227 mb − 1.005) | 4.66–5.28; 13 ≥ 4.95, 6 count (Mw ≥ 5.1; the 5.0 bin is complete only from 1990) | **clear** |
   | Potin `l` = CSN ML | 7 | 2000–10 | `cabello_2025 Table 3 II p. 8`: Mw = 0.94 ML + 0.30, depth > 50 km (all 7 are in-slab) | 4.53–5.09; 2 count | **clear** |
   | mb of IDC (12), EIDC (7), SCB (4), GFZ (3), VAO (1) | 27 | 1995–2026 | `scordilis_2006 eq. 22`, which was fitted on ISC/NEIC mb, not these agencies | 4.8–5.9 | unclear |
   | Ms: PAS 53 (1926–47), IDC 2, EIDC 1 | 56 | | `scordilis_2006 eq. 14/15 p. 230`, fitted on ISC/NEIC Ms | 5.2–7.1 | unclear (PAS all before 1964: no count) |
   | ML of IDC (17), EIDC (5), SCB (3), ARE (2), GFZ (1) | 28 | 1995–2025 | none held for these agencies | – | no conversion |
   | Mw-type value unused: Potin `W` (2014, 7.5 and 6.6), Potin `ww` (4), SJA MW, SCB MW, NEIC Mwp | 9 | 2010–19 | none needed; `potin_2024 p. 487–488` says `W` is the Brune Mw and `ww` is Mww | as given | unclear |

   On the types: Potin's codes are `l` = ML, `c` = coda, `W` = Brune Mw and `ww` = W-phase Mww (`potin_2024 p. 487–488`). No chosen Mw in cat-35 comes from Potin (`mw_src` is never `potin`). The two Potin `W` events of 2014-04-01 (23:49:24 W 7.5, 23:52:17 W 6.6) are Potin-only. ISC and ComCat list nothing within a minute of them; the nearest ISC origins are at 23:47:29–47.
5. **Question 3.** My count reproduces the stats-18 observed rates to within 0.2 % for the interface and 1.2 % for crustal; in-slab comes out 4.8 % high (AUDIT_MATCH_01 saw 3–5 %). I changed only the candidates and took the difference.
   - **Clear** = the 64 Q2 events with a clear conversion. There is no Q1 clear case.
   - **Unclear** = Q1 "one regional value" and "unclear" at R, plus Q2 unclear conversions.

   In events per year (`rate_effect.csv`; per event in `rate_effect_events.csv`):

   | class | Mw ≥ 5: observed, clear, unclear | Mw ≥ 6: observed, clear, unclear | Mw ≥ 7: observed, clear, unclear |
   |---|---|---|---|
   | interface | 29.52, +0.040, +0.305 | 3.289, 0, −0.066 | 0.344, 0, −0.004 |
   | in-slab | 37.87, +0.078, +0.173 | 2.517, 0, −0.003 | 0.227, 0, −0.027 |
   | crustal | 7.06, 0, +0.265 | 0.623, 0, −0.001 | 0.054, 0, +0.003 |

   Where the unclear figures come from:
   - Interface, Mw ≥ 5: +0.214 from Q1 (ISC-GEM proxies above Ms proxies) and +0.091 from Q2.
   - Interface, Mw ≥ 6: −0.089 from Q1 (the 7 reversed cases above).
   - In-slab, Mw ≥ 7: two events, 1971-05-08 (override 7.2 against ISC-GEM 6.0) and 1971-06-17 (Centennial 7.1, from Abe mB 7.2, against ISC-GEM 6.32).
   - Crustal, Mw ≥ 5: +0.248 from 13 crustal ISC-GEM proxies of 5.1–5.3 over chosen 4.3–4.8.
   - Crustal, Mw ≥ 7: only the Potin W 7.5 of 2014 (crustal weight 0.39).

   Without the two Potin W of 2014, the unclear figures are: interface +1.0 / −2.4 / −1.9 %; crustal +3.7 / −1.0 / 0 %.

   The choice of mb relation for the 1964–72 events moves the clear interface figure at Mw ≥ 5 between +0.08 % (Poulos, 3 events count) and +0.21 % (Scordilis, 9 count). For in-slab it moves between +0.14 % and +0.38 %.

**Rule changes after seeing results.** The as-written calls are kept in the column `call_written` of `q1_candidates.csv`.
- ISC-GEM proxy alone. The script first called these "one regional value". PREREG puts ISC-GEM proxies in their own group and gives no call for proxy against proxy, so I relabelled them "unclear". Both labels count as unclear, so no total changed.
- One agency's values disagree. When R is the median of two values of one agency more than 0.5 apart, the call is "unclear". This is 1 case; it was "one regional value", so it stays in the unclear group.
- Foreign record. A far record that sits closer in time to a record of another merged event of similar Mw than to its own event's records belongs to that other event. The call is "defensible (foreign record)", and it is not counted in question 3. I added this after finding cl20140401235758. It changes that one event; counting its 7.0 would double the 23:58 aftershock.
- A pandas 3 time-unit bug (µs against ns) made the first foreign-record check silent. Fixed and rerun.

**Seen before my calls:** the column notes of `docs/CATALOGUE_README.md` (lines 1–91). Its `mw_flags` examples include `relation_of_GUC_ML`, `gcmt_lowered`, `outside_fitted_range` and `no_mw`. Nothing of the magnitude notes.

### Outputs (run ids, paths)
- No run; trial, not used. Everything is in `trials/audit_mw/`.
- Pre-registration: `PREREG.md`.
- Question 1: `q1_candidates.csv` (98 events: every agency value, R, the call, `call_written`, the far records), `tolerance.csv`, `q1_nomw_with_mwtype.csv`. 32 of the 46 events in that last file are outside the box and not in cat-35; the other 14 are Potin-only `W`/`ww`.
- Question 2: `q2_events.csv` (632 events, all their magnitudes), `q2_calls.csv` (reason, conversion, Mw, call, and for the mb events the Scordilis and Poulos values).
- Question 3: `rate_effect.csv`, `rate_effect_events.csv`.
- Inventory of magnitude types per source and agency: `inventory_types.csv`.
- Paper text extracts: `txt/`.
- Scripts: `build.py`, `q1.py`, `q2.py`, `q2b.py`, `q3.py`, `q3_alt.py`; logs `*.log`. Run them from the repo root in env `psha9`; `q3_alt.py` needs `PYTHONPATH=trials/audit_mw`. The pickles (about 200 MB) are rebuilt by `build.py`.

### Figures to look at
- None made. The tables above carry the result.

### Decisions with Pablo (in his words)
- None in this session. The request: "Ok, we can check the comcat events."

### Defaults taken
- Mw-type list: as the brief, plus the same agencies' values carried by other files. These are ISC-bulletin GCMT, NEIC and GUC; Potin `W` and `ww` (CSN); and GCCEL's AUST, CSEM, ISK, ROM, INMG and PTWC values as "GCCEL".
- Left out of the Mw-type list: Cabello's internal copies, Centennial and RM2018 values, ISC-bulletin MW of SJA and GFZ, Mwp, and ComCat `nc`/`official`.
- ComCat `iscgem` copies take the direct/proxy note of the event's ISC-GEM record.
- Possibly foreign record: link |dt| > 20 s or distance > 150 km, or AUDIT_MATCH_01's W2, W3 or W5.
- Class weights fixed at cat-35 for all changes, with no reclassification.
- σ for the new Mw:
  - Q1 clear (none here): the stats-18 median σ of `direct` for the period.
  - Q1 unclear: the far value's reported σ (ISC-GEM gives one), else the `direct` median.
  - Q2: the paper's σ where it gives one (Scordilis), else the stats-18 median σ of `proxy` for the period. Cabello 2025 Table 3 gives only coefficient errors.
- USCGS and NEIS mb are treated as NEIC mb for Cabello's row IV (USGS mb).
- Potin `l` events use Cabello row II because all 7 are deeper than 50 km.
- Bins of the chosen Mw: < 4.5, 4.5–5, 5–6, 6–7, 7–8, ≥ 8. Class: `cls` of cat-35, with weighted sums alongside.
- `trials/audit_mw/` is not in the `.gitignore` whitelist. To track it, add `!/trials/audit_mw/`.

### Questions for Pablo
1. **In-slab Mw ≥ 7: 1971-05-08 00:49 and 1971-06-17 21:00.** The chosen values are 7.2 (overrides file, kind `a6`) and 7.1 (Centennial, from Abe mB 7.2). ISC-GEM gives proxies of 6.0 and 6.32 (`s=p`). If ISC-GEM's values were right, the in-slab rate at Mw ≥ 7 would drop by 12 % (−0.027 per year, of 0.227). Recommendation: keep both. The override is a deliberate choice with a source, and ISC-GEM's values here are proxies, not moments. Confirm that the override's source is a moment or an mB-based Mw (I have not read it).
2. **ISC-GEM proxy against the Ms proxy, 47 events after 1976.** For small events the chosen Mw comes from ISC MS (Ms 3.6–4.3, giving 4.3–4.9), while ISC-GEM's proxy is 5.1–5.4. In 7 larger events the chosen value is higher instead. Using ISC-GEM would change crustal by +3.3 % at Mw ≥ 5 and −1.1 % at Mw ≥ 6, interface by +0.8 % at Mw ≥ 5 and −2.1 % at Mw ≥ 6, and in-slab by under 0.3 %. Recommendation: keep the chosen values. Both are proxies; ISC-GEM states σ 0.2–0.5, and none of these events has a GCMT solution. Name it as a limitation in the paper, with these numbers.

### Requests for other sessions
- CAT, single-entry corrections; none changes a fitted rate:
  - **cl20140401235758:** move Potin 75761 out. It is the 23:57:58 Mw 7.0 aftershock (ComCat usc000nzwm, in cl20140401235804), listed twice by Potin (75761 and 75762). Take the location from ISC 608051988 or ComCat usc000p4a2 (23:57:31), not from Potin 75761, which is about 45 km off.
  - **cl19600522191045** (PAS M 8.3, no Mw) is an ISC copy of the Valdivia mainshock (cl19600522191120, 35 s later). It is not counted because it has no Mw; mark it or merge it.
  - **USCGS and NEIS mb (1964–72):** 57 events with mb ≥ 4.5 have no Mw because the NEIC mb relation is not applied to these earlier NEIC codes. With a published relation, 6 count at Mw ≥ 5.1 (+0.13 % interface, +0.11 % in-slab; the other +0.10 % of the in-slab clear figure is the two Potin ML events).
  - **Potin magnitudes are never used.** No chosen Mw comes from Potin `l`, `c`, `W` or `ww`. Seven Potin-only ML ≥ 4.5 events lack an Mw (2 reach 5.0–5.1). Before any change, check the two Potin-only `W` values of 2014-04-01 (7.5 and 6.6, minutes after the mainshock, listed by no other catalogue).

### Learnings (proposed lines)
- ISC-GEM marks each Mw as direct (`s=d`, from a moment) or proxy (`s=p`, converted mb or Ms) with its σ, in the `note` of our ISC-GEM magnitude file. Compare a proxy as a proxy.
- Potin magnitude codes: `l` = ML, `c` = coda, `W` = Brune Mw, `ww` = W-phase Mww (`potin_2024 p. 487–488`).
- Measured here: NEIC Mwr runs 0.14 below GCMT (SD 0.11, n 649); CSN Mww and Mwr agree with GCMT within 0.04.
- No held paper gives a regression for CSN duration or coda magnitude to Mw: Cabello 2025 takes them as Mw, and Candia 2026 removes them.
- pandas 3 keeps datetimes in µs, while `Timestamp.value` is in ns.

### Left to do
- Nothing from this brief except the comparison with the magnitude notes, below.

### Comparison with the magnitude notes (read after the report above was written)

Read: `docs/methods/CATALOGUE.md` (sections 0–2: Magnitudes, the rules table, chosen values); psha_chile8 `catalog/MAGNITUDES.md` (steps 1–9); the `overrides_A6.csv` rows of 1971-05-08; the agency lists in `config/catalog.yaml`. Not read: `src/psha9/catalog/`.

| my candidates | n | documented rule | follows it? |
|---|---|---|---|
| Q1 defensible against a global value (CSN Mw or Potin far) | 11 | D-MAG-02 (a measured Mw first; GCMT from 5.4); D-MAG-06 (a CSN regional Mw more than 0.3 from the median of two or more others is left out) | yes |
| Q1 defensible, regional only (GUC Mwr over NEIC Mwr, and similar) | 16 | D-MAG-02: the W-phase and regional family in a fixed order (GUC Mwr before NEIC Mwr), each shifted to NEIC Mww. psha_chile8 `MAGNITUDES.md` step 3: with one other value "the order decides" | yes |
| Q1 one regional value (5) and one agency's values disagree (3): far value a Potin `ww` | 8 | D-CAT-03b / D-MAG-11: Potin magnitudes not read, "they are the CSN values" (Pablo, 20 Nov) | yes |
| Q1 ISC-GEM proxy only, after 1976 (includes 2014-04-03 05:28) | 47 | ISC-GEM proxies enter only before 1976 (D-MAG-03). From 1976 the order is measured Mw, then Ruiz and Madariaga, then the converted scales in a fixed order: surface-wave first (rules table row 44, Pablo 11 Dec) at any size for events not deeper than 60 km (D-MAG-05), then local before body-wave. So GUC ML 4.7 goes before ISC mb 5.61 on 2014-04-03 | yes (section 0 states the tie of local and body-wave scales: 2 477 events of Mw ≥ 4.5 would convert from mb by scatter alone) |
| Q1 before 1976: literature against an ISC-GEM proxy | 10 | D-MAG-03 (Ruiz and Madariaga > Centennial Mw > ISC-GEM direct > Centennial converted > ISC-GEM proxy); D-CAT-15a (Abe mB − 0.08 for deep events: 1934-03-01, 1971-06-17); the 1960 foreshock kept at 7.8 (CATALOGUE section 0, 3 Dec); **1971-05-08 by the overrides**: Astiz and Kanamori (1986) p. 1618, Fig. 3, moment 8.0 × 10²⁶ dyn cm. The row says the ISC-GEM 6.0 is a proxy from mb 5.85 | yes |
| Q1 between A and 0.5 | 4 | the orders above | yes |
| Q1 2025-09-04 (AUDIT_MATCH W2) | 1 | hand merge, `duplicates.csv` | yes |
| Q1 2014-04-01 23:57:58, foreign Potin record | 1 | no magnitude rule: a matching error (Potin double of the 23:58 aftershock). The magnitude rule (Potin not read) already keeps its 7.0 out | no rule; the CAT request stands |
| Q2 duration and coda | 265 | D-MAG-04: coda and duration magnitudes not converted; psha_chile8 step 1 also leaves out CSN/GUC coda and duration before 1990 | yes |
| Q2 type not stated ("M", "UK") | 183 | D-MAG-04: untyped magnitudes not converted. The exception, Centennial untyped as Ms − 0.2, does not apply to these ISC-bulletin values | yes |
| Q2 mb, ML, Ms of IDC, EIDC, GFZ, SCB, VAO, ARE, PAS | 111 | D-MAG-04: conversions only from ISC, NEIC, CSN/GUC, INPRES/SJA. psha_chile8 step 5 names IDC, EIDC, VAO and GFZ | yes |
| Q2 SJA MW, SCB MW, NEIC Mwp | 3 | psha_chile8 step 5: SJA MW and the NEIC moment types outside the reference are left out; other agencies left out | yes |
| Q2 Potin `W`/`ww` without a chosen Mw | 6 | D-MAG-11 (Potin not read) | yes. But the rule's reason ("they are the CSN values") does not hold for these Potin-only events: no CSN copy exists for them |
| Q2 Potin ML (`l`), Potin-only | 7 | D-MAG-11 | yes, with the same caveat. psha_chile8 counted 69 746 Potin-only events without Mw, and listed the 844 events with a native M ≥ 4.5 in `review/no_mw` |
| **Q2 NEIC mb under the codes USCGS and NEIS, 1964–72** | **57** | D-MAG-04 converts NEIC mb. The config reads USCGS and NEIS as NEIC for locations (`locate.isc_agencies`, `match.foreign`; D-CAT-08b "NEIC / USCGS / NEIS"). Yet `relations.csv` has no entry for these codes, and no note says their mb is left out | **no documented rule.** This looks like a code-mapping gap. Effect +0.13 % interface and +0.11 % in-slab at Mw ≥ 5 |
| 1960-05-22 19:10:45 (PAS M 8.3, ISC copy of the Valdivia mainshock) | 1 | no rule; matching. Not counted, because untyped M is not converted | no rule; the CAT request stands |

**Question 1 above is answered by the notes.** The 7.2 of 1971-05-08 is a moment from Astiz and Kanamori (1986) p. 1618, and ISC-GEM's 6.0 is its proxy from mb 5.85. The 7.1 of 1971-06-17 follows D-CAT-15a (Abe mB − 0.08). Both follow documented rules, so the in-slab −12 % at Mw ≥ 7 is not a candidate change. Question 1 can be closed (I have not read Astiz and Kanamori 1986; the row's page is the source).

**What remains outside a documented rule:**
- The 57 USCGS/NEIS mb events (request to CAT, above).
- Two matching cases (cl20140401235758, cl19600522191045).
- The 13 Potin-only events, where the rule "Potin not read" leaves an event with no magnitude at all. Three of them reach Mw 5.0–5.1 (two ML, one `ww`), and two are the unconfirmed W 7.5 and 6.6 of 2014-04-01.

Their clear part changes no fitted rate by more than 0.21 % at Mw ≥ 5, and nothing at Mw ≥ 6.
