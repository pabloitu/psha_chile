# Catalog explainer, part 1: large earthquakes (historical and since 1900)

For the deck to a seismologist collaborator (4 Nov 2026). Catalog: `results/cat_handler_2/frozen/2026-11-04/catalog.csv`
(sha256 27e584a2…, 50 214 events, DECISIONS 35 classification). Magnitudes are the catalog's (Cabello et al. 2025, with
the Ruiz and Madariaga 2018 overrides), not the A2 magnitude correction; for M ≥ 7 the two barely differ, because these
magnitudes come from CERESIS-GEM, ISC-GEM, GCMT or the paper. Locations are the catalog's (for historical events the
damage-based epicentre of CERESIS, often a city). Names are those of Ruiz and Madariaga (2018) where the event matched
one of their 69 events; unnamed rows are not discussed in the paper.

## Where the large events come from

| period | M ≥ 7 events | magnitude source | depth status | families |
|---|---|---|---|---|
| 1513–1899 | 55 | CERESIS-GEM 52, paper 3 (1751, 1880 magnitudes; Pica 1768 added) | assigned 42, "free" 12, missing 1 | interface 41, in-slab 6, crustal 3, excluded 5 |
| 1900–1963 | 59 | ISC-GEM 33, ISC 11, CERESIS-GEM 8, paper 5, other 2 | free 31, fixed (default) 27, missing 1 | interface 30, in-slab 20, crustal 3, excluded 6 |
| 1964–2022 | 43 | GCMT 23, paper 12, ISC-GEM 4, CSN 3, USGS 1 | free 35, filled 4, fixed 2, relocated 2 | interface 27, in-slab 10, crustal 2, excluded 4 |

- **CERESIS-GEM** (the GEM historical catalogue of South America): magnitude and a damage-based epicentre. Its depth is
  an estimate, not a measurement.
- **ISC-GEM** (1904 on): re-located, Mw from moment or converted surface-wave magnitudes; its depth is often a default
  (15, 20, 25, 30, 35 km), treated as unknown.
- **GCMT** (1976 on): Mw from the moment tensor; the catalog takes the ComCat hypocentre for GCMT-located events.
- **Ruiz and Madariaga (2018)** is authoritative for the class and magnitude of its events (DECISIONS 28): 22
  magnitudes and 14 classes are taken from it, three events are added from it (Pica 1768, the Valdivia 1960 foreshock,
  the Maule 2010 outer-rise event).

## How large historical events get their class

Almost every event before 1900 has no usable depth (assigned), so it is classified by **position** relative to Slab2,
not by depth:
- over a slab top shallower than 65 km (the historical reach, IF_MAX_TOP_HIST), no mechanism → **interface**
  (rule `unk_nomech`); that is 36 of the 41 historical interface events (3 more by their CERESIS depth in the interface band, 1 by the pre-1930 rule, 1 by the paper);
- over a deeper slab → **unresolved** (rule `unk_deep`, no family): 1687 M7.2 (Aconcagua valley), 1850 M7.0 (Cajón del
  Maipo), 1870 M7.4 (Calama);
- the paper overrides the rule where it disagrees: Santiago 1647 M8.4 → intraslab, Illapel 1880 → interface, Pica 1768
  → intermediate-depth, the Magallanes–Fagnano events 1879 and 1949 → Patagonia crustal.

From 1900 to 1963 most large events have ISC-GEM default depths. Since 4 Nov the unknown-depth interface rule reaches a
65 km slab top for default depths before 1964 too (DECISIONS 25, EARLY_YEAR), which puts e.g. 1920 M7.4 and the
1960 Valdivia aftershocks in the interface.

## Points to verify (found while building these tables)

1. **12 historical CERESIS events (15 of all magnitudes) carry depth status `free`, so their depth is treated as real.**
   The values are the round CERESIS values of the assigned ones (88.4, 64.5, 47.9 km), so they look like estimates
   without the flag. They decide classes: 1715 M7.5 and 1716 M7.1 (17.3°S) → intermediate-depth; 1782 M7.0 and
   1692 M7.0 → intermediate-depth; 1894 M7.5 (San Juan) and 1861 M7.0 (Mendoza) → backarc; 1817 M7.0 → unresolved.
   Proposed rule: treat every CERESIS depth before 1900 as assigned. Check the effect before deciding.
2. **Arauco 2011 is in the catalog twice** (CSN 96048, 20:20:11, overridden to interface Mw 7.1; GCMT 96047,
   20:20:17, M7.1, 59 km apart). Part of the 47 missed duplicate pairs at M ≥ 5.5 (PLAN 3a).
3. **2014-04-01 23:58 M7.0 (GCMT, 19.60°S 71.14°W, 12 km)**, 11 minutes after the Iquique mainshock: check whether
   it is a real event or a GCMT sub-event / duplicate of the mainshock. (2015-09-16 23:18 M7.1, 23 min after Illapel,
   and 1960-05-22 10:30 M7.1 in the Concepción–Valdivia sequence look like real aftershocks.)
4. **Assumed values:** Pica 1768 M7.7 is the paper's lower bound (> 7.7); the Valdivia foreshock's time (18:56) and
   longitude are assumed; Valdivia 1960 M9.5 has an ISC-GEM default depth of 25 km (interface by its mechanism).
5. **Peru at the northern edge:** 1513, 1590, 1604 (Arica), 1715, 1716, 1868 (southern Peru M9.0) and 2001-07-07
   (aftershock of Arequipa) lie between 17.0 and 17.5°S, inside the domain.
6. **Unresolved M ≥ 7 events** (no family, so they enter no fit): 1687, 1817, 1850, 1870, 1909 (deep), 1920-08-03,
   1941, 1949-04-25, 1970-06-14 (Patagonia). See DECISIONS 25 and 29: a fit sensitivity, not hand classes.

## Suggested slides

1. Map of the M ≥ 7 events coloured by class, named where the paper names them (`results/cat_handler_2/slides/
   06_map_families.png` style, or the viewer).
2. Magnitude against time by class (`slides/11_large_events.png`): the three eras and their sources.
3. One table: the named great events (M ≥ 8) with lat, lon, class and source (below).
4. One slide on how historical events are classified (position, not depth) and the open ones (points 1, 6).

### Great events (M ≥ 8) for slide 3

| date | name | M | lat | lon | class |
|---|---|---|---|---|---|
| 1513 | (Peru–Chile border) | 8.7 | -17.21 | -72.30 | interface |
| 1543 | (Tarapacá) | 8.7 | -19.00 | -70.80 | interface |
| 1570-02-08 | (Concepción) | 8.3 | -36.75 | -73.50 | interface |
| 1575-12-16 | Valdivia 1575 | 9.1 | -39.80 | -73.96 | interface |
| 1604-11-24 | Arica 1604 | 8.7 | -17.40 | -71.90 | interface |
| 1647-05-14 | Santiago 1647 | 8.4 | -33.00 | -72.00 | intraslab (paper) |
| 1657-03-15 | (Concepción) | 8.0 | -36.83 | -73.03 | interface |
| 1730-07-08 | Central Chile 1730 | 9.1 | -33.05 | -71.63 | interface |
| 1751-05-25 | Concepción 1751 | 9.0 | -36.83 | -73.03 | interface |
| 1819-04-11 | Copiapó 1819 | 8.5 | -27.85 | -71.45 | interface |
| 1822-11-20 | Valparaíso 1822 | 8.3 | -32.55 | -71.93 | interface |
| 1835-02-20 | Concepción 1835 | 8.5 | -36.13 | -73.35 | interface |
| 1837-11-07 | Valdivia 1837 | 8.8 | -43.15 | -74.35 | interface |
| 1868-08-13 | Southern Peru 1868 | 9.0 | -17.15 | -72.15 | interface |
| 1877-05-10 | Iquique 1877 | 8.8 | -20.65 | -70.47 | interface |
| 1906-08-17 | Valparaíso 1906 | 8.2 | -33.00 | -72.00 | interface |
| 1922-11-10 | Atacama 1922 | 8.5 | -28.50 | -71.50 | interface |
| 1949-12-17 | (Tierra del Fuego) | 8.0 | -54.00 | -71.00 | Patagonia crustal (Magallanes–Fagnano) |
| 1950-12-09 | Calama 1950 | 8.0 | -23.98 | -67.91 | intermediate-depth |
| 1960-05-21 | Concepción 1960 | 8.1 | -37.82 | -73.35 | interface |
| 1960-05-22 | Valdivia 1960 | 9.5 | -38.14 | -73.41 | interface |
| 1985-03-03 | Valparaíso 1985 | 8.0 | -33.12 | -71.62 | interface |
| 1995-07-30 | Antofagasta 1995 | 8.0 | -23.36 | -70.31 | interface |
| 2010-02-27 | Maule 2010 | 8.8 | -36.12 | -72.90 | interface |
| 2014-04-01 | Iquique 2014 | 8.2 | -19.63 | -70.54 | interface |
| 2015-09-16 | Illapel 2015 | 8.3 | -31.38 | -71.77 | interface |

Names in parentheses are added here for orientation, not from the paper.

## All M ≥ 7 events, 1513–1899 (55)

| date | name (Ruiz & Madariaga 2018) | M | M source | lat | lon | depth km | depth status | class | rule | R&M class |
|---|---|---|---|---|---|---|---|---|---|---|
| 1513-01-01 |  | 8.7 | CERESIS-GEM | -17.21 | -72.30 | 30 | free | interface | band_nomech |  |
| 1520-01-01 |  | 7.4 | CERESIS-GEM | -40.00 | -74.00 | 24 | assigned | interface | unk_nomech |  |
| 1543-01-01 |  | 8.7 | CERESIS-GEM | -19.00 | -70.80 | 47 | assigned | interface | unk_nomech |  |
| 1562-10-28 |  | 7.7 | CERESIS-GEM | -38.70 | -73.15 | 43 | assigned | interface | unk_nomech |  |
| 1570-02-08 |  | 8.3 | CERESIS-GEM | -36.75 | -73.50 | 36 | assigned | interface | unk_nomech |  |
| 1575-03-17 |  | 7.8 | CERESIS-GEM | -33.40 | -71.90 | 77 | assigned | interface | unk_nomech |  |
| 1575-12-16 | Valdivia 1575 | 9.1 | CERESIS-GEM | -39.80 | -73.96 | 52 | assigned | interface | unk_nomech | interface |
| 1590-01-01 |  | 7.7 | CERESIS-GEM | -17.20 | -72.90 | 22 | free | interface | band_nomech |  |
| 1604-11-24 | Arica 1604 | 8.7 | CERESIS-GEM | -17.40 | -71.90 | 35 | free | interface | band_nomech | interface |
| 1604-12-01 |  | 7.4 | CERESIS-GEM | -29.90 | -71.25 | 43 | assigned | interface | unk_nomech |  |
| 1615-09-17 | Arica 1615 | 7.9 | CERESIS-GEM | -19.10 | -70.90 | 65 | assigned | interface | unk_nomech | interface |
| 1639-12-01 |  | 7.4 | CERESIS-GEM | -29.95 | -71.35 | 39 | assigned | interface | unk_nomech |  |
| 1647-05-14 | Santiago 1647 | 8.4 | CERESIS-GEM | -33.00 | -72.00 | 30 | assigned | intraslab | override | intraslab |
| 1657-03-15 |  | 8.0 | CERESIS-GEM | -36.83 | -73.03 | 35 | assigned | interface | unk_nomech |  |
| 1681-03-10 |  | 7.2 | CERESIS-GEM | -18.50 | -70.35 | 65 | assigned | interface | unk_nomech |  |
| 1687-07-12 |  | 7.2 | CERESIS-GEM | -32.75 | -70.73 | 71 | assigned | unresolved | unk_deep |  |
| 1692-09-13 |  | 7.0 | CERESIS-GEM | -25.40 | -64.80 | 88 | free | intermediate-depth | deep_above |  |
| 1715-08-23 |  | 7.5 | CERESIS-GEM | -17.30 | -70.80 | 88 | free | intermediate-depth | deep_slab |  |
| 1716-02-06 |  | 7.1 | CERESIS-GEM | -17.20 | -71.20 | 88 | free | intermediate-depth | deep_slab |  |
| 1730-07-08 | Central Chile 1730 | 9.1 | CERESIS-GEM | -33.05 | -71.63 | 33 | assigned | interface | unk_nomech | interface |
| 1737-12-24 | Valdivia 1737 | 7.8 | CERESIS-GEM | -39.80 | -73.90 | 52 | assigned | interface | unk_nomech | interface |
| 1751-05-25 | Concepcion 1751 | 9.0 | override | -36.83 | -73.03 | 35 | assigned | interface | unk_nomech | interface |
| 1768-01-01 | Pica 1768 | 7.7 | RM2018 | -20.48 | -69.33 | – | missing | intermediate-depth | override | intraslab |
| 1782-05-22 |  | 7.0 | CERESIS-GEM | -33.00 | -69.20 | 88 | free | intermediate-depth | deep_above |  |
| 1796-03-30 |  | 7.8 | CERESIS-GEM | -27.35 | -70.25 | 55 | assigned | interface | unk_nomech |  |
| 1817-07-04 |  | 7.0 | CERESIS-GEM | -28.00 | -64.50 | 65 | free | unresolved | deep_mid |  |
| 1819-04-11 | Copiapo 1819 | 8.5 | CERESIS-GEM | -27.85 | -71.45 | 55 | assigned | interface | unk_nomech | interface |
| 1822-11-20 | Valparaiso 1822 | 8.3 | CERESIS-GEM | -32.55 | -71.93 | 33 | assigned | interface | unk_nomech | interface |
| 1822-11-25 |  | 7.4 | CERESIS-GEM | -33.05 | -71.63 | 34 | assigned | interface | unk_nomech |  |
| 1829-09-26 |  | 7.0 | CERESIS-GEM | -33.05 | -71.63 | 33 | assigned | interface | unk_nomech |  |
| 1831-10-08 |  | 7.8 | CERESIS-GEM | -18.50 | -71.60 | 65 | assigned | interface | unk_nomech |  |
| 1833-04-25 |  | 7.4 | CERESIS-GEM | -28.46 | -71.25 | 28 | assigned | interface | unk_nomech |  |
| 1833-09-18 |  | 7.2 | CERESIS-GEM | -18.25 | -71.01 | 102 | free | interface | pre_year |  |
| 1833-09-18 |  | 7.4 | CERESIS-GEM | -18.50 | -70.35 | 65 | assigned | interface | unk_nomech |  |
| 1835-02-20 | Concepcion 1835 | 8.5 | CERESIS-GEM | -36.13 | -73.35 | 35 | assigned | interface | unk_nomech | interface |
| 1837-11-07 | Valdivia 1837 | 8.8 | CERESIS-GEM | -43.15 | -74.35 | 52 | assigned | interface | unk_nomech | interface |
| 1843-12-17 |  | 7.4 | CERESIS-GEM | -29.90 | -71.25 | 43 | assigned | interface | unk_nomech |  |
| 1845-06-04 |  | 7.4 | CERESIS-GEM | -18.50 | -70.35 | 65 | assigned | interface | unk_nomech |  |
| 1847-03-08 |  | 7.4 | CERESIS-GEM | -32.45 | -71.27 | 48 | assigned | interface | unk_nomech |  |
| 1847-10-08 |  | 7.2 | CERESIS-GEM | -31.61 | -71.18 | 53 | assigned | interface | unk_nomech |  |
| 1849-12-17 |  | 7.5 | CERESIS-GEM | -29.95 | -71.37 | 38 | assigned | interface | unk_nomech |  |
| 1850-12-06 |  | 7.0 | CERESIS-GEM | -33.51 | -70.12 | 94 | assigned | unresolved | unk_deep |  |
| 1851-04-02 |  | 7.0 | CERESIS-GEM | -33.22 | -71.77 | 43 | assigned | interface | unk_nomech |  |
| 1851-05-26 |  | 7.5 | CERESIS-GEM | -27.35 | -70.35 | 55 | assigned | interface | unk_nomech |  |
| 1859-10-05 |  | 7.7 | CERESIS-GEM | -27.24 | -71.24 | 55 | assigned | interface | unk_nomech |  |
| 1861-03-20 |  | 7.0 | CERESIS-GEM | -32.90 | -68.90 | 48 | free | backarc | backarc |  |
| 1868-08-13 | Southern Peru 1868 | 9.0 | CERESIS-GEM | -17.15 | -72.15 | 45 | assigned | interface | unk_nomech | interface |
| 1869-08-24 |  | 7.5 | CERESIS-GEM | -19.55 | -70.23 | 48 | assigned | interface | unk_nomech |  |
| 1870-04-22 |  | 7.4 | CERESIS-GEM | -22.47 | -68.93 | 80 | assigned | unresolved | unk_deep |  |
| 1871-10-05 |  | 7.2 | CERESIS-GEM | -20.20 | -70.17 | 44 | assigned | interface | unk_nomech |  |
| 1877-05-10 | Iquique 1877 | 8.8 | CERESIS-GEM | -20.65 | -70.47 | 48 | assigned | interface | unk_nomech | interface |
| 1878-01-23 |  | 7.8 | CERESIS-GEM | -20.05 | -77.00 | 40 | free | outer rise | outer_rise |  |
| 1879-02-02 |  | 7.2 | CERESIS-GEM | -53.00 | -70.67 | – | assigned | Patagonia crustal | override |  |
| 1880-08-15 | Illapel 1880 | 7.5 | override | -31.10 | -71.18 | 53 | assigned | interface | override | interface |
| 1894-10-27 |  | 7.5 | CERESIS-GEM | -30.50 | -68.40 | 30 | free | backarc | backarc |  |

## All M ≥ 7 events, 1900–2022 (102)

| date | name (Ruiz & Madariaga 2018) | M | M source | lat | lon | depth km | depth status | class | rule | R&M class |
|---|---|---|---|---|---|---|---|---|---|---|
| 1906-08-17 | Valparaiso 1906 | 8.2 | CERESIS-GEM | -33.00 | -72.00 | 25 | free | interface | band_nomech | interface |
| 1909-05-17 |  | 7.0 | ISC | -20.00 | -64.00 | 250 | fixed | unresolved | unk_deep |  |
| 1909-06-08 |  | 7.7 | ISC-GEM | -26.15 | -70.50 | 35 | fixed | interface | unk_nomech |  |
| 1910-10-04 |  | 7.2 | CERESIS-GEM | -22.20 | -70.15 | 40 | free | interface | band_nomech |  |
| 1911-09-15 |  | 7.2 | ISC-GEM | -20.18 | -71.29 | 15 | fixed | outer rise | outer_rise |  |
| 1914-01-30 |  | 7.7 | ISC-GEM | -34.76 | -73.31 | 15 | fixed | interface | unk_nomech |  |
| 1914-02-26 |  | 7.1 | ISC | -18.00 | -67.00 | 130 | free | intermediate-depth | deep_above |  |
| 1915-06-06 |  | 7.5 | ISC | -18.50 | -68.50 | 160 | free | intermediate-depth | arc_slab |  |
| 1918-05-20 |  | 7.5 | ISC-GEM | -29.18 | -71.93 | 20 | fixed | interface | unk_nomech |  |
| 1918-12-04 | Copiapo 1918 | 7.8 | override | -26.46 | -70.65 | 40 | free | interface | band_nomech | interface |
| 1919-03-02 |  | 7.2 | ISC-GEM | -41.00 | -73.50 | 35 | fixed | interface | unk_nomech |  |
| 1920-08-03 |  | 7.0 | ISC-GEM | -27.48 | -67.87 | 15 | fixed | unresolved | unk_deep |  |
| 1920-08-20 |  | 7.0 | ISC-GEM | -37.91 | -72.89 | 15 | fixed | interface | unk_nomech |  |
| 1920-12-10 |  | 7.4 | ISC-GEM | -39.10 | -73.00 | 25 | fixed | interface | unk_nomech |  |
| 1921-10-20 |  | 7.2 | ISC | -19.87 | -68.77 | 117 | free | intermediate-depth | arc_slab |  |
| 1922-03-28 |  | 7.2 | CERESIS-GEM | -21.00 | -68.00 | 90 | free | intermediate-depth | deep_above |  |
| 1922-11-10 | Atacama 1922 | 8.5 | ISC-GEM | -28.50 | -71.50 | 25 | fixed | interface | unk_nomech | interface |
| 1927-04-14 | Mendoza 1927 | 7.2 | ISC | -32.53 | -69.40 | 110 | free | intermediate-depth | arc_slab | intraslab |
| 1927-11-21 |  | 7.0 | ISC-GEM | -44.86 | -72.69 | 15 | fixed | intra-arc | arc_unk_noslab |  |
| 1928-11-20 |  | 7.0 | ISC-GEM | -23.16 | -70.06 | 45 | free | interface | band_nomech |  |
| 1928-12-01 | Talca 1928 | 7.7 | override | -35.50 | -72.90 | 40 | free | interface | cone | interface |
| 1928-12-02 |  | 7.2 | ISC-GEM | -35.71 | -72.74 | 30 | fixed | interface | unk_nomech |  |
| 1929-10-19 |  | 7.5 | CERESIS-GEM | -23.00 | -69.00 | 100 | free | intermediate-depth | deep_slab |  |
| 1931-03-18 |  | 7.0 | ISC-GEM | -31.70 | -72.00 | 35 | fixed | interface | unk_nomech |  |
| 1933-02-23 |  | 7.7 | ISC-GEM | -20.52 | -70.19 | 35 | fixed | interface | unk_nomech |  |
| 1933-10-25 |  | 7.0 | ISC | -23.65 | -66.43 | 205 | free | Jujuy nest | nest |  |
| 1936-03-01 |  | 7.0 | CSN-improved | -40.00 | -72.50 | 120 | free | intermediate-depth | deep_slab |  |
| 1936-07-13 | Taltal 1936 | 7.5 | ISC-GEM | -24.72 | -70.16 | 35 | fixed | interface | unk_nomech | unknown |
| 1939-01-24 | Chillan 1939 | 7.8 | override | -36.30 | -72.21 | 100 | free | intermediate-depth | deep_slab | intraslab |
| 1939-04-18 |  | 7.4 | ISC-GEM | -27.22 | -70.88 | 35 | fixed | interface | unk_nomech |  |
| 1940-10-04 |  | 7.2 | ISC-GEM | -19.98 | -70.42 | 35 | fixed | interface | unk_nomech |  |
| 1941-04-03 |  | 7.2 | ISC | -23.12 | -66.59 | 200 | fixed | unresolved | unk_deep |  |
| 1943-03-14 |  | 7.2 | ISC | -19.67 | -68.97 | 120 | free | intermediate-depth | arc_slab |  |
| 1943-04-06 | Illapel 1943 | 7.9 | override | -31.26 | -72.00 | 35 | fixed | interface | unk_nomech | interface |
| 1945-09-13 | Santiago 1945 | 7.1 | override | -33.76 | -70.42 | 92 | free | intermediate-depth | arc_slab | intraslab |
| 1946-08-02 |  | 7.0 | ISC-GEM | -26.45 | -70.57 | 39 | free | interface | band_nomech |  |
| 1948-05-11 |  | 7.4 | CERESIS-GEM | -17.90 | -71.80 | 30 | free | interface | band_nomech |  |
| 1949-04-20 |  | 7.0 | ISC-GEM | -37.63 | -72.71 | 58 | free | intermediate-depth | deep_slab |  |
| 1949-04-25 |  | 7.2 | CERESIS-GEM | -19.75 | -69.11 | 70 | free | unresolved | deep_mid |  |
| 1949-05-30 |  | 7.0 | ISC | -20.58 | -68.41 | 98 | free | intermediate-depth | arc_slab |  |
| 1949-12-17 |  | 8.0 | ISC-GEM | -54.00 | -71.00 | 10 | free | Patagonia crustal | override |  |
| 1950-12-09 | Calama 1950 | 8.0 | ISC-GEM | -23.98 | -67.91 | 114 | free | intermediate-depth | arc_slab | intraslab |
| 1952-09-21 |  | 7.2 | ISC | -22.22 | -65.81 | 268 | free | intermediate-depth | deep_slab |  |
| 1953-05-06 |  | 7.7 | ISC-GEM | -37.09 | -72.87 | 66 | free | intraslab | band_intraslab |  |
| 1953-12-07 |  | 7.4 | ISC | -22.43 | -68.69 | 106 | free | intermediate-depth | arc_slab |  |
| 1955-04-19 |  | 7.0 | ISC-GEM | -30.13 | -71.94 | 15 | fixed | interface | unk_nomech |  |
| 1956-01-08 |  | 7.0 | ISC-GEM | -18.97 | -70.51 | 52 | free | interface | band_nomech |  |
| 1957-11-29 |  | 7.7 | ISC-GEM | -20.95 | -66.71 | 232 | free | intermediate-depth | deep_slab |  |
| 1959-06-14 |  | 7.1 | ISC-GEM | -20.41 | -68.86 | 109 | free | intermediate-depth | arc_slab |  |
| 1960-05-21 | Concepcion 1960 | 8.1 | ISC-GEM | -37.82 | -73.35 | 25 | fixed | interface | unk_nomech | interface |
| 1960-05-22 |  | 7.1 | ISC-GEM | -37.77 | -73.02 | 25 | fixed | interface | unk_nomech |  |
| 1960-05-22 | Valdivia 1960 foreshock | 7.8 | RM2018 | -37.90 | -73.40 | – | missing | interface | unk_nomech | interface |
| 1960-05-22 | Valdivia 1960 | 9.5 | ISC-GEM | -38.14 | -73.41 | 25 | fixed | interface | unk_cone | interface |
| 1960-06-06 | Aysen 1960 slow event | 7.7 | ISC-GEM | -45.78 | -72.89 | 15 | fixed | intra-arc | override | crustal |
| 1960-06-20 |  | 7.2 | ISC-GEM | -38.15 | -72.92 | 25 | fixed | interface | unk_nomech |  |
| 1960-11-01 |  | 7.4 | CERESIS-GEM | -38.47 | -75.03 | 20 | free | outer rise | outer_rise |  |
| 1960-12-02 |  | 7.3 | ISC-GEM | -24.73 | -70.30 | 35 | fixed | interface | unk_nomech |  |
| 1961-09-13 |  | 7.0 | CERESIS-GEM | -41.70 | -75.20 | 40 | free | intraslab | band_intraslab |  |
| 1962-02-14 |  | 7.2 | ISC-GEM | -37.84 | -72.89 | 30 | fixed | interface | unk_cone |  |
| 1965-03-28 | La Ligua 1965 | 7.4 | ISC-GEM | -32.52 | -71.23 | 70 | free | intraslab | band_intraslab | intraslab |
| 1966-12-28 | Taltal 1966 | 7.7 | ISC-GEM | -25.49 | -70.55 | 25 | fixed | interface | override | interface |
| 1967-03-13 |  | 7.2 | CSN-improved | -40.12 | -74.68 | 23 | free | interface | band_nomech |  |
| 1967-12-21 | Tocopilla 1967 | 7.4 | override | -21.86 | -69.94 | 45 | free | interface | cone | interface |
| 1970-06-14 |  | 7.0 | ISC-GEM | -52.03 | -74.07 | 15 | fixed | unresolved | pat_deep |  |
| 1971-07-09 | La Ligua 1971 | 7.8 | override | -32.60 | -71.08 | 60 | free | interface | override | interface |
| 1974-01-02 |  | 7.0 | ISC-GEM | -22.50 | -68.20 | 120 | free | intermediate-depth | arc_slab |  |
| 1974-08-18 |  | 7.0 | CSN-improved | -38.45 | -73.43 | 36 | free | interface | cone |  |
| 1975-05-10 | Arauco 1975 | 7.7 | override | -38.15 | -72.98 | 18 | filled | interface | override | interface |
| 1976-11-30 |  | 7.2 | GCMT | -20.44 | -68.76 | 78 | free | intermediate-depth | deep_above |  |
| 1977-11-23 |  | 7.5 | GCMT | -31.11 | -67.75 | 21 | filled | backarc | backarc |  |
| 1981-10-16 | Papudo 1981 | 7.2 | override | -33.14 | -72.91 | 24 | free | outer rise | outer_rise | outer_rise |
| 1983-10-04 | Copiapo 1983 | 7.7 | override | -26.58 | -70.55 | 29 | free | interface | cone | interface |
| 1985-03-03 | Valparaiso 1985 | 8.0 | override | -33.12 | -71.62 | 40 | free | interface | cone | interface |
| 1985-03-04 |  | 7.4 | GCMT | -33.23 | -71.76 | 33 | free | intraslab | band_mech |  |
| 1985-04-09 |  | 7.2 | GCMT | -34.12 | -71.56 | 46 | free | interface | cone |  |
| 1987-03-05 | Antofagasta 1987 | 7.6 | override | -24.49 | -70.17 | 27 | free | interface | override | interface |
| 1987-08-08 | Arica 1987 | 7.0 | GCMT | -19.18 | -70.05 | 19 | free | intermediate-depth | override | intraslab |
| 1988-01-19 |  | 7.0 | GCMT | -24.75 | -70.60 | 21 | free | interface | cone |  |
| 1988-02-05 |  | 7.2 | GCMT | -24.77 | -70.37 | 17 | free | interface | cone |  |
| 1988-04-12 |  | 7.1 | GCMT | -17.32 | -72.40 | 54 | free | interface | cone |  |
| 1993-05-24 |  | 7.0 | GCMT | -23.22 | -66.64 | 238 | free | intermediate-depth | deep_slab |  |
| 1995-07-30 | Antofagasta 1995 | 8.0 | GCMT | -23.36 | -70.31 | 47 | free | interface | cone | interface |
| 1997-01-23 |  | 7.1 | GCMT | -22.06 | -65.69 | 267 | free | intermediate-depth | deep_slab |  |
| 1997-10-15 | Punitaqui 1997 | 7.1 | GCMT | -30.93 | -71.22 | 58 | free | intermediate-depth | override | intraslab |
| 1998-01-30 |  | 7.0 | GCMT | -23.91 | -70.21 | 42 | free | interface | cone |  |
| 2000-05-12 |  | 7.2 | GCMT | -23.70 | -66.55 | 227 | free | Jujuy nest | nest |  |
| 2001-04-09 | Papudo 2001 | 7.0 | override | -32.74 | -73.27 | 4 | filled | outer rise | outer_rise | outer_rise |
| 2001-07-07 |  | 7.6 | GCMT | -17.50 | -71.82 | 25 | free | interface | cone |  |
| 2005-06-13 | Tarapaca 2005 | 7.8 | GCMT | -19.99 | -69.20 | 116 | free | intermediate-depth | deep_slab | intraslab |
| 2007-11-14 | Tocopilla 2007 | 7.8 | override | -22.34 | -69.98 | 43 | free | interface | cone | interface |
| 2010-02-27 | Maule 2010 | 8.8 | GCMT | -36.12 | -72.90 | 30 | free | interface | cone | interface |
| 2010-02-27 | Maule outer rise 2010 | 7.4 | USGS | -37.77 | -75.05 | 20 | filled | outer rise | outer_rise | outer_rise |
| 2010-03-11 | Pichilemu 2010a | 7.0 | CSN-improved | -34.53 | -72.13 | 16 | free | forearc | remark | crustal |
| 2011-01-02 | Arauco 2011 | 7.1 | override | -38.37 | -74.03 | 3 | relocated_cabello | interface | override | interface |
| 2011-01-02 |  | 7.1 | GCMT | -38.35 | -73.33 | 24 | free | interface | cone |  |
| 2012-03-25 | Constitucion 2012 | 7.2 | override | -35.24 | -72.12 | 50 | relocated_potin | interface | override | interface |
| 2014-04-01 | Iquique 2014 | 8.2 | GCMT | -19.63 | -70.54 | 26 | free | interface | cone | interface |
| 2014-04-01 |  | 7.0 | GCMT | -19.60 | -71.14 | 12 | free | interface | cone |  |
| 2014-04-03 | Iquique aftershock 2014 | 7.7 | GCMT | -20.59 | -70.49 | 12 | free | interface | cone | interface |
| 2015-09-16 | Illapel 2015 | 8.3 | override | -31.38 | -71.77 | 26 | free | interface | cone | interface |
| 2015-09-16 |  | 7.1 | GCMT | -31.49 | -71.42 | 36 | free | interface | cone |  |
| 2016-12-25 | Chiloe 2016 | 7.6 | GCMT | -43.62 | -73.76 | 22 | free | interface | override | interface |
