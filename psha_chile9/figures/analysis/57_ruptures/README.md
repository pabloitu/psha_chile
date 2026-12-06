# Multi-fault ruptures of the crustal model (cr-21)

One map per whole-fault multi-trace rupture of the reference branch, jump 15 km with the Coulomb filter (j15c), drawn by
`figures/crustal/ruptures.py` from `runs/crustal/cr-21/tables/mf_scenarios.csv`. Red: the rupture's traces; grey: the
other traces of the Liquiñe–Ofqui and Magallanes–Fagnano systems. File names: rank by decreasing length (001 the
longest), length, system, number of traces. The tag gives the summed trace length, the traces and the rate-weighted Mw.

- `j15c_allowed/` (118 maps): the ruptures in the model. Liquiñe–Ofqui
  97: the scenarios of the UCERF3 path rules at 15 km that pass the Coulomb filter
  (walked from one end, no jump onto a receiver with a negative change); Magallanes–Fagnano
  21: every contiguous run of its sections (no jump distance, no filter).
  Rates and Mw from the SHERIFS branch psi 0.8, 15 km, Le2010.
- `j15c_not_allowed/` (24 maps): the Liquiñe–Ofqui scenarios at 15 km that the
  Coulomb filter removes from the model. Rates and Mw from the tornado row without the filter (j15n).
- `index.csv` in each folder: rank, file, scenario (trace indices of `multifault.system`), system, n, L (km), mw, rate
  (per year, all bins), branch of the rate, trace names and fids, pass_coulomb, min_fwd and min_bwd (smallest Coulomb
  change along the rupture, MPa per m of slip, walked each way).

Longest allowed rupture: 490 km, 7 traces (Magallanes–Fagnano), Mw 7.8.

Not drawn, the jump rows of the tornado (passing the filter, of all scenarios): 10 km: Liquiñe–Ofqui 46 of 52, Magallanes–Fagnano 21 of 21; 20 km: Liquiñe–Ofqui 114 of 229, Magallanes–Fagnano 21 of 21.
