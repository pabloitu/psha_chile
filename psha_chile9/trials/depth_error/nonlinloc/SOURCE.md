# Potin arrival times, trial, not used

Downloaded 21 Nov 2026 from https://gitlab.com/bertrand.potin/chilean_arrival_times-1982-2020 (branch main), doi 10.5281/zenodo.13173435; arrivals of the relocated catalogue of potin_2024.

| file | bytes | sha256 |
|---|---|---|
| CSN_1982-2020_arrival-times.light_ins | 80108970 | 5db712c115c7df4b2d0ebccc1d809edce174ed2736584c6603277a84ca18cba6 |
| CSN_1982-2020_station_list.csv | 9383 | a09bb1a751e64f794c1a4f0ae9eb7a977dd932ebf58c54649f33a30de8727c8d |
| README.md | 4853 | 8ba12226b272706b1516bf6ac8e700ecc097408665824f0a10a5c5646295bed6 |

Content check: 118 004 events (as the README and our Potin table); 2 035 962 pick lines (P 1 102 293, S 933 669), against 1 917 958 in the README (the difference is exactly the number of events, cause not found). Picks per event: median 16, 10th percentile 9, minimum 5. Normalized RMS: median 0.83, 90th percentile 1.69. Pick uncertainties are class values (0.12–0.68 s). First event matches the catalogue (1982-01-08 00:32, depth 11.7341 km).

If the per-event depth errors are adopted, DATA freezes these files under data/raw/catalog/ with a MANIFEST row.
