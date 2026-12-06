# How the UCERF3-form inversion builds the fault MFDs

Drawn by `figures/crustal/inversion_story.py` on CR's toys (`trials/u3_toy/toy.py`): one fault of 100 × 15 km at 3 mm/yr in 5 km subsections, Le2010, b = 1, then two such faults 1 km apart. From 05 on, the code's weights (page_2014 Table 1: slip rows 1 and 100, MFD rows 10) and from 07 the floor of `psha9.crustal.u3`. Inversion in purples, fault 1 blue, fault 2 green, target dark grey dashed.

- **01 Ruptures.** Every run of two or more subsections is a rupture with one magnitude: 190 unknown annual rates. Bins 6.0, 6.1 and 6.4 hold no rupture. *The unknowns are rupture rates, not an MFD.*
- **02 Slip rows.** Each rupture slips D = M0 / (μA) on its subsections. One equation per subsection: the rates times D add up to the slip rate. 20 rows, 190 unknowns, all rates ≥ 0.
- **03 Slip rows alone.** The slip is met exactly, but only 40 ruptures carry a rate and the shape is random. *The slip fixes the moment, not the shape.*
- **04 MFD rows.** One row per bin: the rates in the bin add up to the GR. The shape is the GR now, and 2.85 of the 3 mm/yr is released. *The sums per bin are fixed; which ruptures carry them is not.*
- **05 The system.** G x = d as the code writes it: slip rows divided by the slip rate (weight 1), slip in m/yr (weight 100) and MFD rows divided by the target (weight 10). A full miss costs 1, 0.3 and 10. *An MFD row weighs ten times a slip row.*
- **06 Budget above the target.** With the target at half the slip moment, both demands cannot hold. Equal weights compromise (1.18–1.56 of the target). The code's weights hold the target (1.00–1.01) and leave 1.69 of 3 mm/yr unspent. *The weights decide who wins, and in this form it is the MFD.*
- **07 Floor.** Every rupture gets a minimum rate from a b = 1 GR carrying 1 % of the moment, and the solver works above it. The bin sums do not change. *No rupture is exactly zero in the files.*
- **08 Two faults.** Not linked: twice the one-fault answer, with an arbitrary split between the twin faults. Linked: 364 ruptures across the gap, the only ones above Mw 7.2, take 1.21 of each fault's 3 mm/yr. *Linking extends Mmax and the reach of the target, not its level.*
- **09 One corner.** The exact solver gives 92 of 190 ruptures above the floor (305 of 42 649 on the LOFS, cr-19). In the Mw 7.0 bin only the ruptures that touch a fault end carry rate. *Many splits fit equally well; the exact solver returns one of them.*
- **10 Annealing.** UCERF3's simulated annealing (`u3.anneal`) gives each run a different split with the same misfit (within 0.01 %). The mean of 10 runs keeps the bin sums and spreads the rate over 95 % of the ruptures, which moves where the M ≥ 7 events happen along the fault. *Average many solutions instead of taking one corner.*
- **11 Moment fix.** Two faults at 3 and 0.5 mm/yr, with the target at a third of the slip moment. Without the fix the slow fault releases 0.85 of its slip and the fast one 0.20. With every budget scaled by the implied coupling c = target moment / budget moment = 0.29 (field_2014 p. 1149), both release 0.29. *One coefficient makes the slip deficit the same on every fault.* Annealed mean of 10, as in cr-20.

The same steps on the LOFS itself: `trials/u3_toy/cr-19_jagged.png`, `trials/moment_fix/cr-19_moment_fix.png`, `trials/anneal/cr-19_*_anneal.png`.
