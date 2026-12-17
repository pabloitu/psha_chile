# Paper C: three rough introductions (16 Dec, AI-drafted for discussion; to be rewritten by Pablo)

Rules kept: no numbers from runs (placeholders [N]); no comparison or judgement of other catalogues, each described by its purpose; no hazard results.
Citation keys are provisional (author_year), to be matched to `docs/REFERENCES.md` and checked against the papers. Those marked [check] have no card with a page in LITERATURE.md.

---

## Version 1: what a hazard model asks of a catalogue

Probabilistic seismic hazard models of subduction margins describe earthquakes in separate families: events on the plate interface, events inside the subducting slab, and events in the crust of the upper plate. Each family has its own rates, magnitude limits, depths and ground-motion models, so a model is only as good as the catalogue that separates them. In Chile the separation matters because the families shake the country differently. Interface events are the most frequent large earthquakes, and the largest ones reach Mw 9 [check: ruiz_2018]. In-slab events are rarer, but they occur beneath the populated valleys at intermediate depth, and the largest have reached Mw 7.8–8.0 (Chillán 1939, Calama 1950, Tarapacá 2005; ruiz_2018 pp. 5, 9).

A catalogue for hazard has to give four things for every earthquake: one moment magnitude with its error, one hypocentre with an honest depth error, a tectonic class, and the period over which events of each size are complete. None of the source catalogues gives all four over Chile and over the whole historical and instrumental record. Global catalogues (ISC-GEM, the ISC Bulletin, GCMT) [storchak_2013; digiacomo_2018; ekstrom_2012] cover the full instrumental period at the larger magnitudes; the Chilean network catalogues and their relocations [potin_2024] resolve the smaller events and their depths since the 1980s; historical compilations [cabello_2025; lomnitz_2004] cover the centuries before seismographs. Each reports a magnitude of its own type, and many depths are fixed or default values.

Merging these sources raises three problems for hazard. The same earthquake must be recognised across catalogues. Magnitudes of different types (mb, ML, Ms, Mw) must be brought to one Mw scale, and conversion choices near the smallest magnitudes used change the b-value [check]. Most importantly for the separation of families, depth decides the class, and depth is the weakest number in most catalogues: a fixed depth cut, such as 50 km, sends events to the wrong family wherever the depth error is comparable to the distance to the slab top.

Several Chilean compilations have been published recently, each built for its own purpose: [cabello_2025] for a long, homogeneous record including the historical period; [candia_2026] [one line on its purpose, check]; the catalogue of the national hazard model [bravo_2026]; and a high-resolution automated catalogue of 2017–2021 [riedelhornig_2026]. This report adds a catalogue built from the start as an input to hazard: [describe in one sentence what is specific: class weights with depth errors, versions].

Here we present [name], a catalogue of Chile from [year] to 2026 between 15.5° and 58° S, with [N] events. Each event carries one Mw with its error, a hypocentre with its depth error, and weights for each tectonic class that add up to one, so the uncertainty of the class is carried into the rates instead of being decided by a cut. We describe the sources and how they are merged (Section 2–3), the classification (Section 4), the completeness (Section 5), the checks (Section 6) and the alternative versions published with the catalogue (Section 7). The catalogue is the input of the companion hazard model [paper A] and fault study [paper B]; no hazard is computed here.

---

## Version 2: the same earthquake, many records

An earthquake in Chile is recorded by several agencies, and each reports it in its own way: a slightly different origin time and epicentre, a depth that may be measured or set to a default, and a magnitude of its own type. Over the last century the national network has changed, global agencies have relocated older events, and moment magnitudes have become routine only for the larger events since the late 1970s [ekstrom_2012]. A catalogue that spans this history has to choose, for each earthquake, which record to believe for each property.

These choices matter most where they are least visible. Below about Mw 5.5 most events have no measured moment, and their Mw comes from converting mb, ML or Ms; the conversion relations, and which scale is converted, decide how many events sit near the lower limit of a magnitude–frequency fit [check: lolli_2014; lolli_2023]. Depth decides whether an event lies on the plate interface, inside the slab or in the crust, and many depths are agency defaults or fixed by the locator. Historical events before the instrumental era carry magnitudes and locations from documents, with errors of a different kind.

Global catalogues address part of this. ISC-GEM [storchak_2013; digiacomo_2018] and the Centennial catalogue [engdahl_2002] give homogeneous locations and Mw for the larger events since 1904; ISC-EHB and GCCEL [weston_2018; bergman_2023, check] give calibrated depths; the relocated Chilean catalogue [potin_2024] resolves the network era. Recent Chilean compilations [cabello_2025; candia_2026; bravo_2026] each combine these sources with their own rules for their own purposes.

In this report every rule is written down and every value can be traced. Each property (location, depth, magnitude, mechanism) has its own order of sources, set by where each source was measured to be good; each depth and each Mw keeps its own error; magnitude conversions are fitted on Chilean pairs; and every correction of a single event comes from a paper that was read, with its page. On top of the merged catalogue, each event receives weights for the tectonic classes, computed from its depth and depth error against the slab, and its mechanism where one exists.

We present the catalogue [name] ([N] events, [years], 15.5–58° S), its classification and its completeness, and the versions published with it, as input for seismic hazard and for studies of Chilean seismicity.

---

## Version 3: separating interface, in-slab and crustal earthquakes

Hazard on a subduction margin comes from three kinds of earthquakes: on the plate interface, inside the subducting slab, and in the upper-plate crust. They differ in how often they occur, how large they become, and how strongly they shake for their size: in-slab events of intermediate depth release more stress for their moment than interface events of the same size [leyton_2009b, check key and page], and in Chile they occur beneath the central valley and the Andes, where most people live [ruiz_2018]. A hazard model therefore needs to know which earthquakes belong to which family, both to measure the rate of each and to assign each its ground-motion model.

Separating the families is hard because it rests on depth. Most catalogues place an event in a family with a fixed depth or distance rule, for example interface above 50–60 km and in-slab below [poulos_2019; leyton_2009], or a band around a slab model [riedelhornig_2026]. Near the slab top, a depth error of 5–15 km is enough to move an event from one family to another, and many depths, above all before the 1980s and offshore, are agency defaults or poorly constrained. A fixed rule hides this uncertainty and passes it to the rates as if it were known.

National and regional hazard models have handled the problem in different ways: [check each: NZ NSHM 2022 partial class likelihoods (rollins_2024 p. 163); ESHM20 random depths by region (danciu_2021 p. 114); US NSHM 2023 a probabilistic classifier (petersen_2024 p. 30)]. For Chile, a merged catalogue with depth errors and a three-dimensional slab model [hayes_2018] now allows the class to be given as a probability.

In this report each event receives a weight for each class (interface, in-slab, crustal, outer rise), computed from its depth and depth error against Slab2 and from its mechanism, the weights adding up to one. An event far from the slab top takes one class; an event whose depth cannot decide is split, and the rates of each family are the sums of the weights. We first describe how the catalogue is built from its sources, with one Mw and one depth error per event, then the classification and its tests, the completeness, and the versions of the catalogue that bound the classification ([± 12.5 and ± 20 km bands; NonLinLoc depths]).

We present [name] ([N] events, [years], 15.5–58° S) as a classified catalogue for hazard; it is the input of the companion hazard [paper A] and fault [paper B] studies.

---

## What differs between the three
- V1 opens on what hazard needs; the catalogue as an input. Closest to the strategy's "a classified catalogue for hazard".
- V2 opens on the data problem (merging); the classification arrives late. Closest to a classic data report.
- V3 opens on the separation of families; the merge is secondary. Closest to A's five steps, so it overlaps most with A's introduction.
- In all three, other Chilean catalogues get one neutral sentence of purpose, no comparison.
