# BEM relative rates as partition weights (2 Dec 2026; trial, not used)

Pablo, 2 Dec: "use r50 plate for the partition weights". This is CR_03 steps 3 and 4 (`trials/slip_partition/`) with the slip rates of the 70 faults taken from the BEM run with a root to 50 km and the dipping base at plate speed (`data/raw/faults/bem/bem_kin_fm_r50_plate_2026-12-02.csv`, `rel`).

- **Rates:** `rel` × the length-weighted mean of the class rates (1.80 mm/yr), so Σ L·rate of the 70 is that of database A. The rates are 0.27–3.47 mm/yr (median 1.25), and the summed rate goes from 120.0 to 104.6 mm/yr.
- **Sharing:** the CR_03 rule, reading A. Transects every 0.01°, v from A's rake and dip, factor min(1, V / Σ v), with V = 3 and 6.5 mm/yr.
- **SHERIFS:** the reference branch (ψ 0.8, Le2010, 15 km, jump 15 km with the Coulomb filter, the 22 inside), five runs per case. The reference and CR_03 rows are copied from `trials/slip_partition/step4.csv`.

Script `bem_partition.py` (`--run` for SHERIFS); log `bem_partition.log`. Outputs: `bem_sharing.csv`, `step4.csv`, `unspent_per_fault.csv`, `bem_partition.png` and `bem_unspent.png`.

| case | budget, mm/yr | unspent | N(≥ 6) / fit | c SHERIFS | c inversion |
|---|---|---|---|---|---|
| reference (cr-20) | 96.0 | 0.42 | 1.79 | 0.46 | 0.32 |
| class rates, V 3 (CR_03) | 58.7 | 0.37 | 1.40 | 0.51 | 0.47 |
| class rates, V 6.5 (CR_03) | 85.0 | 0.40 | 1.72 | 0.48 | 0.36 |
| BEM weights, no sharing | 83.7 | 0.64 | 1.21 | 0.29 | 0.32 |
| BEM weights, V 3 | 75.2 | 0.63 | 1.11 | 0.29 | 0.36 |
| BEM weights, V 6.5 | 83.7 | 0.65 | 1.17 | 0.28 | 0.32 |

Share of the budget (L × rate) and the part of it left unspent:

| group | budget, class | budget, BEM | unspent, reference | unspent, BEM |
|---|---|---|---|---|
| main traces (34) | 0.87 | 0.45 | 0.35 | 0.41 |
| secondary traces (14) | 0.06 | 0.27 | 0.15 | 0.56 |
| other faults (22) | 0.07 | 0.28 | 0.55 | 0.80 |

- **The BEM weights move half the budget off the main traces** onto the secondary traces and the other faults, which are short. SHERIFS cannot spend that slip in ruptures of the target's size: 80 % of the other faults' budget and 56 % of the secondary traces' stays unspent, 0.64 in all. That is above the 30–40 % at which SHERIFS's own text says a model needs a second look (chartier_2019).
- **N(≥ 6) falls to 1.2 of the fit (1.1 at V = 3)** because slip is left unspent, not because the model matches better: the effective coupling ψ(1 − unspent) drops from 0.46 to 0.29. The inversion's implied coupling does not change without sharing (0.32), because Σ L·rate, and so the moment budget, is kept.
- **The sharing barely acts on the BEM rates.** The NW faults get BEM rates of up to 3.5 mm/yr, and with A's sinistral-reverse rake they take margin-parallel motion the other way. The summed v therefore stays under 3 mm/yr at most latitudes and is negative at 39.5–40° S (`bem_partition.png` a). V = 3 removes 10 % of the summed rate; V = 6.5 trims three faults slightly.
