<!--
SPDX-FileCopyrightText: 2026 Cade Summers
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# Findings by tab

Built by `build_findings_md.py` from `agent_output/`, where each finding's full evidence is. Verdicts are defined in `BRIEF.md`; the summary is `REPORT.md`. Row numbers are those of 17 December 2026.

## 100 Brightest Stars

1 bad_citation, 9 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| bad_citation | low | 32 | zet Ori | Host luminosity (L-sun) | 250000, citing Hummel et al. 2013 | no luminosity printed | [source](https://arxiv.org/abs/1306.0330) |
| differs | medium | 65 | gam Cas | IAU official designation | (blank) | Tiansi | [source](https://exopla.net/star-names/modern-iau-star-names/) |
| differs | medium | 79 | alf Lup | IAU official designation | (blank) | Uridim | [source](https://exopla.net/star-names/modern-iau-star-names/) |
| differs | medium | 97 | zet Cen | IAU official designation | (blank) | Leepwal | [source](https://exopla.net/star-names/modern-iau-star-names/) |
| differs | low | 97 | zet Cen | Variable type | not variable | HB+VAR, V 2.52 to 2.55 | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=B/vsx/vsx) |
| differs | low | 85 | alf Phe | Variable type | not variable | ORG, V 2.38 to 2.39 | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=B/vsx/vsx) |
| differs | low |  | bet Tau, zet Ori, alf Per, del CMa, eta UMa, alf Ari, gam Leo | Variable type | (blank) | ACV, VAR, VAR, VAR, SPB, LB, RS | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=B/vsx/vsx) |
| differs | low | 4 | alf Cen | Distance uncertainty (ly) | (blank, with alf Aur, alf Tau, bet Gem, alf Leo, alf Gem, alf Ari, zet UMa) | published for all eight | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=I/311/hip2) |
| differs | low | 33 | gam2 Vel | Apparent magnitude (V), Apparent rank | 1.75 | 1.65 if gam1 Vel is added | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=I/239/hip_main) |
| differs | low | 15 | alf Tau | Stars in system | 1 | 2 | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/MNRAS/389/869) |

## 100 Nearest Black Holes

1 unsubstantiated, 3 wrong, 1 bad_citation, 4 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | high | 57 | M63 (NGC 5055) nucleus | Status | Confirmed; log M 8.92 | an outflow, or a counter-rotating disk possibly hosting a 9e8 Msun object | [source](https://arxiv.org/abs/astro-ph/0411001) |
| wrong | high |  | NGC 7331, 4203, 5005, 4143, 4278, 3992, 3953, 4698 (nuclei; rows 75, 84, 87, 88, 91, 93, 94, 106) | Status | 'Confirmed', 'Rough gas-kinematic mass' | upper limits only | [source](https://arxiv.org/abs/1109.6265) |
| wrong | high |  | (same eight nuclei) | Mass (Msun) | masses from 21 to 190 million Msun | the middle of two upper limits | [source](https://arxiv.org/abs/1109.6265) |
| wrong | high |  | (tab) | Black hole | Gaia BH1 is the nearest black hole | Gaia BH21 at 199 pc and Gaia BH26 at 295 pc are nearer | [source](https://arxiv.org/abs/2612.04279) |
| bad_citation | low | 2 | Gaia BH1 | Source | an ESA media page and the BHCAT index (also Gaia BH2, BH3) | the discovery papers | [source](https://doi.org/10.1093/mnras/stac3140) |
| differs | medium | 32 | LMC X-3 | Orbital period (days) | 1.7 | 1.7048089 +/- 0.0000011 | [source](https://arxiv.org/abs/1402.0085) |
| differs | medium | 77 | NGC 1792 nucleus | Status | Confirmed | an AGN inferred from one infrared line; no X-ray source at the nucleus | [source](https://arxiv.org/abs/2506.08527) |
| differs | low |  | (11 other Annuar et al. nuclei) | Mass (Msun) | masses shown like the measured ones | masses from bulge or velocity-dispersion relations | [source](https://arxiv.org/abs/2506.08527) |
| differs | low | 3 | Gaia BH3 | Orbital period (days) | 4253.1 d, 32.7 Msun | 4399.6 +/- 29.1 d, 31.1 Msun in DR4 | [source](https://arxiv.org/abs/2612.04279) |

## 100 Nearest FRBs

1 wrong, 1 bad_citation, 2 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | high | 82 | FRB 20181119A | Class | one-off so far | repeater: source 4 of CHIME/FRB 2019 (181119.J12+65, 3 bursts); about 15 bursts in CHIME Cat 2 | [source](https://arxiv.org/abs/1908.03507) |
| bad_citation | medium | 2 | FRB 200428 | Links | TNS object FRB20200428A | FRB 20200428D (DM 332.7) | [source](https://doi.org/10.11570/25.0066) |
| differs | low | 19 | FRB 20220207C | Class | one-off so far | possibly a repeater | [source](https://doi.org/10.11570/25.0066) |
| differs | low | 8 | FRB 20221022A | Distance (Mly) | 207.0 (said to be D_L = 65.2 Mpc) | 212.6 | [source](https://arxiv.org/abs/2402.09304) |

## 100 Nearest GRBs

1 bad_citation, 44 unsourced, 3 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| bad_citation | low | 19 | GRB 180728A | Supernova / kilonova source | Rossi et al. 2026 and GCN 23142 | GCN Circular 23181 names SN 2018fip | [source](https://gcn.nasa.gov/circulars/23181) |
| unsourced | medium | 55 | GRB 061021 | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.3463 in Fynbo et al. 2009, ApJS 185, 526 | [source](https://arxiv.org/abs/0907.3449) |
| unsourced | medium | 56 | GRB 130925A | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.347 in GCN Circular 15249 (z = 0.347) | [source](https://gcn.nasa.gov/circulars/15249) |
| unsourced | medium | 57 | GRB 140903A | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb and Greiner's table give the same value | 0.3529 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 58 | GRB 130603B | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb and Greiner's table give the same value | 0.3568 in Fong et al. 2022, ApJ 940, 56 | [source](https://arxiv.org/abs/2206.01763) |
| unsourced | medium | 59 | GRB 011121 | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.36 in GCN Circular 1152 (z = 0.36) | [source](https://gcn.nasa.gov/circulars/1152) |
| unsourced | medium | 60 | GRB 230812B | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.36 in GCN Circular 34409 (z = 0.36) | [source](https://gcn.nasa.gov/circulars/34409) |
| unsourced | medium | 61 | GRB 160623A | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.367 in GCN Circular 19708 (z = 0.367) | [source](https://gcn.nasa.gov/circulars/19708) |
| unsourced | medium | 62 | GRB 250806A | Redshift source | the owner's sheet (GCN 41499 · host spectrum · GRBweb position); GRBweb gives the same value | 0.367 in GCN Circular 41499 (z = 0.367) | [source](https://gcn.nasa.gov/circulars/41499) |
| unsourced | medium | 64 | GRB 071227 | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb and Greiner's table give the same value | 0.381 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 65 | GRB 140606B | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.384 in GCN Circular 16365 (z = 0.384) | [source](https://gcn.nasa.gov/circulars/16365) |
| unsourced | medium | 66 | GRB 211023A | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.39 in GCN Circular 31053 (z = 0.39) | [source](https://gcn.nasa.gov/circulars/31053) |
| unsourced | medium | 67 | GRB 240619A | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.3965 in GCN Circular 36813 (z = 0.3965) | [source](https://gcn.nasa.gov/circulars/36813) |
| unsourced | medium | 68 | GRB 120714B | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.3984 in GCN Circular 13477 (z = 0.3984) | [source](https://gcn.nasa.gov/circulars/13477) |
| unsourced | medium | 69 | GRB 090515 | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb gives the same value | 0.403 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 70 | GRB 100206A | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); Greiner's table gives the same value | 0.407 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 71 | GRB 061210 | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb and Greiner's table give the same value | 0.4095 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 72 | GRB 101213A | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.414 in GCN Circular 11544 (z = 0.414) | [source](https://gcn.nasa.gov/circulars/11544) |
| unsourced | medium | 73 | GRB 250322A | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.4215 in GCN Circular 39859 (z = 0.4215) | [source](https://gcn.nasa.gov/circulars/39859) |
| unsourced | medium | 74 | GRB 050803A | Redshift source | the owner's sheet (Swift · possible host spectrum · GRBweb position); GRBweb gives the same value | 0.422 in GCN Circular 3758 (z = 0.422) | [source](https://gcn.nasa.gov/circulars/3758) |
| unsourced | medium | 75 | GRB 190114C | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); Greiner's table gives the same value | 0.425 in GCN Circular 23708 (z = 0.4245) | [source](https://gcn.nasa.gov/circulars/23708) |
| unsourced | medium | 76 | GRB 201015A | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.426 in GCN Circular 28649 (z = 0.426) | [source](https://gcn.nasa.gov/circulars/28649) |
| unsourced | medium | 77 | GRB 140129B | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); Greiner's table gives the same value | 0.43 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 78 | GRB 990712 | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.434 in GCN Circular 388 (z = 0.43) | [source](https://gcn.nasa.gov/circulars/388) |
| unsourced | medium | 79 | GRB 060512A | Redshift source | the owner's sheet (GCN 5217 · likely host spectrum · GRBweb position); not confirmed in GRBweb or Greiner's table | 0.4428 in GCN Circular 5217 (z = 0.4428) | [source](https://gcn.nasa.gov/circulars/5217) |
| unsourced | medium | 80 | GRB 010921 | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.45 in GCN Circular 1108 (z = 0.45) | [source](https://gcn.nasa.gov/circulars/1108) |
| unsourced | medium | 81 | GRB 181201A | Redshift source | the owner's sheet (Published GRB redshift compilation · afterglow · GRBweb position); GRBweb gives the same value | 0.45 in GCN Circular 23488 (z = 0.45) | [source](https://gcn.nasa.gov/circulars/23488) |
| unsourced | medium | 82 | GRB 100625A | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb and Greiner's table give the same value | 0.452 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 83 | GRB 170428A | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb gives the same value | 0.453 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 84 | GRB 101224A | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb and Greiner's table give the same value | 0.454 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 85 | GRB 070724 | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb and Greiner's table give the same value | 0.457 in GCN Circular 6665 (z = 0.457) | [source](https://gcn.nasa.gov/circulars/6665) |
| unsourced | medium | 86 | GRB 210104A | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.46 in Zhang et al. 2022, ApJ 941, 63 | [source](https://arxiv.org/abs/2212.07772) |
| unsourced | medium | 87 | GRB 150120A | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb and Greiner's table give the same value | 0.4604 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 88 | GRB 061006 | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); not confirmed in GRBweb or Greiner's table | 0.461 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 89 | GRB 150728A | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb and Greiner's table give the same value | 0.461 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 91 | GRB 070809 | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); not confirmed in GRBweb or Greiner's table | 0.473 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 92 | GRB 260610B | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.474 in GCN Circular 45004 | [source](https://gcn.nasa.gov/circulars/45004) |
| unsourced | medium | 93 | GRB 111211A | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.478 in GCN Circular 12677 (z = 0.478) | [source](https://gcn.nasa.gov/circulars/12677) |
| unsourced | medium | 94 | GRB 130831A | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.4791 in GCN Circular 15144 (z = 0.4791) | [source](https://gcn.nasa.gov/circulars/15144) |
| unsourced | medium | 96 | GRB 051117B | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.481 in Jakobsson et al. 2012, ApJ 752, 62 | [source](https://arxiv.org/abs/1205.3490) |
| unsourced | medium | 97 | GRB 160624A | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb and Greiner's table give the same value | 0.4842 in Fong et al. 2022, ApJ 940, 56 | [source](https://arxiv.org/abs/2206.01763) |
| unsourced | medium | 98 | GRB 091127 | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.49 in GCN Circular 10202 (z = 0.490) | [source](https://gcn.nasa.gov/circulars/10202) |
| unsourced | medium | 99 | GRB 080123 | Redshift source | the owner's sheet (BRIGHT host catalog · GRBweb position); GRBweb and Greiner's table give the same value | 0.495 in Nugent et al. 2022, ApJ 940, 57 | [source](https://arxiv.org/abs/2206.01764) |
| unsourced | medium | 100 | GRB 251129A | Redshift source | the owner's sheet (Greiner localized GRBs · GRBweb position); GRBweb and Greiner's table give the same value | 0.505 in GCN Circular 43249 (z = 0.505) | [source](https://gcn.nasa.gov/circulars/43249) |
| unsourced | low | 7 | GRB 260708A | Supernova / kilonova source | the owner's sheet (Notes) | GCN Circular 45283 | [source](https://gcn.nasa.gov/circulars/45283) |
| differs | medium | 90 | GRB 230205A | Redshift z | 0.4703 | 0.429 | [source](https://gcn.nasa.gov/circulars/34640) |
| differs | medium |  | GRB 250304A / EP250304a (not on the tab) | (object) | absent | z = 0.200 | [source](https://gcn.nasa.gov/circulars/39585) |
| differs | low |  | GRB 251222B / EP251222a (not on the tab) | (object) | absent | z = 0.505 | [source](https://www.mpe.mpg.de/~jcg/grb251222B.html) |

## 100 Nearest Galaxies

1 wrong, 6 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | medium |  | 59 satellites of the Milky Way | Distance from parent (kly) | the distance from the Sun; e.g. Draco II 70.38, Segue 1 74.72, Sagittarius 85.78 | the distance from the Milky Way, i.e. the same row's "Distance from galactic centre": 77.78, 90.58, 60.66 | [source](https://raw.githubusercontent.com/apace7/local_volume_database/v1.1.2/data/dwarf_all.csv) |
| differs | high |  | Bootes VI (missing) | (object) | absent | 359 kly, M_V -2.7 | [source](https://arxiv.org/abs/2611.34775) |
| differs | high |  | Draco III (missing) | (object) | absent | 424 kly, M_V -4.0 | [source](https://arxiv.org/abs/2611.34775) |
| differs | low | 75 | NGC 6822 (Barnard's Galaxy) | Distance (kly) | 1650.0 | 1860 kly (LVDB v1.1.2) | [source](https://raw.githubusercontent.com/apace7/local_volume_database/v1.1.2/data/dwarf_all.csv) |
| differs | low | 47 | Carina Dwarf | Distance (kly) | 344.4 | 338.3 kly (modulus 20.079) | [source](https://raw.githubusercontent.com/apace7/local_volume_database/v1.1.3/data/dwarf_all.csv) |
| differs | low | 26 | Small Magellanic Cloud | Distance (kly) | 204.9 | 202.5 kly (modulus 18.965) | [source](https://raw.githubusercontent.com/apace7/local_volume_database/v1.1.3/data/dwarf_all.csv) |
| differs | low | 10 | Cetus II | Radial velocity (km/s) |  | -81.64 +/- 10 km/s | [source](https://raw.githubusercontent.com/apace7/local_volume_database/v1.1.3/data/dwarf_all.csv) |

## 100 Nearest Pulsars

4 wrong, 2 bad_citation, 2 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | high | 84 | PSR J0646-54 | Pulsar | a pulsar of its own, rank 88/89 beside PSR J0646-5455 | the same star as PSR J0646-5455 | [source](https://arxiv.org/abs/2503.12636) |
| wrong | high | 68 | PSR J1326+33 | Pulsar | a pulsar of its own, beside PSR J1327+3423 | almost certainly the same star as PSR J1327+3423 | [source](https://www.atnf.csiro.au/research/pulsar/psrcat/proc_form.php?version=2.9.0&pulsar_names=J1326%2B33&ephemeris=long&submit_ephemeris=Get+Ephemeris&state=query) |
| wrong | medium | 55 | PSR J1836+5925 | Notes | 'MODEL DISTANCE: from the dispersion measure through the YMW16 electron-density model, not measured.' | ATNF has no dispersion measure for it at all (gamma-ray pulsar); 0.3 kpc is the midpoint of the limits 0.18 to 0.42 kpc of Wang 2011 | [source](https://www.atnf.csiro.au/research/pulsar/psrcat/proc_form.php?version=2.9.0&pulsar_names=J1836%2B5925&ephemeris=long&submit_ephemeris=Get+Ephemeris&state=query) |
| wrong | medium | 53 | PSR J1741-2054 | Notes | 'MODEL DISTANCE: from the dispersion measure through the YMW16 electron-density model, not measured.' | 0.3 kpc is the lower of ATNF's independent limits (0.3 to 1.0 kpc, Marelli et al. 2014); the YMW16 model gives 0.273 | [source](https://www.atnf.csiro.au/research/pulsar/psrcat/proc_form.php?version=2.9.0&pulsar_names=J1741-2054&ephemeris=long&submit_ephemeris=Get+Ephemeris&state=query) |
| bad_citation | low |  | (column) | Position source | reference texts such as "Brton", "flux densy", "Electron-densy", "wh the" | Britton, flux density, Electron-density, with the | [source](https://www.atnf.csiro.au/research/pulsar/psrcat/download.html) |
| bad_citation | low |  | (column) | Timing source | one paper for period and derivative | a second paper for the derivative | [source](https://www.atnf.csiro.au/research/pulsar/psrcat/proc_form.php?version=2.9.0&pulsar_names=J1057-5226&ephemeris=long&submit_ephemeris=Get+Ephemeris&state=query) |
| differs | medium |  | (tab) | Pulsar | 102 pulsars "nearest" | PSR J1856-3754 (RX J1856.5-3754) at 0.16 kpc and PSR J0720-3125 at 0.40 kpc are nearer or as near | [source](https://www.atnf.csiro.au/research/pulsar/psrcat/proc_form.php?version=2.9.0&pulsar_names=J1856-3754&ephemeris=long&submit_ephemeris=Get+Ephemeris&state=query) |
| differs | medium | 42 | PSR J0636-3044 | RA (deg, ICRS) | 99.2875, -30.845 | 99.14333, -30.73364 | [source](https://www.atnf.csiro.au/research/pulsar/psrcat/proc_form.php?version=2.9.0&pulsar_names=J0636-3044&ephemeris=long&submit_ephemeris=Get+Ephemeris&state=query) |

## Cosmic Occurrence

1 unsubstantiated, 2 wrong, 4 differs, 2 not_checked

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | low | 18 | Isocyanic acid (HNCO) / carbamoyl phosphate | Solar System occurrence | Comets and Titan | 67P: reported. Titan: no detection found | [source](https://doi.org/10.3847/psj/ad9a67) |
| wrong | medium | 19 | Acetylene + H2 (C2H2 / H2) | Interstellar / broader universe | H2 accounts for roughly 90% of all atoms in the universe | Hydrogen atoms in all forms are about 92% of atoms; H2 is a molecule | [source](https://en.wikipedia.org/wiki/Abundance_of_the_chemical_elements) |
| wrong | low | 23 | Notes: phosphorus | Text | the rarest element life depends on | Rarest of C, H, N, O, P, S; zinc, selenium and molybdenum are used by life and rarer | [source](https://doi.org/10.1051/0004-6361/202140445) |
| differs | medium | 8, 13 | Thioesters (R-CO-S-R'); Thiol / disulfide couple | Solar System occurrence | H2S is present in the Venus clouds | Disputed: the Pioneer Venus signal has been reassigned | [source](https://en.wikipedia.org/wiki/Atmosphere_of_Venus) |
| differs | medium | 8, 13 | Thioesters (R-CO-S-R'); Thiol / disulfide couple | Solar System occurrence | H2S is present in the Enceladus plume and on Io | Postberg et al. 2022: sulfur at Enceladus only tentatively detected; Io not confirmed here | [source](https://doi.org/10.5194/epsc2022-639) |
| differs | medium | 4, 23 | Inorganic pyrophosphate (PPi) | Solar System occurrence | phosphate as minerals, mostly locked in insoluble apatite | Sodium phosphates detected in ice grains from Enceladus's ocean | [source](https://doi.org/10.1038/s41586-023-05987-9) |
| differs | low | 3 | GTP / UTP / CTP / ITP | Solar System occurrence | uracil was found in Ryugu samples (2023) | All five canonical nucleobases reported in Ryugu in 2026 | [source](https://doi.org/10.1038/s41550-026-02791-z) |
| not_checked | medium |  | ATP; Phosphoenolpyruvate (PEP); Creatine phosphate; Acetyl-CoA; NADH / NADPH / FADH2; S-adenosylmethionine (SAM); Thiol… | Source | no citation | No source on file and none found or opened here |  |
| not_checked | low | 12, 16 | Quinones / PAH-quinones; Hydrogen cyanide (HCN) | Occurrence columns | PAHs in every carbonaceous chondrite and 10-20% of cosmic carbon; HCN 0.1-1% of water in comets | Not confirmed in anything opened | [source](https://doi.org/10.3847/1538-4357/aa73dd) |

## Exomoons

1 wrong

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | low | 30 | eps Ind Bb | Orbit data source / flags | P 4024.2 d in the text | 11.0197 yr = 4024.95 d, as in the cell | [source](https://arxiv.org/abs/2205.08077) |

## Known within 100ly

1 unsubstantiated, 19 wrong, 2 bad_citation, 19 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | medium | 72 rows | faint Gaia sources called confirmed | Existence | confirmed: SIMBAD, (CNS5,) Gaia DR3 | no independent confirmation | [source](https://dc.g-vo.org/tap) |
| wrong | high | 4452 | GJ 10611 | Radial velocity (km/s) | 491.405 km/s (APOGEE DR17) | no valid radial velocity: the DR17 pipeline fit is a failure | [source](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=III/286/catalog&GaiaEDR3=4675599087458814464) |
| wrong | high | 7665 | Gaia DR3 1329300388227708800 | Radial velocity (km/s) | 567.039 km/s (APOGEE DR17) | no valid radial velocity: the DR17 pipeline fit is a failure | [source](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=III/286/catalog&GaiaEDR3=1329300388227708800) |
| wrong | high | 8478 | Gaia DR3 5671384265738137984 | Radial velocity (km/s) | 561.766 km/s (APOGEE DR17) | no valid radial velocity: the DR17 pipeline fit is a failure | [source](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=III/286/catalog&GaiaEDR3=5671384265738137984) |
| wrong | high | 9962 | Gaia DR3 4572719468075516288 | Radial velocity (km/s) | 524.096 km/s (APOGEE DR17) | no valid radial velocity: the DR17 pipeline fit is a failure | [source](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=III/286/catalog&GaiaEDR3=4572719468075516288) |
| wrong | high | 215 | GJ 1087 | Radial velocity (km/s) | -414.0 | no valid velocity | [source](https://simbad.harvard.edu/simbad/sim-id?Ident=EGGR%20290) |
| wrong | high | 555 | GJ 11192 | Radial velocity (km/s) | -373.7 | no valid velocity | [source](https://simbad.harvard.edu/simbad/sim-id?Ident=UPM%20J0812-3529) |
| wrong | high | 693 | GJ 277 C | Radial velocity (km/s) | 153.8 +/- 3.9 | about -0.8, as its bound companions A (-0.79) and B (-0.82) | [source](https://simbad.harvard.edu/simbad/sim-id?Ident=V*%20VV%20Lyn%20B) |
| wrong | high | 2897 | GJ 851.5 B | Radial velocity (km/s) | -351.1 +/- 8.2 | about +20, as its bound companion A (+20.06; SIMBAD lists 17 to 26) | [source](https://simbad.harvard.edu/simbad/sim-id?Ident=G%20188-49B) |
| wrong | high | 709 | GJ 806 | Host luminosity (L-sun) | 0.0026 | 0.0261 (Gaia DR3 FLAME) | [source](https://gea.esac.esa.int/archive/) |
| wrong | high | 4448 | psi1 Dra A | Host luminosity (L-sun) | 2.21 | 6.42 (Gaia DR3 FLAME) | [source](https://gea.esac.esa.int/archive/) |
| wrong | high | 2209 | HD 189567 | Host luminosity (L-sun) | 2.11 | 1.048 (Gaia DR3 FLAME) | [source](https://gea.esac.esa.int/archive/) |
| wrong | medium | 2476, 3127 | GJ 10292 | System / Host | GJ 10292 and Gaia DR3 5151358868307074432 as two stars | one object | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/A%2BA/670/A19/cns5) |
| wrong | medium | 3266, 8565 | GJ 12032 | System / Host | GJ 12032 and Gaia DR3 1226624350292337792 as two stars | one object | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/A%2BA/670/A19/cns5) |
| wrong | medium | 4796, 5030 | GJ 417 BC | System / Host | GJ 417 BC and Gaia DR3 761918578311083264 as two stars | one object | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/A%2BA/670/A19/cns5) |
| wrong | medium | 5350, 4797 | GJ 10067 | System / Host | GJ 10067 and Gaia DR3 2800081221135505536 as two stars | one object | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/A%2BA/670/A19/cns5) |
| wrong | medium | 6280, 7210 | GJ 11706 | System / Host | GJ 11706 and Gaia DR3 3896357089270247168 as two stars | one object | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/A%2BA/670/A19/cns5) |
| wrong | medium | 6501, 8360 | GJ 10490 | System / Host | GJ 10490 and Gaia DR3 3264130653394056320 as two stars | one object | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/A%2BA/670/A19/cns5) |
| wrong | medium | 7519, 6802 | GJ 10034 | System / Host | GJ 10034 and Gaia DR3 2361294885296927488 as two stars | one object | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/A%2BA/670/A19/cns5) |
| wrong | medium | 10624, 4640 | GJ 11113 | System / Host | GJ 11113 and Gaia DR3 3056233482992410496 as two stars | one object | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/A%2BA/670/A19/cns5) |
| bad_citation | medium | 1027, 2037, 2174, 3117, 3171 | GJ 400 AB, GJ 461 A, GJ 323 A, GJ 9163 A, GJ 9163 B | Kinematics refs | doi 10.1051/0004-6361/201629249 for Sperauskas et al. 2016 | that DOI is a paper on the radio galaxy 3C 293 | [source](https://doi.org/10.1051/0004-6361/201527850) |
| bad_citation | medium | 8295 | Gaia DR3 3555963059703156224 | Kinematics refs | doi 10.1051/0004-6361/200913599 for Seifahrt et al. 2010 | that DOI is a paper on a coronal mass ejection | [source](https://doi.org/10.1051/0004-6361/200913368) |
| differs | high | 103, 1098 | GJ 588, GJ 739 | Host luminosity (L-sun) | 0.0098, 0.0107 | 0.030, 0.032 (Gaia DR3 FLAME) | [source](https://gea.esac.esa.int/archive/) |
| differs | medium | 3 | Proxima Cen | Distance (ly) | 4.344 | 4.2465 (Gaia DR3 parallax 768.067 +/- 0.050 mas) | [source](https://gea.esac.esa.int/archive/) |
| differs | medium | 9536 | HIP 86221 | Distance (ly) | 96.18 | Hipparcos 33.91 +/- 3.88 mas; its companion C has Gaia 31.07 mas = 105 ly | [source](https://gea.esac.esa.int/archive/) |
| differs | medium | 4628 | GJ 11370 | Proper motion in RA, μα·cos δ (mas/yr) | -190, -230 mas/yr (Faherty et al. 2009, SIMBAD grade D) | +10.7, -220 mas/yr (CNS5 2338, from 2017ApJS..231...15D) | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/A%2BA/670/A19/cns5&CNS5=2338) |
| differs | medium | 43 | Van Maanen 2 | Radial velocity (km/s) | 263.0 | SIMBAD also lists 54 km/s (1967ApJ...149..283G) | [source](https://simbad.harvard.edu/simbad/sim-id?Ident=Wolf%2028) |
| differs | medium | 1564 | G 264-012 | Radial velocity (km/s) | 5.97 | -9.21 +/- 0.25 (Gaia DR3) | [source](https://gea.esac.esa.int/archive/) |
| differs | medium | 59 rows | white dwarfs whose RV comes from Napiwotzki et al. 2020 | Radial velocity (km/s) | apparent line velocities | true velocity is lower by about 25-32 km/s | [source](https://doi.org/10.1051/0004-6361/201629648) |
| differs | medium | 24 + 9 rows | plotted rows out of step with Systems | Stars in system; Confirmed planets | e.g. tet Cyg 2 stars, ups And 1 star, eps Ind A 1 planet, GJ 9404 1 planet | Systems: 4 stars, 2 stars, 2 planets, 0 planets |  |
| differs | low | 12 | GJ 65 B | Distance (ly) | 8.87 | 8.724 (114.6 +/- 0.50 mas, RUWE 10.5 at G) | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 29 | tau Cet | Distance (ly) | 11.75 | 11.912 +/- 0.02 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 1021 | gam Cep | Distance (ly) | 46.0 | 44.977 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 2261 | 70 Vir | Distance (ly) | 58.39 | 59.032 +/- 0.09 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 3233 | 7 CMa | Distance (ly) | 64.61 | 66.768 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 4527 | HD 19994 | Distance (ly) | 73.46 | 74.631 +/- 0.13 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 8280 | HD 155918 B | Distance (ly) | 89.89 | 91.581 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 10082 | HD 75289 B | Distance (ly) | 94.96 | 98.018 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 350 | GJ 11349 | Proper motion in RA, μα·cos δ (mas/yr) | -395.9, -190.5 (G 161-7, 2018AJ....155..265H) | +439.4, +244.6 (CNS5 2299, 2017AJ....154..151B) | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/A%2BA/670/A19/cns5&CNS5=2299) |
| differs | low | 154 rows | distances older than Gaia DR3 | Distance (ly) | typed values | the row's own Gaia DR3 parallax, off by more than 3 sigma or 0.2% | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 17 rows | companions that carry their primary's distance | Distance (ly) | same number as the primary | own Gaia parallax differs slightly | [source](https://gea.esac.esa.int/archive/) |

## Legend & Notes

1 wrong, 1 bad_citation, 3 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | medium | 9, 145 | Metallicity; Kapteyn | Text | minimum -0.89; Kapteyn the lowest in the whole table | Minimum is now -1.695 (LP 627-13) |  |
| bad_citation | medium | 35, 716 | HZ limits | Text | Kopparapu et al. (2014) | The stored limits (1.7763/1.0385/0.3507) are the 2013 erratum's; the 2014 paper gives 1.776/1.107/0.356 | [source](https://doi.org/10.1088/0004-637X/770/1/82) |
| differs | medium | 7, 8, 60-66, 120, 165, 183, 377, 687, 806, 856 | Counts and ranges | Text | max 100.1 ly; max 7 planets; 80 HZ planets in 67 rows; 317 systems; 537 planets; 26 space velocities | Now 100.76 ly; 8 (Sun); 75 in 63 rows; 527 systems; 589 planets; 491 |  |
| differs | medium | 113-122 | Space velocity | Text | 26 rows RECALLED FROM MEMORY | The column now holds 491 values, with a source column |  |
| differs | low | 69, 93 | Brown dwarfs | Text | over 13 Jupiter masses flagged; L/T/Y hosts excluded | The project now counts a brown dwarf as a planet |  |

## Liquid Range vs Pressure

2 unsubstantiated, 6 differs, 1 not_checked

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | medium | 7 | Sulfuric Acid (H2SO4) | Boiling point at 0.1 and 0.5 bar | ~230 and ~290 C | No method or source on file | [source](https://doi.org/10.1029/gl007i006p00433) |
| unsubstantiated | medium | 6 | Formamide (HCONH2) | Functional ceiling | ~180 C | Wikipedia: decomposes slowly from about 100 C, faster above 160 C | [source](https://en.wikipedia.org/wiki/Formamide) |
| differs | medium | 2 | Methane (CH4) | Melting point at 5 and 10 bar | -181 C | -182.33 and -182.20 C | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C74828&Mask=4) |
| differs | low | 3 | Ethane (C2H6) | Melting point at 5 and 10 bar | -182 C | -182.70 and -182.62 C | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C74840&Mask=4) |
| differs | low | 9 | Carbon Dioxide (CO2) | Melting point at 50 and 100 bar | -55 and -53.4 C | -55.60 and -54.55 C | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C124389&Mask=4) |
| differs | low | 4 | Ammonia (NH3) | Boiling point at 0.1 and 0.5 bar | -72.9 and -47.3 C | -71.16 and -46.50 C (NIST fluid data) | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7664417&Mask=4) |
| differs | low | 8 | Liquid Sulfur (S) | Boiling point at 1 bar | 445 C | 443.8 C from the sheet's own fit | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7704349&Mask=4) |
| differs | low | 8 | Liquid Sulfur (S) | PROS text | critical pressure 207 bar | 182 bar in the same row's window and on Reference Constants | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7704349&Mask=4) |
| not_checked | low | 4 | Ammonia (NH3) | Melting point at 5-100 bar | -77, -76, -75 C | No source on file; none found |  |

## Magnetar Giant Flares

1 bad_citation, 6 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| bad_citation | medium | 7 | GRB 180128A | Event source; Links | Trigg et al. 2025, A&A 694, A323 (10.1051/0004-6361/202452268) | Trigg et al. 2024, A&A 687, A173 | [source](https://doi.org/10.1051/0004-6361/202348858) |
| differs | high |  | GRB 081213 (missing) | (object) | absent | NGC 253, 3.7 Mpc | [source](https://arxiv.org/abs/2510.23367) |
| differs | high |  | GRB 120616A (missing) | (object) | absent | IC 342, 2.3 Mpc | [source](https://arxiv.org/abs/2510.23367) |
| differs | high |  | GRB 200423A (missing) | (object) | absent | NGC 6946, 7.7 Mpc | [source](https://arxiv.org/abs/2510.23367) |
| differs | high |  | GRB 231024A (missing) | (object) | absent | NGC 253, 3.7 Mpc | [source](https://arxiv.org/abs/2510.23367) |
| differs | medium |  | GRB 241107A (missing) | (object) | absent | PGC 86046, 4.1 Mpc | [source](https://arxiv.org/abs/2412.06668) |
| differs | low | 9 | GRB 051103 | Distance low, Distance high | 10861 - 12817.9 kly (+/- 0.30 Mpc) | +/- 0.34 Mpc | [source](https://doi.org/10.1086/174172) |

## Magnetars

1 bad_citation, 2 unsourced, 4 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| bad_citation | low | 30 | SGR 0755-2933 | Checked | 'Agrees with the McGill catalogue in distance...' (also SGR 1801-23, SGR 1808-20, AX J1818.8-1559, SGR 1833-0832) | McGill gives no distance for these | [source](https://www.physics.mcgill.ca/~pulsar/magnetar/TabO1.csv) |
| unsourced | medium | 31 | SGR J1830-0645 | Timing source | 'the values were not found on' the cited page | 10.415724(1) s, 7(1)e-12 | [source](https://arxiv.org/abs/2011.08653) |
| unsourced | medium | 36 | Swift J1555.2-5402 | Timing source | 'the derivative is the owner's file's' | 3.05(7)e-11 | [source](https://arxiv.org/abs/2108.02939) |
| differs | medium | 5 | XTE J1810-197 | Proper motion RA (mas/yr) | -6.60 +/- 0.06, -11.7 +/- 1.0 (Helfand et al. 2007) | -3.79 +/- 0.05, -16.2 +/- 0.1 (Ding et al. 2020, Table 1) | [source](https://arxiv.org/abs/2008.06438) |
| differs | medium | 7 | 1E 161348-5055 | Period (s) | 24012 | 24030.42 | [source](https://arxiv.org/abs/1607.04264) |
| differs | low | 14 | SGR 1935+2154 | Distance basis | 'Kinematic distance of the clouds supernova remnant G57.2+0.8 is striking' | the clouds SNR G57.2+0.8 is running into | [source](https://arxiv.org/abs/2005.03517) |
| differs | low | 24 | Swift J1818.0-1607 | Proper motion RA (mas/yr) | empty | -3.57, -7.72 mas/yr | [source](https://arxiv.org/abs/2406.04674) |

## Molecular Currency Assessment

1 inferred, 2 not_checked

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| inferred | low | 3-21 | All 19 entries | Verdict, Rating | Excellent to Poor | "qualitative judgements made in conversation" |  |
| not_checked | medium |  | GTP / UTP / CTP / ITP; Inorganic pyrophosphate (PPi); Creatine phosphate; Thioesters (R-CO-S-R'); Acetyl-CoA; NADH / NA… | Source | no citation | No source on file and none found or opened here |  |
| not_checked | low | 3-21 | All 19 entries | Key pros, Key cons | uncited biochemistry | Confirmed: PEP -61.9 kJ/mol, ATP, RT 0.78 kJ/mol at 94 K, prebiotic acetyl phosphate | [source](https://en.wikipedia.org/wiki/Adenosine_triphosphate) |

## Multi-stars within 100 ly

2 wrong, 3 bad_citation, 4 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | medium | 185 | Proxima Cen | Distance (ly) | 4.344 | 4.2465 (Gaia DR3 parallax 768.0665 +/- 0.0499 mas, SIMBAD) | [source](https://simbad.harvard.edu/simbad/sim-id?Ident=Proxima+Centauri) |
| wrong | low | 184 | GJ 65 A | Class sort key | 65.0 | 65.5 for class M5.5 | [source](https://arxiv.org/abs/2404.08746) |
| bad_citation | medium |  | 38 stars (nu Oct A, gam Cep B, 61 Cyg A/B, GJ 65 A/B, GJ 86 B, HIP 55507 B and others; see rows) | Separation (AU) | the note of alf Cen B: "a = 17.4930 arcsec / 0.75081 ... Akeson 2021 Table 8" | the values themselves agree with the papers in Separation source | [source](https://arxiv.org/abs/2104.10086) |
| bad_citation | medium | 22 | 51 Eri | Stars in system (note) | Feigelson et al. 2006, ApJ 649, L29 | Feigelson et al. 2006, AJ 131, 1730: "51 Eridani and GJ 3305: A 10-15 Myr old Binary Star System at 30 Parsecs" | [source](https://doi.org/10.1086/499923) |
| bad_citation | medium | 79 | GJ 3305 A | Star data source | Feigelson et al. 2006, ApJ 649, L29 | Feigelson et al. 2006, AJ 131, 1730: "51 Eridani and GJ 3305: A 10-15 Myr old Binary Star System at 30 Parsecs" | [source](https://doi.org/10.1086/499923) |
| differs | medium | 206 | HD 109647 | Mass (M-sun) | 0.96 | 0.75 to 0.80 (TIC, Gaia); 0.960 as printed in Grandjean et al. 2021 | [source](https://arxiv.org/abs/2106.10754) |
| differs | low | 79 | GJ 3305 A | Distance (ly) | 97.06 | 90.58 from its own DR3 parallax, unreliable (RUWE 22.9, close binary) | [source](https://arxiv.org/abs/1508.05945) |
| differs | low | 188 | GJ 65 B | Distance (ly) | 8.87 | 8.72 from its own DR3 parallax (RUWE 10.5) | [source](https://arxiv.org/abs/2404.08746) |
| differs | low | 9 | HD 23439 Bb | Luminosity (L-sun) | 0.00162 | the note works from 0.12 M-sun; the mass cell is now 0.1085 (Gaia DR4 orbit) | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=J/ApJS/235/6) |

## Nearest Black Hole Candidates

2 wrong, 1 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | high |  | (44 Gaia DR3 candidates with a DR4 orbit; rows 7, 8, 10, 11, 14, 16, 19, 21, 24, 29, 30, 31, 36, 41, 43, 49, 50, 52, 55… | Mass (Msun) | 3.0 to 17.3 Msun | DR4 orbits imply companions of about 0.2 to 1.1 Msun | [source](https://arxiv.org/abs/2612.04279) |
| wrong | high |  | (same 44) | Orbital period (days) | fitted, 18 to 1319 d | none agrees within 10% with the DR4 orbit | [source](https://gea.esac.esa.int/archive/) |
| differs | medium |  | (the other 48 Mueller-Horn candidates) | Status | Survey candidate | no DR4 orbit; not among the 126 DR4 candidates | [source](https://arxiv.org/abs/2510.05982) |

## Photosynthesis limits

1 wrong, 4 differs, 3 not_checked

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | high | 15 | Filmy ferns (Hymenoglossum cruentum) | PAR growth limit (also the row 60 distances, hybrasil/data/photosynthesis_limits.py line … | 3.9 umol m-2 s-1, "Parra et al. 2015, Table 2" | 1.45 +/- 0.07 for H. cruentum; 4.9 +/- 0.15 for H. dentatum | [source](https://doi.org/10.1371/journal.pone.0145475) |
| differs | medium | 14 | Filmy ferns (Trichomanes speciosum) | PAR optimal | 30 (saturation 30-50), Johnson et al. 2000 p. 427, Fig. 3 | Abstract: optimal photosynthesis at about 5-10 umol m-2 s-1 (gametophyte) | [source](https://doi.org/10.1046/j.1469-8137.2000.00772.x) |
| differs | low | 6 | C3 crops (rice flag leaf) | PAR growth limit | 16.9 | 16.94 is the median for low-light leaves; high-light leaves give 19.63 and 22.26 | [source](https://doi.org/10.3390/plants14010023) |
| differs | low | 17 | Low-light cyanobacteria | Conditions | maximum growth at 13.9-33.8 | Growth is highest near 13.9 and falls above it (Table 2) | [source](https://doi.org/10.1128/mbio.03497-23) |
| differs | low | 38, 39 | Method text | Text | "StarAnalysis", "star_analysis/mechanics/photosynthesis.py" | The project is now hybrasil |  |
| not_checked | medium | 2, 3, 9, 43 | Textbook values from Taiz & Zeiger 2010 | Notes; the reference 2000 umol full sun | full sun 2000; sun plants 10-20; shade plants 1-5 | Book not opened |  |
| not_checked | low | 29 | Sea-ice algae | PAR optimal | 7 (7-10) | Abstract not obtained | [source](https://doi.org/10.1007/bf00237960) |
| not_checked | low | 24 | Marine diatoms (Phaeodactylum tricornutum) | Conditions | 0 per day at 0.75, 0.045 per day at 3.5 | Abstract confirms only compensation below 1 | [source](https://doi.org/10.1111/j.1529-8817.1986.tb02513.x) |

## Planetless 4+ Stars

3 unsubstantiated, 2 wrong, 10 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | high | 68 | GJ 119 C | Existence | confirmed: MSC | MSC lists the companion as doubtful (a??, RUWE 1.1) and says C is not found | [source](https://www.ctio.noirlab.edu/~atokovin/stars/) |
| unsubstantiated | high | 153 | GJ 187.2 Ab | Existence | confirmed: MSC | MSC: S1??, SB9_295 false? | [source](https://www.ctio.noirlab.edu/~atokovin/stars/) |
| unsubstantiated | high | 22 | GJ 2130 C | Existence | confirmed: MSC, SIMBAD; drawn as a normal star | probably Bb listed twice | [source](https://www.ctio.noirlab.edu/~atokovin/stars/) |
| wrong | high | 466 | GJ 586 C | Separation (AU), period, Drawing status | 3.0 AU, 1,181.6 d, hypothetical | 20.2 arcmin, about 25,000 AU and 2.5 million years | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/ApJS/235/6/systems&ID=15282-0921) |
| wrong | medium | 7, 253, 464 | GJ 644 C, BD+39 496 Aa, BD+78 826 E | SIMBAD main_id | VB 8; V* V450 And; LP 12-90 | HD 152751C (GJ 643); V451 And = HD 13531; not LP 12-90, which is BD+78 826 C | [source](https://simbad.harvard.edu/simbad/sim-id?Ident=GJ%20643) |
| differs | high | whole tab | orange inferred borders | cell borders (2,751 notes) | 1,458 orange cells have no INFERRED note; 1,493 cells noted INFERRED have no orange border | borders and notes should mark the same cells |  |
| differs | medium | 24 rows | other hypothetical companions | Existence | confirmed: MSC | suspected companions, real signal but nothing resolved or solved | [source](https://www.ctio.noirlab.edu/~atokovin/stars/) |
| differs | medium | 136, 333 | 2MASS J15472982-2755121 Cb, 50 Per Bb | Drawing status, orbit, mass | hypothetical, 3 AU | both resolved: 0.100 arcsec, 8.4 y, 0.11 M-sun; and 0.187 arcsec, 7.07 y (2021AJ....161..134H) | [source](https://www.ctio.noirlab.edu/~atokovin/stars/) |
| differs | medium | 307 | GJ 60 Bb | Orbital period, inclination | 0.478 d, i = 0 (model) | eclipsing: 0.4765 d (MSC), i = 86 | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J/ApJS/235/6/systems&ID=01350-2955) |
| differs | medium | 434 | mu Her Ab | Orbit | P 98.9 y, a 2.9, e 0.44, node 80.4 | P 78.99 y, a 2.452, e 0.379, node 267.5, omega 50.3 (2026A&A...709A.145M) | [source](https://www.ctio.noirlab.edu/~atokovin/stars/) |
| differs | medium | 378 | GJ 319 B | Orbit | P 245.4 y (Kepler), a 2.664, e 0.617 | P 270 y, a 2.488, e 0.158, i 124.6 (ORB6 Tok2022f, grade 4) | [source](https://www.ctio.noirlab.edu/~atokovin/stars/) |
| differs | medium | 467 | kap Tuc Ab | Separation, period | 0.433 arcsec, 25.7 y, model | 0.230 arcsec, 8.14 y, orbit (2026AJ....171....1S) | [source](https://www.ctio.noirlab.edu/~atokovin/stars/) |
| differs | low | 440 | GJ 2069 Bb | Orbit | P 63.1 y, a 0.767, e 0.327 | P 44.31 y, a 0.606, e 0.61 (Tokovinin 2026, unpublished) | [source](https://www.ctio.noirlab.edu/~atokovin/stars/) |
| differs | low | 420, 462 | 2MASS J07495087-0317194 C and Bb | Separation; inclination | 2.55 arcsec; i 40 | 1.926 arcsec; i 25.7 | [source](https://www.ctio.noirlab.edu/~atokovin/stars/) |
| differs | low | 72 + others | systems with three stars or fewer left | tab name | Planetless 4+ Stars | GJ 570, GJ 867, GJ 569, GJ 275.2, pi1 Cnc, GJ 9829, BD+37 1091 and BD+39 496 now have 2 or 3 stars |  |

## Planets within 100 ly

47 wrong, 2 bad_citation, 2 unsourced, 123 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | high | 67 | LTT 1445 A c | Semi-major axis (au) | 0.0396 | 0.0266 au | [source](https://exoplanetarchive.ipac.caltech.edu/overview/LTT%201445%20A%20c) |
| wrong | high | 76 | GJ 3138 b | Mass (M-earth) | 1.78 | 4.18 M-earth | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%203138%20c) |
| wrong | high | 131 | HD 96700 c | Mass (M-earth) | 3.5 | 12.7 M-earth (Msini) for the 103.5-day planet | [source](https://doi.org/10.1051/0004-6361/202141351) |
| wrong | high | 131 | HD 96700 c | Planet | a planet at 103.49 d | the same planet as HD 96700 d (row 302) | [source](https://doi.org/10.1051/0004-6361/202141351) |
| wrong | high | 154 | GJ 3138 c | Mass (M-earth) | 4.18 | 1.78 M-earth | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%203138%20b) |
| wrong | high | 238 | GJ 3293 d | Mass (M-earth) | 7.6 | 21.09 M-earth | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%203293%20c) |
| wrong | high | 240 | HD 155918 b | Eccentricity | -0.079533 | 0.194 | [source](https://doi.org/10.3847/1538-4365/ac7e57) |
| wrong | high | 339 | GJ 3293 c | Mass (M-earth) | 21.09 | 7.6 M-earth | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%203293%20d) |
| wrong | high | 380 | HIP 12961 b | Semi-major axis (au) | 0.13 | 0.25 au | [source](https://doi.org/10.1051/0004-6361/201016034) |
| wrong | high | 466 | HD 160691 c | Mass (M-earth) | 1398.0 | 10.5 M-earth (Msini) for the 9.64-day planet | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20160691%20d) |
| wrong | high | 478 | HD 160691 e | Mass (M-earth) | 2225.0 | 577-719 M-earth (Msini) for the 4206-day planet | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20160691%20c) |
| wrong | high | 492 | 51 Eri b | Mass (M-earth) | 3464.0 | an upper limit (&lt; 3464 M-earth); published masses are 636 and 1303 M-earth | [source](https://exoplanetarchive.ipac.caltech.edu/overview/51%20Eri%20b) |
| wrong | high | 523 | TOI-2427 c | Radius (R-earth) | 0.937285 | no radius is published (the planet does not transit) | [source](https://doi.org/10.1051/0004-6361/202452620) |
| wrong | high | 524 | TOI-2267 b | Radius (R-earth) | 0.937285 | 1.00 +/- 0.11 R-earth | [source](https://arxiv.org/abs/2508.14176) |
| wrong | high | 525 | TOI-2267 c | Radius (R-earth) | 0.937285 | 1.14 +/- 0.13 R-earth | [source](https://arxiv.org/abs/2508.14176) |
| wrong | high | 526 | TOI-2267 d | Radius (R-earth) | 0.937285 | 1.77 +/- 0.43 R-earth round the secondary (0.98 +/- 0.09 round the primary) | [source](https://arxiv.org/abs/2512.10007) |
| wrong | high | 528 | eps Ind Ba | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | high | 529 | HD 3651 B | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | high | 530 | GJ 570 G | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | high | 531 | ksi UMa D | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | high | 532 | GJ 867 Bb | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | high | 533 | GJ 569 Bb | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | high | 534 | alf Gem Cc | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | high | 534 | alf Gem Cc | Confidence tier | confirmed | a possible companion | [source](https://doi.org/10.1051/0004-6361/201833708) |
| wrong | high | 535 | pi1 Cnc Ea | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | high | 536 | GJ 9829 C | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | high | 537 | BD+37 1091 Ab | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | high | 538 | VHS J125601.92-125723.9 B | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | high | 539 | GJ 310.1 Bb | Radius (R-earth) | 0.937285 | a brown dwarf is about one Jupiter radius, 9-11 R-earth |  |
| wrong | medium |  | HD 160691 b, HD 160691 c, HD 160691 e, 51 Eri b, HD 63433 b, TOI-6008 b, TOI-4529 b, K2-415 b, TOI-1080 b | Mass type | a measured mass | upper limits | [source](https://exoplanetarchive.ipac.caltech.edu/overview/TOI-1080%20b) |
| wrong | medium | 23 | HD 63433 b | Mass (M-earth) | 21.75 | an upper limit | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2063433%20b) |
| wrong | medium | 50 | GJ 1061 b | Eccentricity | 0.31 | an upper limit: e &lt; 0.31 | [source](https://ui.adsabs.harvard.edu/abs/2020MNRAS.493..536D) |
| wrong | medium | 71 | GJ 1061 d | Eccentricity | 0.53 | an upper limit: e &lt; 0.53 | [source](https://ui.adsabs.harvard.edu/abs/2020MNRAS.493..536D) |
| wrong | medium | 77 | GJ 1061 c | Eccentricity | 0.29 | an upper limit: e &lt; 0.29 | [source](https://ui.adsabs.harvard.edu/abs/2020MNRAS.493..536D) |
| wrong | medium | 82 | GJ 1132 b | Eccentricity | 0.22 | an upper limit: e &lt; 0.22 | [source](https://ui.adsabs.harvard.edu/abs/2018A&A...618A.142B) |
| wrong | medium | 86 | LHS 1140 c | Eccentricity | 0.274 | an upper limit: e &lt; 0.274 | [source](https://ui.adsabs.harvard.edu/abs/2020A&A...642A.121L) |
| wrong | medium | 119 | GJ 1132 c | Eccentricity | 0.27 | an upper limit: e &lt; 0.27 | [source](https://ui.adsabs.harvard.edu/abs/2018A&A...618A.142B) |
| wrong | medium | 149 | TOI-6008 b | Mass (M-earth) | 4.0 | an upper limit | [source](https://exoplanetarchive.ipac.caltech.edu/overview/TOI-6008%20b) |
| wrong | medium | 150 | L 168-9 b | Eccentricity | 0.21 | an upper limit: e &lt; 0.21 | [source](https://ui.adsabs.harvard.edu/abs/2020A&A...636A..58A) |
| wrong | medium | 170 | TOI-4529 b | Mass (M-earth) | 4.9 | an upper limit | [source](https://exoplanetarchive.ipac.caltech.edu/overview/TOI-4529%20b) |
| wrong | medium | 236 | K2-415 b | Mass (M-earth) | 7.5 | an upper limit | [source](https://exoplanetarchive.ipac.caltech.edu/overview/K2-415%20b) |
| wrong | medium | 283 | TOI-1080 b | Mass (M-earth) | 10.7 | an upper limit | [source](https://exoplanetarchive.ipac.caltech.edu/overview/TOI-1080%20b) |
| wrong | medium | 463 | HD 160691 b | Mass (M-earth) | 1367.0 | 533-556 M-earth (Msini); 1367 is an upper limit | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20160691%20b) |
| wrong | medium | 523 | TOI-2427 c, TOI-2267 b, c, d, GJ 867 Bb | Equatorial rotation speed (km/s) | rows 523-526 and 532 | follows the wrong radius |  |
| wrong | low | 5 | HD 189733 b | Eccentricity | 0.0041 | an upper limit: e &lt; 0.0041 | [source](https://ui.adsabs.harvard.edu/abs/2017A&A...602A.107B) |
| wrong | low | 186 | LHS 1140 b | Eccentricity | 0.096 | an upper limit: e &lt; 0.096 | [source](https://ui.adsabs.harvard.edu/abs/2020A&A...642A.121L) |
| wrong | low | 298 | DMPP-4 b | Eccentricity | 0.063 | an upper limit: e &lt; 0.063 | [source](https://ui.adsabs.harvard.edu/abs/2023MNRAS.524.5196B) |
| bad_citation | medium | 534 | alf Gem Cc | Planet | Wolf et al. 2018, doi:10.1051/0004-6361/201833620 | doi:10.1051/0004-6361/201833708 | [source](https://doi.org/10.1051/0004-6361/201833708) |
| bad_citation | low | 542 | Gaia-9 b | Source / discovery reference | gaiadr4.nss_two_body_orbit | gaiadr4.nss_multiple_orbits | [source](https://arxiv.org/abs/2612.15775) |
| unsourced | medium |  | 518 planets | Source / discovery reference | blank | see A_sources.json |  |
| unsourced | low | 504 | CD-35 2722 b | Mass (M-earth) | 9376.0 | 30 (+5/-4) M-Jup (arXiv:2511.19588); 31 +/- 8 (Wahhaj et al. 2011) | [source](https://arxiv.org/abs/2511.19588) |
| differs | high | 131 | HD 96700 c | Orbital period (d) | 103.49 | 19.88 d | [source](https://doi.org/10.1051/0004-6361/202141351) |
| differs | high | 131 | HD 96700 c | Semi-major axis (au) | 0.422 | 0.141 au | [source](https://doi.org/10.1051/0004-6361/202141351) |
| differs | high | 131 | HD 96700 c | Eccentricity | 0.37 | &lt; 0.293 | [source](https://doi.org/10.1051/0004-6361/202141351) |
| differs | high | 357 | HD 134606 d | Orbital period (d) | 459.26 | 966.5 d | [source](https://arxiv.org/abs/2401.17415) |
| differs | high | 357 | HD 134606 d | Semi-major axis (au) | 1.1567 | 1.941 au | [source](https://arxiv.org/abs/2401.17415) |
| differs | high | 357 | HD 134606 d | Eccentricity | 0.46 | 0.092 | [source](https://arxiv.org/abs/2401.17415) |
| differs | high | 413 | eps Eri b | Eccentricity | 0.4 | 0.06 | [source](https://arxiv.org/abs/2502.20561) |
| differs | high | 468 | HIP 70849 b | Orbital period (d) | 10000.0 | 3649 d | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HIP%2070849%20b) |
| differs | high | 468 | HIP 70849 b | Semi-major axis (au) | 10.0 | 3.99 au | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HIP%2070849%20b) |
| differs | high | 496 | GJ 676 A c | Orbital period (d) | 4400.0 | 13921 d | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%20676%20A%20c) |
| differs | high | 496 | GJ 676 A c | Semi-major axis (au) | 5.2 | 9.726 au | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%20676%20A%20c) |
| differs | medium | 75 | tau Cet g | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/tau%20Cet%20g) |
| differs | medium | 79 | tau Cet h | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/tau%20Cet%20h) |
| differs | medium | 107 | GJ 667 C e | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%20667%20C%20e) |
| differs | medium | 108 | GJ 667 C f | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%20667%20C%20f) |
| differs | medium | 126 | TOI-198 b | Semi-major axis (au) | 0.1 | 0.0675 au | [source](https://exoplanetarchive.ipac.caltech.edu/overview/TOI-198%20b) |
| differs | medium | 142 | tau Cet f | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/tau%20Cet%20f) |
| differs | medium | 161 | GJ 667 C g | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%20667%20C%20g) |
| differs | medium | 166 | HD 20794 e | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2020794%20e) |
| differs | medium | 227 | HD 40307 g | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2040307%20g) |
| differs | medium | 231 | HD 48948 c | Eccentricity | 0.55 | 0.11 (+0.08/-0.08), Dalal et al. 2024 | [source](https://ui.adsabs.harvard.edu/abs/2024MNRAS.534.2410D) |
| differs | medium | 232 | HD 219134 f | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20219134%20f) |
| differs | medium | 272 | HD 13808 c | Eccentricity | 0.43 | 0.156 (+0.05/-0.061), Ahrer et al. 2021 | [source](https://ui.adsabs.harvard.edu/abs/2021MNRAS.503.1248A) |
| differs | medium | 285 | HD 219134 g | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20219134%20g) |
| differs | medium | 340 | AU Mic e | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/AU%20Mic%20e) |
| differs | medium | 352 | GJ 163 d | Eccentricity | 0.02 | 0.373 (+0.077/-0.077), Bonfils et al. 2013 | [source](https://ui.adsabs.harvard.edu/abs/2013A%26A...556A.110B) |
| differs | medium | 378 | HD 219134 h | Eccentricity | 0.37 | 0.06 (+0.04/-0.04), Vogt et al. 2015 | [source](https://ui.adsabs.harvard.edu/abs/2015ApJ...814...12V) |
| differs | medium | 395 | HD 181433 d | Orbital period (d) | 2172.0 | 6896.1 (+102.7/-123.7), Standing et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026MNRAS.547ag370S) |
| differs | medium | 395 | HD 181433 d | Semi-major axis (au) | 3.0 | 6.74 (+0.18/-0.18), Standing et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026MNRAS.547ag370S) |
| differs | medium | 395 | HD 181433 d | Mass (M-earth) | 207.0 | 858.137 (+540.308/-635.657), An et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025ApJS..280...61A) |
| differs | medium | 415 | rho CrB b | Confidence tier | confirmed | controversial (pl_controv_flag = 1) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/rho%20CrB%20b) |
| differs | medium | 421 | HD 142 b | Mass (M-earth) | 397.0 | 2256.58 (+317.828/-317.828), Gaia Collaboration et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...674A..34G) |
| differs | medium | 431 | GJ 463 b | Mass (M-earth) | 524.0 | 1080.62 (+95.3485/-95.3485), Sozzetti 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...670L..17S) |
| differs | medium | 437 | HD 140901 c | Orbital period (d) | 7417.50547213 | 14386 (+8099/-4415), Philipot et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...678A.107P) |
| differs | medium | 437 | HD 140901 c | Semi-major axis (au) | 7.343138 | 11.8 (+4.1/-2.5), Philipot et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...678A.107P) |
| differs | medium | 443 | ups And c | Mass (M-earth) | 630.0 | 4443.24 (+731.005/-1684.49), McArthur et al. 2010 | [source](https://ui.adsabs.harvard.edu/abs/2010ApJ...715.1203M) |
| differs | medium | 448 | HR 810 b | Mass (M-earth) | 721.0 | 1970.54 (+158.914/-158.914), Gaia Collaboration et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...674A..34G) |
| differs | medium | 461 | ups And d | Mass (M-earth) | 1313.0 | 3257.74 (+222.48/-1048.83), McArthur et al. 2010 | [source](https://ui.adsabs.harvard.edu/abs/2010ApJ...715.1203M) |
| differs | medium | 492 | 51 Eri b | Orbital period (d) | 15000.0 | 9100 (+1100/-1500), Dupuy et al. 2022 | [source](https://ui.adsabs.harvard.edu/abs/2022MNRAS.509.4411D) |
| differs | medium | 492 | 51 Eri b | Semi-major axis (au) | 14.0 | 10.4 (+0.8/-1.1), Dupuy et al. 2022 | [source](https://ui.adsabs.harvard.edu/abs/2022MNRAS.509.4411D) |
| differs | medium | 492 | 51 Eri b | Eccentricity | 0.21 | 0.57 (+0.08/-0.06), Dupuy et al. 2022 | [source](https://ui.adsabs.harvard.edu/abs/2022MNRAS.509.4411D) |
| differs | medium | 493 | HD 142 c | Orbital period (d) | 6005.0 | 10159.6 (+380.84/-321.751), Feng et al. 2022 | [source](https://ui.adsabs.harvard.edu/abs/2022ApJS..262...21F) |
| differs | medium | 493 | HD 142 c | Semi-major axis (au) | 6.8 | 9.811 (+0.515/-0.52), Feng et al. 2022 | [source](https://ui.adsabs.harvard.edu/abs/2022ApJS..262...21F) |
| differs | medium | 505 | HD 160691 d | Mass (M-earth) | blank | 153-166 M-earth, Msini | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20160691%20e) |
| differs | medium | 531 | ksi UMa D | Mass (M-earth) | 13317.8 | 14-38 M-Jup | [source](https://doi.org/10.1088/0004-6256/145/3/84) |
| differs | low |  | 64 planets | Mass type | Mass, Msini | one or the other | [source](https://exoplanetarchive.ipac.caltech.edu/overview/L%2098-59%20f) |
| differs | low |  | 31 planets with no transit | Radius (R-earth) | a number with no mark | mass-radius estimates, not measurements |  |
| differs | low | 3 | AU Mic b | Semi-major axis (au) | 0.066 | 0.07 (+0.006/-0.007), Mallorquín et al. 2024 | [source](https://ui.adsabs.harvard.edu/abs/2024A&A...689A.132M) |
| differs | low | 3 | AU Mic b | Radius (R-earth) | 4.2033375 | 4.79 (+0.29/-0.29), Mallorquín et al. 2024 | [source](https://ui.adsabs.harvard.edu/abs/2024A&A...689A.132M) |
| differs | low | 12 | GJ 9827 d | Semi-major axis (au) | 0.05591 | 0.053 (+0.003/-0.003), Piaulet-Ghorayeb et al. 2024 | [source](https://ui.adsabs.harvard.edu/abs/2024ApJ...974L..10P) |
| differs | low | 25 | GJ 3470 b | Semi-major axis (au) | 0.031 | 0.0355 (+0.0019/-0.0019), Awiphan et al. 2016 | [source](https://ui.adsabs.harvard.edu/abs/2016MNRAS.463.2574A) |
| differs | low | 25 | GJ 3470 b | Radius (R-earth) | 3.8782794 | 4.57 (+0.18/-0.18), Awiphan et al. 2016 | [source](https://ui.adsabs.harvard.edu/abs/2016MNRAS.463.2574A) |
| differs | low | 85 | Wolf 1061 b | Semi-major axis (au) | 0.035509 | 0.0375 (+0.0012/-0.0013), Astudillo-Defru et al. 2017 | [source](https://ui.adsabs.harvard.edu/abs/2017A&A...602A..88A) |
| differs | low | 86 | LHS 1140 c | Radius (R-earth) | 1.1657256 | 1.272 (+0.026/-0.026), Cadieux et al. 2024 | [source](https://ui.adsabs.harvard.edu/abs/2024ApJ...960L...3C) |
| differs | low | 87 | L 98-59 c | Eccentricity | 0.103 | 0.002 (+0.002/-0.001), Cadieux et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025AJ....170..154C) |
| differs | low | 115 | L 98-59 e | Eccentricity | 0.128 | 0.012 (+0.009/-0.008), Cadieux et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025AJ....170..154C) |
| differs | low | 122 | HD 20794 d | Mass (M-earth) | 2.98 | 4.8 (+0.6/-0.6), Pepe et al. 2011 | [source](https://ui.adsabs.harvard.edu/abs/2011A%26A...534A..58P) |
| differs | low | 124 | TOI-1468 b | Radius (R-earth) | 1.2778146 | 1.401 (+0.059/-0.06), Meier Valdés et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025A&A...698A..68M) |
| differs | low | 130 | Wolf 1061 c | Semi-major axis (au) | 0.08427 | 0.089 (+0.0029/-0.0031), Astudillo-Defru et al. 2017 | [source](https://ui.adsabs.harvard.edu/abs/2017A&A...602A..88A) |
| differs | low | 134 | GJ 143 c | Mass (M-earth) | 3.7 | an upper limit | [source](https://arxiv.org/abs/2605.27002) |
| differs | low | 138 | GJ 676 A d | Semi-major axis (au) | 0.0413 | 0.039 (+0.001/-0.001), Feng et al. 2022 | [source](https://ui.adsabs.harvard.edu/abs/2022ApJS..262...21F) |
| differs | low | 141 | GJ 887 b | Eccentricity | 0.0 | 0.14 (+0.06/-0.06), Hartogh et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026A&A...707A..93H) |
| differs | low | 146 | G 9-40 b | Semi-major axis (au) | 0.0385 | 0.0418 (+0.00064/-0.00064), Luque et al. 2022 | [source](https://ui.adsabs.harvard.edu/abs/2022A&A...666A.154L) |
| differs | low | 162 | HD 39194 b | Semi-major axis (au) | 0.0519 | 0.05895 (+0.00092/-0.00092), Standing et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026MNRAS.547ag370S) |
| differs | low | 167 | TOI-2443 b | Radius (R-earth) | 2.7685983 | 2.363 (+0.066/-0.066), Naponiello et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025A&A...693A...7N) |
| differs | low | 176 | HD 39194 d | Semi-major axis (au) | 0.172 | 0.1949 (+0.0031/-0.0031), Standing et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026MNRAS.547ag370S) |
| differs | low | 206 | HD 7924 b | Semi-major axis (au) | 0.05664 | 0.06 (+0/-0), Stassun et al. 2017 | [source](https://ui.adsabs.harvard.edu/abs/2017AJ....153..136S) |
| differs | low | 206 | HD 7924 b | Eccentricity | 0.17 | 0.06 (+0.05/-0.05), Stassun et al. 2017 | [source](https://ui.adsabs.harvard.edu/abs/2017AJ....153..136S) |
| differs | low | 235 | HD 39194 c | Semi-major axis (au) | 0.0954 | 0.1083 (+0.0017/-0.0017), Standing et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026MNRAS.547ag370S) |
| differs | low | 247 | HD 97658 b | Radius (R-earth) | 2.390241881 | 2.12 (+0.06/-0.06), Ellis et al. 2021 | [source](https://ui.adsabs.harvard.edu/abs/2021AJ....162..118E) |
| differs | low | 252 | GJ 1214 b | Semi-major axis (au) | 0.01411 | 0.01505 (+0.00011/-0.00011), Mahajan et al. 2024 | [source](https://ui.adsabs.harvard.edu/abs/2024ApJ...963L..37M) |
| differs | low | 292 | HD 134606 c | Orbital period (d) | 59.519 | 58.883 (+0.041/-0.039), Li et al. 2024 | [source](https://ui.adsabs.harvard.edu/abs/2024AJ....167..155L) |
| differs | low | 292 | HD 134606 c | Eccentricity | 0.29 | 0.055 (+0.062/-0.04), Li et al. 2024 | [source](https://ui.adsabs.harvard.edu/abs/2024AJ....167..155L) |
| differs | low | 312 | GJ 411 c | Orbital period (d) | 3190.0 | 2946 (+210/-180), Hurt et al. 2022 | [source](https://ui.adsabs.harvard.edu/abs/2022AJ....163..218H) |
| differs | low | 312 | GJ 411 c | Semi-major axis (au) | 3.1 | 2.94 (+0.14/-0.12), Hurt et al. 2022 | [source](https://ui.adsabs.harvard.edu/abs/2022AJ....163..218H) |
| differs | low | 312 | GJ 411 c | Radius (R-earth) | 4.4387244 | 3.76 (+0/-0), Calculated Value | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2095735%20c) |
| differs | low | 364 | HD 104067 b | Eccentricity | 0.0 | 0.123 (+0.048/-0.051), Kane et al. 2024 | [source](https://ui.adsabs.harvard.edu/abs/2024AJ....167..239K) |
| differs | low | 374 | GJ 649 b | Eccentricity | 0.3 | 0.083 (+0.068/-0.055), Pinamonti et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...677A.122P) |
| differs | low | 378 | HD 219134 h | Orbital period (d) | 2198.0 | 2247 (+43/-43), Vogt et al. 2015 | [source](https://ui.adsabs.harvard.edu/abs/2015ApJ...814...12V) |
| differs | low | 385 | HD 93083 b | Semi-major axis (au) | 0.477 | 0.508 (+0.005/-0.005), Stoeva et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026A&A...708A.232S) |
| differs | low | 388 | HD 75289 b | Semi-major axis (au) | 0.046 | 0.05 (+0/-0), Stassun et al. 2017 | [source](https://ui.adsabs.harvard.edu/abs/2017AJ....153..136S) |
| differs | low | 400 | HD 181433 c | Orbital period (d) | 962.0 | 1018.5 (+1.47/-0.78), Standing et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026MNRAS.547ag370S) |
| differs | low | 400 | HD 181433 c | Semi-major axis (au) | 1.76 | 1.885 (+0.042/-0.044), Standing et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026MNRAS.547ag370S) |
| differs | low | 411 | GJ 849 c | Orbital period (d) | 5520.0 | 5990 (+110/-100), Pinamonti et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...677A.122P) |
| differs | low | 412 | GJ 832 b | Orbital period (d) | 3660.0 | 3853 (+51/-47), Philipot et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...678A.107P) |
| differs | low | 413 | eps Eri b | Orbital period (d) | 2651.0 | 2680 (+30/-30), Thompson et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025AJ....170..301T) |
| differs | low | 423 | HD 19994 b | Orbital period (d) | 535.7 | 466.2 (+1.7/-1.7), Wittenmyer et al. 2009 | [source](https://ui.adsabs.harvard.edu/abs/2009ApJS..182...97W) |
| differs | low | 423 | HD 19994 b | Semi-major axis (au) | 1.42 | 1.305 (+0.016/-0.016), Wittenmyer et al. 2009 | [source](https://ui.adsabs.harvard.edu/abs/2009ApJS..182...97W) |
| differs | low | 423 | HD 19994 b | Eccentricity | 0.3 | 0.063 (+0.062/-0.062), Wittenmyer et al. 2009 | [source](https://ui.adsabs.harvard.edu/abs/2009ApJS..182...97W) |
| differs | low | 424 | GJ 317 c | Orbital period (d) | 6739.323 | 6500 (+169/-166), Morales et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025A&A...700A.242M) |
| differs | low | 428 | HD 27442 b | Orbital period (d) | 415.2 | 428.1 (+1.1/-1.1), Butler et al. 2006 | [source](https://ui.adsabs.harvard.edu/abs/2006ApJ...646..505B) |
| differs | low | 428 | HD 27442 b | Semi-major axis (au) | 1.16 | 1.271 (+0.073/-0.073), Butler et al. 2006 | [source](https://ui.adsabs.harvard.edu/abs/2006ApJ...646..505B) |
| differs | low | 435 | HD 128311 b | Orbital period (d) | 460.1 | 453.019 (+0.404/-0.404), McArthur et al. 2014 | [source](https://ui.adsabs.harvard.edu/abs/2014ApJ...795...41M) |
| differs | low | 437 | HD 140901 c | Eccentricity | 0.607482 | 0.77 (+0.06/-0.07), Philipot et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...678A.107P) |
| differs | low | 444 | HD 70642 b | Orbital period (d) | 2231.0 | 2124.54 (+14.65/-13.51), Barbato et al. 2018 | [source](https://ui.adsabs.harvard.edu/abs/2018A&A...615A.175B) |
| differs | low | 448 | HR 810 b | Orbital period (d) | 320.1 | 302.8 (+2.3/-2.3), Stassun et al. 2017 | [source](https://ui.adsabs.harvard.edu/abs/2017AJ....153..136S) |
| differs | low | 452 | GJ 328 b | Orbital period (d) | 4100.0 | 3771 (+17/-17), Pinamonti et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...677A.122P) |
| differs | low | 452 | GJ 328 b | Semi-major axis (au) | 4.5 | 4.11 (+0.16/-0.18), Pinamonti et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...677A.122P) |
| differs | low | 452 | GJ 328 b | Eccentricity | 0.37 | 0.227 (+0.015/-0.015), Pinamonti et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...677A.122P) |
| differs | low | 453 | HD 60532 c | Orbital period (d) | 607.06 | 600.1 (+2.4/-2.4), Borgniet et al. 2017 | [source](https://ui.adsabs.harvard.edu/abs/2017A&A...599A..57B) |
| differs | low | 457 | AF Lep b | Orbital period (d) | 8030.0 | 8905 (+400/-150), Denis et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025A&A...696A...6D) |
| differs | low | 457 | AF Lep b | Semi-major axis (au) | 8.4 | 8.996 (+0.19/-0.077), Denis et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025A&A...696A...6D) |
| differs | low | 457 | AF Lep b | Eccentricity | 0.24 | 0.015 (+0.029/-0.011), Denis et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025A&A...696A...6D) |
| differs | low | 458 | HD 128311 c | Orbital period (d) | 910.7 | 921.538 (+1.15/-1.15), McArthur et al. 2014 | [source](https://ui.adsabs.harvard.edu/abs/2014ApJ...795...41M) |
| differs | low | 459 | 55 Cnc d | Orbital period (d) | 5574.2 | 4799 (+4.9/-15), Moutou et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026A&A...705A.190M) |
| differs | low | 459 | 55 Cnc d | Semi-major axis (au) | 5.957 | 5.6 (+0.1/-0.1), Moutou et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026A&A...705A.190M) |
| differs | low | 460 | GJ 504 b | Radius (R-earth) | 10.760544 | 12.1057 (+0.448359/-0.336269), Mâlin et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025A&A...693A.315M) |
| differs | low | 462 | HD 216437 b | Orbital period (d) | 1256.0 | 1359 (+1/-1), Philipot et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...678A.107P) |
| differs | low | 462 | HD 216437 b | Semi-major axis (au) | 2.32 | 2.57 (+0.04/-0.04), Philipot et al. 2023 | [source](https://ui.adsabs.harvard.edu/abs/2023A&A...678A.107P) |
| differs | low | 466 | HD 160691 c | Eccentricity | 0.172 | 0.039 (+0.011/-0.011), Harada et al. 2025 | [source](https://ui.adsabs.harvard.edu/abs/2025AJ....170..343H) |
| differs | low | 475 | HD 87883 b | Orbital period (d) | 2754.0 | 3006 (+117/-124), Li et al. 2021 | [source](https://ui.adsabs.harvard.edu/abs/2021AJ....162..266L) |
| differs | low | 475 | HD 87883 b | Eccentricity | 0.53 | 0.72 (+0.038/-0.027), Li et al. 2021 | [source](https://ui.adsabs.harvard.edu/abs/2021AJ....162..266L) |
| differs | low | 477 | gam Cep b | Mass (M-earth) | 2098.0 | 2987.59 (+222.48/-349.611), Benedict et al. 2018 | [source](https://ui.adsabs.harvard.edu/abs/2018RNAAS...2....7B) |
| differs | low | 481 | COCONUTS-2 A b | Semi-major axis (au) | 6471.0 | 7506 (+5205/-2060), Zhang et al. 2021 | [source](https://ui.adsabs.harvard.edu/abs/2021ApJ...916L..11Z) |
| differs | low | 483 | HD 111232 b | Orbital period (d) | 1143.0 | 1169.13 (+0.6138/-0.39663), Feng et al. 2022 | [source](https://ui.adsabs.harvard.edu/abs/2022ApJS..262...21F) |
| differs | low | 483 | HD 111232 b | Semi-major axis (au) | 1.97 | 2.148 (+0.088/-0.097), Feng et al. 2022 | [source](https://ui.adsabs.harvard.edu/abs/2022ApJS..262...21F) |
| differs | low | 485 | bet Pic b | Orbital period (d) | 7665.0 | 8682 (+55/-58), Sutlieff et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026ApJ..1006L..10S) |
| differs | low | 485 | bet Pic b | Semi-major axis (au) | 9.1 | 10.07 (+0.03/-0.03), Sutlieff et al. 2026 | [source](https://ui.adsabs.harvard.edu/abs/2026ApJ..1006L..10S) |
| differs | low | 530 | GJ 570 G | Planet | GJ 570 G | GJ 570 D (Burgasser et al. 2000) | [source](https://doi.org/10.1086/312522) |
| differs | low | 533 | GJ 569 Bb | Mass (M-earth) | 16647.3 | 58 (+7/-9) M-Jup | [source](https://arxiv.org/abs/1703.05775) |
| differs | low | 535 | pi1 Cnc Ea | Planet | pi1 Cnc Ea | Gl 337 C (Wilson et al. 2001) | [source](https://doi.org/10.1086/323134) |
| differs | low | 537 | BD+37 1091 Ab | Planet | BD+37 1091 Ab | HD 33632 Ab (Currie et al. 2020) | [source](https://doi.org/10.3847/2041-8213/abc631) |
| differs | low | 539 | GJ 310.1 Bb | Planet | GJ 310.1 Bb | HD 72946 B (Maire et al. 2020) | [source](https://doi.org/10.1051/0004-6361/201937134) |

## Reference Constants

1 bad_citation, 2 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| bad_citation | low | 3 | Ethane (C2H6) | Antoine A, B, C and range | 3.95405 / 663.72 / -16.469, 130.05-198.2 K, NIST | NIST lists 4.50706/791.3/-6.422 and 3.93835/659.739/-16.719, not this set | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C74840&Mask=4) |
| differs | low | 7 | Formamide (HCONH2) | Triple point | 2.0 C | NIST 2.45-2.57 C | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C75127&Mask=4) |
| differs | low | 4 | Ammonia (NH3) | Triple pressure | 0.06091 bar | 0.0606 bar | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7664417&Mask=4) |

## Rejected candidates

1 unsubstantiated, 1 wrong, 1 bad_citation, 1 unsourced, 1 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | low | 104 | GJ 275.2 Ab | Radius (R-earth), Radius (R-Jup) | 3.22 R-earth (0.287 R-Jup) | no source gives a radius; a body of 83.8 M-Jup is about 1 R-Jup | [source](https://doi.org/10.1086/112967) |
| wrong | medium | 10-14 | Gaia-ASOI-008, -003, -037, -054, -025 | Radius (R-earth), Radius (R-Jup) | 1.031487 | Gaia gives no radius; 1.0314874 is TOI-6276.03's radius | [source](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+*+from+toi+where+toi=6276.03&format=csv) |
| bad_citation | low | 102 | VB 8 B | Rejected because | "Perrier & Mariotti 1987, ApJ 312 (page not verified)" | ApJ 312, L27, "On the binary nature of Van Biesbroeck 8", doi:10.1086/184813 | [source](https://doi.org/10.1086/184813) |
| unsourced | low | 91-97 | GJ 229 b, GJ 229 A c, HIP 48714 b, GJ 96 b, GJ 682 b, GJ 682 c, Kapteyn c | Source / discovery reference | blank | discovery papers exist | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%20682%20b) |
| differs | low | 9 | TOI-1760.01 | Period, radius | 11.062666 d, 2.643702 R-earth | 11.0618987 d, 1.6314904 R-earth | [source](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+*+from+toi+where+toi=1760.01&format=csv) |

## Sgr A S-stars

11 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| differs | medium | 57 | G1 | Semi-major axis (arcsec); Orbital eccentricity (e) | a 0.23", e 0.76 (40-year orbit) | Table B.1 has these numbers (+/-0.06"), but the same paper warns that G1 alone is only poorly constrained, especially in a and e; its joint fit (Table B.2) has a 0.954", e 0.981 | [source](https://arxiv.org/abs/2510.00897) |
| differs | medium | 11 | S14 | Mass (M-sun); Effective temp (K) | class B4-9 V, mass 7.7, Teff 21200.0 (inferred from K) | The published class on the same row is B4-9 V; the dwarf sequence puts these values at B1.5-B2 V | [source](https://arxiv.org/abs/astro-ph/0601268) |
| differs | medium | 20 | S31 | Mass (M-sun); Effective temp (K) | class B4-9 V, mass 7.7, Teff 21200.0 (inferred from K) | The published class on the same row is B4-9 V; the dwarf sequence puts these values at B1.5-B2 V | [source](https://arxiv.org/abs/astro-ph/0601268) |
| differs | medium | 51 | S5 | Mass (M-sun); Effective temp (K) | class B4/9V, mass 10.0, Teff blank (inferred from K) | The published class on the same row is B4-9 V; the dwarf sequence puts these values at B1.5-B2 V | [source](https://arxiv.org/abs/astro-ph/0601268) |
| differs | medium | 58 | G2 | Mass (M-sun) | 0.4 | Peissker 2024 gives 0.4 +/- 0.2 from a model in which G2 is a young star; Gillessen et al. 2026 argue G2 is a gas cloud with no star, of a few Earth masses | [source](https://arxiv.org/abs/2406.09916) |
| differs | low | 44 | S4711 | Radial velocity (km/s) | -2198 at 2026.77, computed from the published orbit | The published orbit, read in the receding-node convention, gives about +720 km/s in 2007; the same paper measured -291 +/- 55 km/s | [source](https://arxiv.org/abs/2008.04764) |
| differs | low | 20 | S31 | Radial velocity (km/s) | computed from the Gillessen 2017 orbit | Table 5 velocities differ from that orbit by a median 233 km/s | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJ/837/30) |
| differs | low | 26 | S55 | Measured radial velocity (km/s) | -732 | The refitted orbit gives about -152 km/s at that epoch | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJ/837/30) |
| differs | low | 58 | G2 | Semi-major axis (arcsec) | 1.50 | Peissker 2024 finds 17.23 mpc, about 0.43" | [source](https://arxiv.org/abs/2406.09916) |
| differs | low | 55 | R70 | Stellar Class | blank | Paumard et al. 2006 list E54 (IRS 34E) as O9-9.5 I | [source](https://arxiv.org/abs/astro-ph/0601268) |
| differs | low | 49 | S4716 | Semi-major axis (AU), pericentre and 7 motion columns | notes say INFERRED | no orange border | [source](https://arxiv.org/abs/2207.02142) |

## Solar System Reference

2 wrong, 1 unsourced, 1 differs, 1 not_checked

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | medium | 5 | Mars | Solvents Liquid Here at 1 bar | Ammonia, Ethane | At the row's own -47.7 C ethane is a gas (boils at -88.6 C) | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C74840&Mask=4) |
| wrong | low | 7 | Jupiter | Solvents Liquid Here at 1 bar | Methane, Ethane | At the row's own -151.1 C methane is a gas (boils at -161.5 C) | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C74828&Mask=4) |
| unsourced | low | 2-8 | All bodies | Measured Surface Temp | 100-700, 737, 288, 210, 168, 165, 94 K, no source | Wikipedia: Venus 737, Earth 287.9, Mars about 213, Jupiter 165 at 1 bar, Titan 93.7 | [source](https://en.wikipedia.org/wiki/Venus) |
| differs | low | 8 | Saturn / Titan | Solvents Liquid Here at 1 bar | Methane, Ethane | At the row's 90.1 K both are just frozen (90.65, 90.35 K); both are liquid at the measured 94 K | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C74828&Mask=4) |
| not_checked | medium |  | Ceres | Source | no citation | No source on file and none found or opened here |  |

## Solvent Chemistry Reference

2 differs, 2 not_checked

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| differs | medium | 6, 16 | Water (H2O) | Dielectric constant | 78.4, "quoted at the values used in Bains et al. (2021)" | Bains uses 84 | [source](https://www.mdpi.com/2075-1729/11/5/400) |
| differs | low | 4, 16 | Ammonia (NH3) | Dielectric constant | 25.0 "at its own liquid temperature" | Housecroft & Sharpe 25.0; Wikipedia 22 at 239 K | [source](https://www.pearsoncanada.ca/media/highered-showcase/9780273742753/9780273742753_chapter9.pdf) |
| not_checked | medium |  | Methane (CH4); Ethane (C2H6); Carbon Dioxide (50 bar); Liquid Sulfur (115-159 C) | Source | no citation | No source on file and none found or opened here |  |
| not_checked | low | 2, 3, 5, 8 | Methane, ethane, CO2, sulfur | Dielectric constant | 1.7, 1.9, 1.6, 3.5 | No source on file |  |

## Solvent Compatibility Matrix

2 unsubstantiated, 2 wrong, 2 inferred

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | medium | 15 | Polyphosphate / trimetaphosphate | Key Finding | polyphosphoric acid is industrially made in sulfuric and oleum media | Wikipedia: formed by removing water from phosphoric acid, often by heating | [source](https://en.wikipedia.org/wiki/Polyphosphoric_acid) |
| unsubstantiated | low | 8 | Thioesters (R-CO-S-R') | Key Finding | S-methyl thioacetate melts near 216 K | NIST, Wikipedia and PubChem show a boiling point and no melting point | [source](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1534083&Mask=4) |
| wrong | low | 2 | ATP | Key Finding | works in exactly the three high-dielectric protic solvents | Its own row: workable in two, Fails in sulfuric acid |  |
| wrong | low | 17 | Cyanamide / carbodiimide | Key Finding | one of only two entries that score higher outside water than in it | Six do: PEP, creatine phosphate, thiol/disulfide, cyanamide, HNCO, acetylene + H2 |  |
| inferred | medium |  | ATP; GTP / UTP / CTP / ITP; Inorganic pyrophosphate (PPi); Phosphoenolpyruvate (PEP); Creatine phosphate; Acetyl phosph… | Source | no citation | No source on file and none found or opened here |  |
| inferred | low | 2-20 | All 19 entries | Ratings (152 cells) | Excellent to Fails | No measurement; the tab says so itself |  |

## Sources for Solvent Chemistry

3 differs, 1 inferred, 1 not_checked

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| differs | low | 3 | S2 | Used For | underlies most NIST Antoine sets used here | True for ammonia, water, formamide; methane is Prydz & Goodwin 1972; ethane's set is not on NIST | [source](https://doi.org/10.1021/ie50448a022) |
| differs | low | 13, 17 | S13 | Gap statement | no verified vapour-pressure curve for H2SO4 | Ayers et al. 1980, "On the vapor pressure of sulfuric acid", is on the same tab | [source](https://doi.org/10.1029/gl007i006p00433) |
| differs | low | 36 | S15 | Used For | formamide 110; water 78 | The patent gives formamide 110; the handbook it is said to quote was not found in its text | [source](https://patents.google.com/patent/US8582207B2/en) |
| inferred | medium |  | S10; S17; S18 | Source | no citation | No source on file and none found or opened here |  |
| not_checked | low | 9 | S8 | Used For | 0.95, 1.37, 1.67 AU | Paper not opened; Kopparapu 2013 quotes 0.95-1.67 from it | [source](https://arxiv.org/abs/1301.6674) |

## Special Object Trajectories

4 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| differs | medium |  | Parker Solar Probe | X, Y, Z (AU) | 502 samples differ from JPL today by more than 1 part in 10,000 | Largest difference: 0.0069 AU, 15% of its distance from the Sun, on 2029-10-28 | [source](https://ssd.jpl.nasa.gov/horizons/) |
| differs | low |  | Psyche | X, Y, Z (AU) | 16 samples differ from JPL today by more than 1 part in 10,000 | Largest difference: 0.011 AU, June 2027 | [source](https://ssd.jpl.nasa.gov/horizons/) |
| differs | low |  | BepiColombo | X, Y, Z (AU) | 26 samples differ from JPL today by more than 1 part in 10,000 | Largest difference: 0.0002 AU | [source](https://ssd.jpl.nasa.gov/horizons/) |
| differs | low |  | Hayabusa2 | X, Y, Z (AU) | 6 samples differ from JPL today by more than 1 part in 10,000 | Largest difference: 0.0004 AU, February 2027 | [source](https://ssd.jpl.nasa.gov/horizons/) |

## Special Objects

2 unsubstantiated, 1 wrong, 17 differs, 5 not_checked

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | medium | 38 | Wow! signal (positive horn) | Distance min (ly) | 294.0 | No source gives a minimum distance for the signal | [source](https://gea.esac.esa.int/tap-server/tap/sync) |
| unsubstantiated | medium | 39 | Wow! signal (negative horn) | Distance min (ly) | 308.0 | No source gives a minimum distance for the signal | [source](https://gea.esac.esa.int/tap-server/tap/sync) |
| wrong | medium | 40 | BLC1 | Distance (ly) | 4.344 | Proxima Centauri is at 4.2465 ly (Gaia DR3 parallax 768.0665 mas) | [source](https://simbad.harvard.edu/simbad/sim-id?Ident=Proxima+Centauri) |
| differs | medium | 19 | BepiColombo | Status | MPO-Mio separation due 9-10 December 2026 | The orbiters separated on 9 December 2026 (22:47 GMT), confirmed 10 December | [source](https://www.esa.int/Science_Exploration/Space_Science/BepiColombo/Latest_updates_BepiColombo_s_arrival_at_Mercury) |
| differs | medium | 7 | Parker Solar Probe | Status | 26th close approach completed 2025-12-13 | 30th close approach on 1 December 2026 | [source](https://science.nasa.gov/blogs/parker-solar-probe/2026/12/09/nasas-parker-solar-probe-marks-30th-solar-encounter/) |
| differs | medium | 11 | Juno | Status | no official end-of-mission or further-extension statement was found (see unverified) | NASA published an image Juno took on a close pass of Thebe on 1 May 2026 | [source](https://science.nasa.gov/photojournal/nasas-juno-misson-captures-jupiter-moon-thebe/) |
| differs | medium | 37 | C/2014 UN271 (Bernardinelli-Bernstein) | Semi-major axis, aphelion, period, eccentricity, perihelion distance, argument of perihel… | JPL solution 156: a 34976.34241321595 AU, Q 69941.7453761672 AU, P 6541386.0 yr | JPL solution 160 (15 December 2026): a 54,110 AU, Q 108,210 AU, P 12.59 Myr. The discovery paper's previous aphelion is 40,400 AU | [source](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2014%20UN271) |
| differs | medium | 23 | OSIRIS-REx | Flybys and events | 2029-04-14 05:06 Apophis arrival, 39,836 km | Distance is still falling then (35,835 km at 11:06), and NASA gives the rendezvous as June 2029 | [source](https://science.nasa.gov/mission/osiris-apex/) |
| differs | low | 24 | Hayabusa2 | Flybys and events | Torifune flyby at 46 km (computed), beside JAXA's 744 m | JAXA: 744 m from the centre, 18:30:00 on 5 July 2026 (Japan time) | [source](https://global.jaxa.jp/press/2026/07/20260730-1_e.html) |
| differs | low | 17 | Dawn | Flybys and events | computed arrivals: Vesta 2011-07-24, Ceres 2015-02-23 | Published: 16 July 2011 and 6 March 2015 | [source](https://nssdc.gsfc.nasa.gov/nmc/spacecraft/display.action?id=2007-043A) |
| differs | low | 16 | Rosetta | Flybys and events | computed arrival at 67P 2014-08-10 | Published: 6 August 2014 | [source](https://www.esa.int/Science_Exploration/Space_Science/Rosetta/Rosetta_factsheet) |
| differs | low | 19 | BepiColombo | Flybys and events | computed Mercury arrival 2026-10-26, 88,204 km | Orbit insertion 21 November 2026 | [source](https://www.esa.int/Science_Exploration/Space_Science/BepiColombo/Latest_updates_BepiColombo_s_arrival_at_Mercury) |
| differs | low | 14 | Lucy | Flybys and events | Patroclus flyby computed for 2033-02-27 | NSSDCA: 2 March 2033; NASA Science: 3 March 2033 | [source](https://nssdc.gsfc.nasa.gov/nmc/spacecraft/display.action?id=2021-093A) |
| differs | low | 20 | Solar Orbiter | Flybys and events | 2021-11-26 Earth flyby (published list); 2021-11-27 (computed) | 27 November 2021 | [source](https://www.esa.int/Science_Exploration/Space_Science/Solar_Orbiter/Solar_Orbiter_perihelia_and_flybys) |
| differs | low | 20 | Solar Orbiter | Closest to the Sun date | 2027-02-06, 0.2808 AU | ESA lists the same pass, in the future | [source](https://www.esa.int/Science_Exploration/Space_Science/Solar_Orbiter/Solar_Orbiter_perihelia_and_flybys) |
| differs | low | 21 | Mariner 2 | Flybys and events | Venus pass at 40,949 km (computed) and 34,773 km (published) | Both right: the first is from the centre of Venus, the second from the surface | [source](https://nssdc.gsfc.nasa.gov/nmc/spacecraft/display.action?id=1962-041A) |
| differs | low | 38 | Wow! signal (positive horn) | RA (deg, ICRS) | 291.3792 | Mendez et al. 2025 revise the two positions to 19h25m02s and 19h27m55s, +/-3 s | [source](https://arxiv.org/abs/2508.10657) |
| differs | low | 39 | Wow! signal (negative horn) | RA (deg, ICRS) | 292.0917 | Mendez et al. 2025 revise the two positions to 19h25m02s and 19h27m55s, +/-3 s | [source](https://arxiv.org/abs/2508.10657) |
| differs | low | 46 | SN 1987A | Links | no link for the distance | Panagia: 51.4 +/- 1.2 kpc | [source](https://arxiv.org/abs/astro-ph/0309416) |
| differs | low | 12 | Ulysses | Links | "ESA: Ulysses factsheet" | The address now lands on ESA's "Ulysses science highlights" | [source](https://www.esa.int/Science_Exploration/Space_Science/Ulysses_factsheet) |
| not_checked | low | 9 | Europa Clipper | Links | 1 jpl.nasa.gov link (Mars assist, 1 March 2025) | The site answers 403 to scripts |  |
| not_checked | low | 10 | Galileo | Links | 1 jpl.nasa.gov link | The site answers 403 to scripts |  |
| not_checked | low | 30 | Oort cloud, inner edge | Links | 1 jpl.nasa.gov link | The site answers 403 to scripts |  |
| not_checked | low | 31 | Oort cloud, outer edge | Links | 1 jpl.nasa.gov link | The site answers 403 to scripts |  |
| not_checked | low | 42 | Human radio shell | Links | 3 ethw.org links, the only sources on the row for 1901, 1920 and 1946 | The site answers 403 to scripts | [source](https://spectrum.ieee.org/project-diana-honored-with-an-ieee-milestone) |

## Systems within 100 ly

1 unsubstantiated, 14 wrong, 6 bad_citation, 1 unsourced, 68 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | medium | 505 | GJ 4042 | Age (Gyr) | 13.5 | no value of this quantity found in the catalogues searched | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%204042) |
| wrong | high | 211 | GJ 806 | Host luminosity (L-sun) | 0.0026 | 0.026 (Palle et al. 2023: 0.02598; Gaia DR3 FLAME 0.02608; TIC 0.02654) | [source](https://ui.adsabs.harvard.edu/abs/2023A%26A...678A..80P/abstract) |
| wrong | high | 190 | HD 101930 | Stars in system | 1.0 | 2: HD 101930 B (TYC 8638-366-1), M0-M1, 73 arcsec = 2187 AU (Gonzalez-Payo et al. 2024, table B4); NASA archive sy_snum = 2 | [source](https://arxiv.org/abs/2407.20138) |
| wrong | medium | 324 | GJ 1177 A | Host luminosity (L-sun) | 0.0835 | A itself: 0.1234 (TIC v8.2 30175418), 0.1151 (Gaia DR4 FLAME). 0.0835 is GJ 1177 B in Tuomi et al. 2019 | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=IV/39/tic82&TIC=30175418) |
| wrong | medium |  | 133 hosts, e.g. Wolf 327, TOI-5789, TOI-912 | HZ distance | "Teff outside 2600-7200 K (Kopparapu limits do not apply)" | the Teff on the same row is inside 2600-7200 K, so the limits do apply | [source](https://arxiv.org/abs/1301.6674) |
| wrong | medium | 32 | TOI-2443 | HZ distance | 0.329 - 0.830 | 0.300 - 0.756 from the L (0.14355636) and Teff (4357.0) on the row | [source](https://arxiv.org/abs/1301.6674) |
| wrong | medium | 75 | HR 810 | HZ distance | 1.485 - 3.463 | 0.982 - 2.288 from the L (1.741391) and Teff (5997.0) on the row | [source](https://arxiv.org/abs/1301.6674) |
| wrong | medium | 101 | HD 70642 | HZ distance | 0.611 - 1.445 | 0.752 - 1.779 from the L (0.99568564) and Teff (5670.0) on the row | [source](https://arxiv.org/abs/1301.6674) |
| wrong | medium | 110 | HD 4308 | HZ distance | 0.654 - 1.552 | 0.766 - 1.817 from the L (1.026265) and Teff (5597.0) on the row | [source](https://arxiv.org/abs/1301.6674) |
| wrong | medium | 118 | HD 33564 | HZ distance | 0.950 - 2.191 | 1.336 - 3.081 from the L (3.2884624) and Teff (6250.0) on the row | [source](https://arxiv.org/abs/1301.6674) |
| wrong | medium | 131 | HD 216437 | HZ distance | 0.791 - 1.875 | 1.140 - 2.702 from the L (2.2837708) and Teff (5636.0) on the row | [source](https://arxiv.org/abs/1301.6674) |
| wrong | medium | 158 | HD 160691 | HZ distance | 0.914 - 2.159 | 1.036 - 2.447 from the L (1.8936305) and Teff (5700.0) on the row | [source](https://arxiv.org/abs/1301.6674) |
| wrong | medium | 165 | HD 150706 | HZ distance | 0.647 - 1.525 | 0.770 - 1.815 from the L (1.049383) and Teff (5741.0) on the row | [source](https://arxiv.org/abs/1301.6674) |
| wrong | medium | 310 | 14 Her | HZ distance | 0.458 - 1.102 | 0.631 - 1.518 from the L (0.6816883) and Teff (5311.0) on the row | [source](https://arxiv.org/abs/1301.6674) |
| wrong | medium | 337 | RR Cae | Host mass (M-sun) | 0.622 | white dwarf 0.440 +/- 0.022, red dwarf 0.182 (Maxted et al. 2007); 0.622 is their sum | [source](https://arxiv.org/abs/astro-ph/0702005) |
| bad_citation | medium |  | 48 hosts (HIP 47619, CM Dra, 61 Cyg A and others), rows 29,35,314,316,319,320,322,326,334,339,340,342,345,346,348,350,3… | Host luminosity (L-sun) | the note of Wolf 359: "R = 0.144 R-sun and Teff = 2749 K" | the numbers are matched one by one elsewhere in this file | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=IV/39/tic82) |
| bad_citation | medium | 307 | 51 Eri | Stars in system (note) | Feigelson et al. 2006, ApJ 649, L29 | Feigelson et al. 2006, AJ 131, 1730: "51 Eridani and GJ 3305: A 10-15 Myr old Binary Star System at 30 Parsecs" | [source](https://doi.org/10.1086/499923) |
| bad_citation | low | 2 | YZ Cet | Radial velocity (km/s) | 28.2 | 28.27 (Fouque et al. 2018, SIMBAD); Gaia DR4 26.90 | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=J/A%2BA/670/A19/cns5) |
| bad_citation | low | 51 | Ross 128 | Radial velocity (km/s) | -31.0 | -30.66 (Fouque et al. 2018, SIMBAD); Gaia DR4 -30.663 | [source](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=J/A%2BA/670/A19/cns5) |
| bad_citation | low | 191 | Gliese 48 | Existence | confirmed: SIMBAD, NASA Exoplanet Archive, Gaia DR3 | not in the archive tables ps or pscomppars by name, Gaia id or position | [source](https://exoplanetarchive.ipac.caltech.edu/) |
| bad_citation | low | 224 | GJ 523 | Existence | confirmed: SIMBAD, NASA Exoplanet Archive, Gaia DR3 | not in the archive tables ps or pscomppars by name, Gaia id or position | [source](https://exoplanetarchive.ipac.caltech.edu/) |
| unsourced | medium |  | 26 hosts of candidates with 2 to 4 stars: tet Cyg, GJ 169.1 B, HD 75632 B, BD+45 2247 B, PM J22403-4931 B, HD 175224 B,… | Stars in system | 2 to 4 stars, named in System stars | none of these companions has a row on Multi-stars | [source](https://simbad.harvard.edu/) |
| differs | high | 391 | GJ 739 | Host luminosity (L-sun) | 0.0107 | 0.0273 TIC, 0.0323 FLAME | [source](https://arxiv.org/abs/1906.04644) |
| differs | high | 392 | GJ 588 | Host luminosity (L-sun) | 0.0098 | 0.0302 FLAME | [source](https://arxiv.org/abs/1906.04644) |
| differs | high | 407 | GJ 3325 | Host luminosity (L-sun) | 0.0056 | 0.0104 TIC | [source](https://arxiv.org/abs/1906.04644) |
| differs | high | 413 | GJ 553.1 | Host luminosity (L-sun) | 0.0037 | 0.0125 TIC | [source](https://arxiv.org/abs/1906.04644) |
| differs | high | 420 | GJ 754 | Host luminosity (L-sun) | 0.0013 | 0.0040 TIC | [source](https://arxiv.org/abs/1906.04644) |
| differs | medium | 373 | GJ 846 | Host luminosity (L-sun) | 0.0431 | 0.0617 TIC, 0.0668 FLAME | [source](https://arxiv.org/abs/1906.04644) |
| differs | medium | 369 | GJ 2049 | Host luminosity (L-sun) | 0.0514 | 0.0761 TIC | [source](https://arxiv.org/abs/1906.04644) |
| differs | medium | 375 | GJ 3822 | Host luminosity (L-sun) | 0.0339 | 0.0601 TIC | [source](https://arxiv.org/abs/1906.04644) |
| differs | medium | 368 | GJ 784 | Host luminosity (L-sun) | 0.0531 | 0.0616 FLAME | [source](https://arxiv.org/abs/1906.04644) |
| differs | medium | 380 | GJ 821 | Host luminosity (L-sun) | 0.0272 | 0.0220 TIC, 0.0202 FLAME | [source](https://arxiv.org/abs/1906.04644) |
| differs | medium | 374 | GJ 205 | Host luminosity (L-sun) | 0.0417 | Tuomi et al. 2019 as printed (V-J temperature relation) | [source](https://arxiv.org/abs/1906.04644) |
| differs | medium | 419 | GJ 300 | Host luminosity (L-sun) | 0.0015 | Tuomi et al. 2019 as printed (V-J temperature relation) | [source](https://arxiv.org/abs/1906.04644) |
| differs | medium | 354 | HD 109647 | Host mass (M-sun) | 0.96 | 0.75 to 0.80 (TIC, Gaia DR3 and DR4); 0.960 is as printed in Grandjean et al. 2021 | [source](https://arxiv.org/abs/2106.10754) |
| differs | medium | 338 | alf Tau | Stars in system | 1.0 | alf Tau B, 33 arcsec = 681 AU; the table puts it at 21.16 pc against 20.43 pc for the star (Gonzalez-Payo et al. 2024, table B4) | [source](https://arxiv.org/abs/2407.20138) |
| differs | medium | 299 | AU Mic | Stars in system | 1.0 | AT Mic A and B, 4689 arcsec = 45,500 AU (Gonzalez-Payo et al. 2024, table B4) | [source](https://arxiv.org/abs/2407.20138) |
| differs | medium | 429 | GJ 388 | Metallicity [Fe/H] | -1.211 | the number is in Gaia DR4 gspspec; Tuomi et al. 2019 gives +0.07 | [source](https://arxiv.org/abs/1906.04644) |
| differs | medium | 50 | Ross 458 | Host luminosity (L-sun) | 0.044 | published values: 0.05039 (TIC v8.2 88138162), 0.0524 (Gaia DR4 ap_xp FLAME), 0.0525 (Hardegree-Ullman et al. 2023, AJ 165, ), 0.05585 (Maldonado et al. 2020, A&A 644, A68) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/Ross%20458) |
| differs | medium | 108 | HD 46375 | Host luminosity (L-sun) | 0.6582244042 | published values: 0.72946 (Ghezzi et al. 2010), 0.57368 (TIC v8.2 234928947), 0.56883 (Gaia DR2), 0.5576 (Gaia DR3 FLAME) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2046375) |
| differs | medium | 208 | GJ 86 | Host luminosity (L-sun) | 0.4771191075 | published values: 0.41976 (Turnbull 2015), 0.408 (TIC v8.2 220017951), 0.40783 (Gaia DR2), 0.3953 (Gaia DR3 FLAME) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%2086) |
| differs | medium | 295 | BD-210397 | Age (Gyr) | 5.1 | published values: 4 (Philipot et al. 2023), 6.2 (Frensch et al. 2023) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/BD-210397) |
| differs | medium | 467 | HD 35854 | Age (Gyr) | 1.37 | published values: 0.4 (Casagrande et al. 2011, A&A 530, A138), 0.3 (Casagrande et al. 2011, A&A 530, A138) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2035854) |
| differs | medium | 492 | GJ 3548 | Age (Gyr) | 8.4 | published values: 13.472 (Gaia DR4 ap_xp FLAME), 1.92277 (Gaia DR4 ap_rvs age_flame_spec) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%203548) |
| differs | low | 47 | tau Cet | Distance (ly) | 11.75 | 11.91 (Gaia DR3 and DR4) | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 105 | HD 60532 | Distance (ly) | 84.71 | 85.52 +/- 0.24 (DR3) | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 118 | HD 33564 | Distance (ly) | 68.34 | 67.79 +/- 0.10 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 121 | HD 27442 | Distance (ly) | 59.59 | 60.14 +/- 0.11 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 136 | HD 20794 | Distance (ly) | 19.58 | 19.70 +/- 0.01 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 140 | HD 19994 | Distance (ly) | 73.46 | 74.63 +/- 0.23 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 170 | HD 141004 | Distance (ly) | 38.53 | 38.86 +/- 0.07 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 282 | gam Cep | Distance (ly) | 46.0 | 44.98 +/- 0.09 (RUWE 3.2); on file is Hipparcos, kept on purpose by a note | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 302 | 70 Vir | Distance (ly) | 58.39 | 59.03 +/- 0.08 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 303 | 7 CMa | Distance (ly) | 64.61 | 66.77 +/- 0.18 (RUWE 2.4); on file is Hipparcos, kept on purpose by a note | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 308 | 47 UMa | Distance (ly) | 45.0 | 45.30 +/- 0.06 | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 332 | Gaia DR3 5486916932205092352 (APM 89) | Host mass (M-sun) | 0.409 | 0.409 is the pair's total (Vrijmoet et al. 2026); Multi-stars gives each star 0.2045 | [source](https://arxiv.org/abs/2601.18905) |
| differs | low | 312 | HD 155555 | Host mass (M-sun) | 2.234 | as printed in Gratton et al. 2024; stars A and B are 1.054 and 0.986 (Dunstone et al. 2008), total 2.04 | [source](https://arxiv.org/abs/0803.0837) |
| differs | low | 91 | HD 96700 | Stars in system | 1.0 | CD-27 7881, 174,000 AU (very wide, bound state doubtful) (Gonzalez-Payo et al. 2024, table B4) | [source](https://arxiv.org/abs/2407.20138) |
| differs | low | 224 | GJ 523 | Host mass (M-sun) | 0.781 | 0.786 +/- 0.032 in version 2 of the paper (14 Dec 2026) | [source](https://arxiv.org/abs/2603.24682) |
| differs | low | 224 | GJ 523 | Age (Gyr) | 0.169 | 0.219 (+0.082, -0.080) in version 2 of the paper (14 Dec 2026) | [source](https://arxiv.org/abs/2603.24682) |
| differs | low | 224 | GJ 523 | Host luminosity (L-sun) | 0.209 | 0.211 +/- 0.011 in version 2 of the paper (14 Dec 2026) | [source](https://arxiv.org/abs/2603.24682) |
| differs | low | 500 | LP 627-13 | Metallicity [Fe/H] | -1.695 | the number is in Gaia DR4 gspspec; no second source found | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 521 | G 176-59 | Metallicity [Fe/H] | -1.323 | the number is in Gaia DR4 gspspec; no second source found | [source](https://gea.esac.esa.int/archive/) |
| differs | low | 9 | ups And | Host mass (M-sun) | 1.27 | published values: 1.28 (Casagrande et al. 2011, A&A 530, A138), 1.25727 (Gaia DR3 supplementary parameters mass), 1.25656 (Gaia DR3 FLAME), 1.29 (Santos et al. 2003) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/ups%20And) |
| differs | low | 9 | ups And | Host luminosity (L-sun) | 3.568851034 | published values: 3.63915 (Turnbull 2015), 3.6397 (Gaia DR2 lum_val), 3.63974 (Gaia DR2), 3.65 (XHIP, Anderson & Francis 2012 (V/137D)) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/ups%20And) |
| differs | low | 48 | tau Boo | Host mass (M-sun) | 1.39 | published values: 1.403 (Rosenthal et al. 2021, ApJS 255, 8), 1.40322 (Rosenthal et al. 2021), 1.35 (Butler et al. 2006), 1.341 (Takeda et al. 2007) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/tau%20Boo) |
| differs | low | 48 | tau Boo | Host luminosity (L-sun) | 3.045929449 | published values: 3.12087 (Gaia DR4 ap_xp FLAME), 3.17973 (Gaia DR3 supplementary parameters lum_), 3.18351 (Gaia DR3 FLAME), 3.20241 (TIC v8.2 72506701) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/tau%20Boo) |
| differs | low | 54 | alf Cen A | Age (Gyr) | 7.5 | published values: 7.84 (Takeda et al. 2007) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/alf%20Cen%20A) |
| differs | low | 76 | HN Peg | Host luminosity (L-sun) | 1.09 | published values: 1.12889 (Gaia DR4 ap_xp FLAME), 1.13 (Hardegree-Ullman et al. 2023, AJ 165, ), 1.13553 (TIC v8.2 301880196), 1.14879 (Gaia DR2) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HN%20Peg) |
| differs | low | 81 | HIP 57274 | Metallicity [Fe/H] | 0.06 | published values: 0.06731 (Gaia DR4 ap_rvs mh_gspspec_ann), 0.05 (Houdebine et al. 2019, AJ 158, 56), 0.04669 (Gaia DR4 ap_rvs mh_gspspec_calib), 0.08 (Gaia DR3 supplementary parameters mh_g) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HIP%2057274) |
| differs | low | 91 | HD 96700 | Host luminosity (L-sun) | 1.45 | published values: 1.47911 (Turnbull 2015), 1.414 (Sousa et al. 2008), 1.38038 (Brewer et al. 2016, ApJS 225, 32), 1.38 (Unger et al. 2021) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2096700) |
| differs | low | 100 | HD 75289 | Host mass (M-sun) | 1.05 | published values: 1.10017 (Gaia DR3 supplementary parameters mass), 1.10249 (Gaia DR3 FLAME), 1.12 (TIC v8.2 181741837), 1.15 (Butler et al. 2001) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2075289) |
| differs | low | 103 | HD 63433 | Metallicity [Fe/H] | -0.04 | published values: -0.0567 (Gaia DR4 ap_xp GSP-Phot), -0.06 (PASTEL, Soubiran et al. 2016 (B/pastel), -0.02 (PASTEL, Soubiran et al. 2016 (B/pastel), -0.01 (PASTEL, Soubiran et al. 2016 (B/pastel) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2063433) |
| differs | low | 107 | HD 48948 | Host luminosity (L-sun) | 0.156 | published values: 0.16 (Hardegree-Ullman et al. 2023, AJ 165, ), 0.16261 (TIC v8.2 88228576), 0.16294 (Gaia DR2 lum_val), 0.16437 (Gaia DR3 supplementary parameters lum_) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2048948) |
| differs | low | 115 | HD 39091 | Age (Gyr) | 3.61 | published values: 3.92 (Damasso et al. 2020), 4.00363 (Gaia DR4 ap_rvs age_flame_spec), 4.02332 (Gaia DR4 ap_xp FLAME), 3.1 (Casagrande et al. 2011, A&A 530, A138) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%2039091) |
| differs | low | 126 | HD 219134 | Age (Gyr) | 11.49 | published values: 11 (Gillon et al. 2017), 12.46 (Takeda et al. 2007), 12.9 (Open Exoplanet Catalogue), 8.92 (B&eacute;trisey et al. 2026) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20219134) |
| differs | low | 154 | HD 168009 | Host luminosity (L-sun) | 1.43 | published values: 1.42051 (Gaia DR2 lum_val), 1.41196 (TIC v8.2 416117806), 1.41195 (TICv8), 1.40929 (Turnbull 2015) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20168009) |
| differs | low | 169 | HD 142 | Host luminosity (L-sun) | 2.809369634 | published values: 2.85707 (Gaia DR4 ap_rvs lum_flame_spec), 2.85777 (Gaia DR4 ap_rvs lum_flame_model_spec), 2.87262 (Gaia DR4 ap_xp FLAME), 2.88501 (Gaia DR3 supplementary parameters lum_) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20142) |
| differs | low | 170 | HD 141004 | Host luminosity (L-sun) | 1.98 | published values: 2.0035 (TICv8), 2.00352 (TIC v8.2 296740796), 2.02217 (Gaia DR4 ap_xp FLAME), 2.03944 (Gaia DR4 ap_rvs lum_flame_model_spec) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20141004) |
| differs | low | 190 | HD 101930 | Host luminosity (L-sun) | 0.43 | published values: 0.4102 (Ghezzi et al. 2010), 0.45024 (Gaia DR3 supplementary parameters lum_), 0.459 (Hardegree-Ullman et al. 2023, AJ 165, ), 0.46026 (Turnbull 2015) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20101930) |
| differs | low | 210 | GJ 832 | Host luminosity (L-sun) | 0.0276 | published values: 0.02787 (Gaia DR3 supplementary parameters lum_), 0.026 (Wittenmyer et al. 2014), 0.02975 (Gaia DR3 FLAME), 0.0299 (Hardegree-Ullman et al. 2023, AJ 165, ) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%20832) |
| differs | low | 217 | GJ 676 A | Host luminosity (L-sun) | 0.08892 | published values: 0.09 (XHIP, Anderson & Francis 2012 (V/137D)), 0.0904 (Hardegree-Ullman et al. 2023, AJ 165, ), 0.09067 (Gaia DR2 lum_val), 0.09068 (Gaia DR2) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%20676%20A) |
| differs | low | 273 | GJ 1289 | Host luminosity (L-sun) | 0.0054 | published values: 0.0055 (TIC v8.2 352593978), 0.00554 (Schweitzer et al. 2019, A&A 625, A68), 0.005 (Hardegree-Ullman et al. 2023, AJ 165, ) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%201289) |
| differs | low | 299 | AU Mic | Metallicity [Fe/H] | 0.09 | published values: 0.1 (Houdebine et al. 2019, AJ 158, 56), 0.11 (SIMBAD mesFe_h 2026AJ....172..121T), 0.12 (Donati et al. 2023), 0.01 (Mallorqu&iacute;n et al. 2024) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/AU%20Mic) |
| differs | low | 318 | HD 147513 | Host mass (M-sun) | 0.92 | published values: 0.97142 (Gaia DR3 FLAME), 0.982 (Hardegree-Ullman et al. 2023, AJ 165, ), 0.9975 (Gaia DR4 ap_xp GSP-Phot), 1.0262 (Gaia DR4 ap_xp FLAME) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/HD%20147513) |
| differs | low | 434 | GJ 4053 | Metallicity [Fe/H] | -0.026 | published values: -0.01 (SIMBAD mesFe_h 2019A&A...627A.161P), -0.08 (Houdebine et al. 2019, AJ 158, 56), -0.12 (SIMBAD mesFe_h 2012ApJ...748...93R), 0.08 (SIMBAD mesFe_h 2015ApJS..220...16T) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%204053) |
| differs | low | 508 | G 8-52 | Age (Gyr) | 12.3 | published values: 12.7742 (Gaia DR4 ap_xp FLAME), 1.90393 (Gaia DR4 ap_rvs age_flame_spec) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/G%208-52) |
| differs | low | 510 | LSPM J1703+2433 | Metallicity [Fe/H] | -0.102 | published values: -0.2994 (Gaia DR4 ap_rvs mh_flame_model_spec), -0.40846 (Gaia DR4 ap_rvs mh_gspspec_calib), -0.49209 (Gaia DR4 ap_rvs mh_gspspec_ann), 0.2959 (Gaia DR4 ap_xp GSP-Phot) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/LSPM%20J1703%2B2433) |
| differs | low | 513 | UCAC4 670-055878 | Metallicity [Fe/H] | 0.076 | published values: -0.09497 (Gaia DR4 ap_rvs mh_gspspec_calib), -0.25269 (Gaia DR4 ap_rvs mh_gspspec), -0.2774 (Gaia DR4 ap_xp GSP-Phot), -0.3072 (Gaia DR3 GSP-Phot) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/UCAC4%20670-055878) |
| differs | low |  | Gl 410 (K, SIMBAD M1.0Ve); HIP 12961 (M0 V, SIMBAD K5V); HD 158259 (G0, SIMBAD G5VmF9); HD 238090 (M0.0 V, SIMBAD K5V);… | Stellar Class | see object | SIMBAD types more than two subclasses away | [source](https://simbad.harvard.edu/) |

## Unconfirmed within 100 ly

6 wrong, 2 bad_citation, 2 unsourced, 10 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | high | 193 | GJ 4274 (Gaia DR4 candidate) | Planet (existence), period, mass, axis | P 5152 d, 0.77 M-Jup, 3.28 au, "robust solution" | not in the current Table A.8 | [source](https://arxiv.org/abs/2612.03619) |
| wrong | high | 258 | GJ 518 (Gaia DR4 candidate) | Planet (existence), period, mass, axis | P 7737 d, 1 M-Jup, 6.1 au, "long-period, partially constrained" | not in the current Table A.8 | [source](https://arxiv.org/abs/2612.03619) |
| wrong | medium | 140 | G 217-18 candidate P=0.674d | Semi-major axis (au) | 0.0043 | 0.0043 is the submitter's number, but Kepler's third law with P 0.674146 d and the host's 0.246 M-sun gives 0.0094 | [source](https://exofop.ipac.caltech.edu/tess/target.php?id=272230783) |
| wrong | medium | 53 source; about 85 rows from 71 to 167 | group: about 85 objects | Mass (M-earth), hover note | "Published as 0.029 M-Jup (Msini); stored in M-earth as 0.029 x 317.828 (Planets C543)." | true of HD 23439 A b only |  |
| wrong | low | 247, 266 | LSPM J1703+2433, PM J05434-3041 (Gaia DR4 candidates) | Orbit data source / flags | "MEASURED" quotes P 1802.4 d, e 0.081 and P 39.97 d, e 0.59 | the candidate is the second orbit: 593.694 d, e 0.4134; 1564.675 d, e 0.1485 | [source](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=SELECT+*+FROM+gaiadr4.nss_multiple_orbits+WHERE+source_id=4572466438664619264) |
| wrong | low | GJ 1177 B b, GJ 3325 b, GJ 553.1 b, GJ 784 b, GJ 821 b | group of 5 | Orbit data source / flags | instruments HARPS; HARPS+UVES; UVES+HIRES; HARPS+UVES; PFS/HARPS/HIRES | 18 PFS; 9 HARPS + 21 HIRES; 9 HARPS + 26 HIRES; 39 HARPS + 33 PFS; 106 UVES + 11 HARPS + 31 HIRES | [source](https://arxiv.org/abs/1906.04644) |
| bad_citation | medium | 113 | GJ 65 b | Source / discovery reference | A&A 695, L9 | A&A 685, L9 | [source](https://doi.org/10.1051/0004-6361/202449547) |
| bad_citation | medium | 15, 126, 127, 128 | TOI-4353.01, TOI-6284 P=5.24d and P=7.35d, TOI-4353 P=2.93d | Orbit data source / flags | Zenodo doi:10.5281/zenodo.25040999 | does not resolve | [source](https://arxiv.org/abs/2607.23781) |
| unsourced | medium | 162, 177 | HD 140901 b, GJ 9404 b | Radius (R-earth) | 3.923115; 3.474759 | both known from radial velocities only, so no radius is measured; NASA shows a mass-radius estimate (4.07; 3.48) | [source](https://exoplanetarchive.ipac.caltech.edu/overview/GJ%209404%20b) |
| unsourced | medium | 157-167, 177 | GJ 433 c, GJ 180 c, DE CVn b, alf Tau b, BD-06 1339 b, HD 140901 b, HD 1461 c, HD 147513 b, 61 Vir d, RR Cae b, GJ 160.… | Source / discovery reference | blank | each has a discovery paper in the NASA archive | [source](https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name,disc_refname+from+pscomppars&format=csv) |
| differs | low | 145 | SCR J1124-3900 candidate P=8.124d | Semi-major axis (au) | 0.0585 | submitter's 0.0585; Kepler III with 0.244 M-sun gives about 0.049 | [source](https://exofop.ipac.caltech.edu/tess/target.php?id=152366332) |
| differs | low | 259, 261 | AP Col, UPM J0815-2344 (Gaia DR4 candidates) | Semi-major axis (au) | blank; flags say "at ? au" | 3.2 +/- 2.2 and about 5.3 | [source](https://arxiv.org/abs/2612.03619) |
| differs | low | 185 | 2MASS J04201642+3825492 (Gaia DR4 candidate) | Distance (ly) | 95.71 | 98.13 from the DR4 parallax | [source](https://gea.esac.esa.int/tap-server/tap/sync) |
| differs | low | 201 | BD+45 2247 B (Gaia DR4 candidate) | Distance (ly) | 38.18 | 38.57 from the DR4 parallax | [source](https://gea.esac.esa.int/tap-server/tap/sync) |
| differs | low | 233 | 2MASS J06595849+1717162 (Gaia DR4 candidate) | Distance (ly) | 81.85 | 78.33 from the DR4 parallax | [source](https://gea.esac.esa.int/tap-server/tap/sync) |
| differs | low | 247 | LSPM J1703+2433 (Gaia DR4 candidate) | Distance (ly) | 92.21 | 93.80 from the DR4 parallax | [source](https://gea.esac.esa.int/tap-server/tap/sync) |
| differs | low | 251 | 2MASS J05220819+3534089 (Gaia DR4 candidate) | Distance (ly) | 97.49 | 96.48 from the DR4 parallax | [source](https://gea.esac.esa.int/tap-server/tap/sync) |
| differs | low | 268 | G 120-37 (Gaia DR4 candidate) | Distance (ly) | 80.95 | 82.19 from the DR4 parallax | [source](https://gea.esac.esa.int/tap-server/tap/sync) |
| differs | low | 23 | Proxima Cen c | Distance (ly) | 4.344 | 4.246 from Proxima's own parallax (Gaia DR3) | [source](https://gea.esac.esa.int/tap-server/tap/sync) |
| differs | low | several | DE CVn b, CD-45 543 B, Gaia-ASOI-003 (Rejected), GJ 229 and Kapteyn rows (Rejected) | Host luminosity (L-sun) | 0.0172; 0.05293; 1.446; 0.043; 0.01212 | 0.000683; 0.04524; 1.36; 0.028; 0.01611 on the Systems and Multi-stars tabs |  |

## Vehicle & Redox Requirements

1 unsourced, 1 differs, 1 not_checked

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsourced | low | 30-37 | Acceptor panel | E0' (V) | O2 +0.82, fumarate +0.03, NO3 +0.42, SO4 -0.22, CO2 -0.24, S0 -0.27; no source | O2 and fumarate confirmed; the others not seen in an opened table | [source](https://en.wikipedia.org/wiki/Table_of_standard_reduction_potentials_for_half-reactions_important_in_biochemistry) |
| differs | low | 15 | Fe-S clusters / FeS minerals | Physical Driving Force | about -0.5 to +0.3 V | -0.6 to +0.46 V | [source](https://en.wikipedia.org/wiki/Iron%E2%80%93sulfur_protein) |
| not_checked | medium |  | GTP / UTP / CTP / ITP; Inorganic pyrophosphate (PPi); Creatine phosphate; Thioesters (R-CO-S-R'); Acetyl-CoA; NADH / NA… | Source | no citation | No source on file and none found or opened here |  |

## Voyager Pulsar Map

1 wrong

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | medium | 2 | PSR J1731-4744 | Notes | 'MODEL DISTANCE: from the dispersion measure through the YMW16 electron-density model, not measured.' | 0.7 kpc is the upper limit for the supernova remnant RCW 114 (0.4 to 0.7 kpc, Shternin et al. 2019); the YMW16 model gives 5.519 kpc | [source](https://www.atnf.csiro.au/research/pulsar/psrcat/proc_form.php?version=2.9.0&pulsar_names=J1731-4744&ephemeris=long&submit_ephemeris=Get+Ephemeris&state=query) |

## Wikipedia sources

3 differs, 1 inferred, 1 not_checked

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| differs | medium | 252 | del Leo | Stars in system | 1 | Wikipedia's short description calls it a binary star system | [source](https://en.wikipedia.org/wiki/Delta_Leonis) |
| differs | low | 52, 80, 114, 138, 147, 253 | alf Eri, eps CMa, alf UMa, gam Gem, alf Pav, del Leo | System stars (spectral type) | B6 Vpe, B1.5 II, G9 III, A1.5 IV, B2 IV, A5 IV(n) | Wikipedia: B3 Vpe, B2 II, K0 III, A1 IV, B3 V, A4 V | [source](https://en.wikipedia.org/wiki/Alpha_Pavonis) |
| differs | low | 50, 102, 211 | alf CMi, gam2 Vel, eps Boo | Nicknames | Algomeysa; Spectral Gem of the Southern Skies; 36 Bootis | Algomeiza/Algomeyza; "Spectral Gem of Southern Skies"; 36 Bootis absent | [source](https://en.wikipedia.org/wiki/Procyon) |
| inferred | medium | several | bet Car, alf Per, del CMa, bet CMa, bet UMa, eps Peg, bet Peg, eta CMa, alf Cep, alf Peg, alf Cet, alf Lep | Stars in system | 1 | The articles say nothing about a companion | [source](https://en.wikipedia.org/wiki/Beta_Canis_Majoris) |
| not_checked | high | 33-271 | About 238 entries of late November 2026 | SOURCE URL | blank; "the research agent could not reach the cited paper" | Values match Wikipedia; the cited papers were read neither then nor now | [source](https://en.wikipedia.org/wiki/Sirius) |

## builtin:55-cancri

6 wrong, 1 bad_citation, 2 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | high |  | 55 Cancri e | mean_anomaly_at_epoch | 258.046 | 4.76 | [source](https://doi.org/10.1051/0004-6361/201833154) |
| wrong | high |  | 55 Cancri b | mean_anomaly_at_epoch | 28.063 | 242.83 | [source](https://doi.org/10.1051/0004-6361/201833154) |
| wrong | high |  | 55 Cancri c | mean_anomaly_at_epoch | 65.062 | 120.51 | [source](https://doi.org/10.1051/0004-6361/201833154) |
| wrong | high |  | 55 Cancri f | mean_anomaly_at_epoch | 339.244 | 121.98 | [source](https://doi.org/10.1051/0004-6361/201833154) |
| wrong | medium |  | 55 Cancri d | mean_anomaly_at_epoch | 193.153 | 182.32 | [source](https://doi.org/10.1051/0004-6361/201833154) |
| wrong | low |  | 55 Cancri A | distance_to_galactic_center_ly | 26673.0 | 26701.1 | [source](https://simbad.harvard.edu/simbad/sim-id?Ident=55+Cnc) |
| bad_citation | medium |  | 55 Cancri B | source DOI (Mugrauer et al. 2006) | 10.1002/asna.200510539 | 10.1002/asna.200510528 | [source](https://doi.org/10.1002/asna.200510528) |
| differs | low |  | 55 Cancri e | radius_km | 12191 (1.91 R_Earth) | 1.875 +/- 0.029 R_Earth (11946 km) | [source](https://doi.org/10.1051/0004-6361/201833154) |
| differs | low |  | 55 Cancri B | mass_kg, radius_km | 3.977e29 (0.200 M_sun), 167000 (0.240 R_sun) | 0.26 +/- 0.02 M_sun, 0.274 +/- 0.066 R_sun | [source](https://arxiv.org/abs/2510.11523) |

## builtin:alpha-centauri

4 unsubstantiated, 1 wrong, 3 bad_citation, 6 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | low |  | Proxima Centauri b | mean_anomaly_at_epoch | 0 | conjunction times are published for b and d | [source](https://exoplanetarchive.ipac.caltech.edu/overview/Proxima%20Cen) |
| unsubstantiated | low |  | Proxima Centauri d | mean_anomaly_at_epoch | 45 | conjunction times are published for b and d | [source](https://exoplanetarchive.ipac.caltech.edu/overview/Proxima%20Cen) |
| unsubstantiated | low |  | Proxima Centauri c | mean_anomaly_at_epoch | 90 | conjunction times are published for b and d | [source](https://exoplanetarchive.ipac.caltech.edu/overview/Proxima%20Cen) |
| unsubstantiated | low |  | Proxima Centauri b, d, c | radius_km | 7160, 4500, 13000 | none measured | [source](https://exoplanetarchive.ipac.caltech.edu/overview/Proxima%20Cen) |
| wrong | high |  | Proxima Centauri b | period | 11.2186 d | 11.186 (Anglada-Escude 2016); 11.1868 (Faria 2022); 11.18465 (Suarez Mascareno 2025) | [source](https://doi.org/10.1051/0004-6361/202142337) |
| bad_citation | high |  | Alpha Centauri A, B | source DOI (Pourbaix et al. 2002) | 10.1051/0004-6361:20011605 | 10.1051/0004-6361:20020287 | [source](https://doi.org/10.1051/0004-6361:20020287) |
| bad_citation | high |  | Proxima Centauri | source DOI (Kervella et al. 2017) | 10.1051/0004-6361/201629201 | 10.1051/0004-6361/201629930 | [source](https://doi.org/10.1051/0004-6361/201629930) |
| bad_citation | medium |  | Proxima Centauri c | period, semi_major_axis, mass_kg | 1928 d, 1.489 AU, 4.18e25 (7.0 M_Earth) | 1900 +96/-82 d, 1.48 AU, 5.8 +/- 1.9 M_Earth | [source](https://doi.org/10.1126/sciadv.aax7467) |
| differs | low |  | Alpha Centauri A | mass_kg, radius_km | 2.187e30 (1.100), 852800 (1.226 R_sun) | 1.105 M_sun (Pourbaix 2002); 1.0788, 1.2175 (Akeson 2021) | [source](https://arxiv.org/abs/2104.10086) |
| differs | low |  | Alpha Centauri B | mass_kg, radius_km | 1.804e30 (0.907), 601200 (0.864 R_sun) | 0.934 M_sun (Pourbaix 2002); 0.9092, 0.8591 (Akeson 2021) | [source](https://arxiv.org/abs/2104.10086) |
| differs | low |  | Alpha Centauri B | longitude_of_ascending_node | 204.87 | 204.85 | [source](https://doi.org/10.1051/0004-6361:20020287) |
| differs | low |  | Proxima Centauri b | mass_kg | 7.58e24 (1.27 M_Earth) | 1.07 +/- 0.06 (Faria 2022); 1.055 (2025) | [source](https://doi.org/10.1051/0004-6361/202142337) |
| differs | low |  | Proxima Centauri d | period, semi_major_axis | 5.15 d, 0.029 AU | 5.122 d, 0.02885 AU | [source](https://doi.org/10.1051/0004-6361/202142337) |
| differs | low |  | Alpha Centauri Ab | radius_km | 18000 (2.8 R_Earth) | 3.3 to 11 R_Earth | [source](https://doi.org/10.1038/s41467-021-21176-6) |

## builtin:castor

2 bad_citation

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| bad_citation | high |  | Castor Cc | source DOI (Wolf et al. 2018) | 10.1051/0004-6361/201833620 | 10.1051/0004-6361/201833708 | [source](https://doi.org/10.1051/0004-6361/201833708) |
| bad_citation | medium |  | Castor Cab | source DOI (Matvienko, Kiyaeva & Orlov 2015) | 10.1134/S1063773715010041 | 10.1134/S1063773715020048 | [source](https://doi.org/10.1134/s1063773715020048) |

## builtin:proxima-centauri

4 unsubstantiated, 1 wrong, 2 bad_citation, 2 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | low |  | Proxima Centauri b | mean_anomaly_at_epoch | 0 | conjunction times are published for b and d | [source](https://exoplanetarchive.ipac.caltech.edu/overview/Proxima%20Cen) |
| unsubstantiated | low |  | Proxima Centauri d | mean_anomaly_at_epoch | 45 | conjunction times are published for b and d | [source](https://exoplanetarchive.ipac.caltech.edu/overview/Proxima%20Cen) |
| unsubstantiated | low |  | Proxima Centauri c | mean_anomaly_at_epoch | 90 | conjunction times are published for b and d | [source](https://exoplanetarchive.ipac.caltech.edu/overview/Proxima%20Cen) |
| unsubstantiated | low |  | Proxima Centauri b, d, c | radius_km | 7160, 4500, 13000 | none measured | [source](https://exoplanetarchive.ipac.caltech.edu/overview/Proxima%20Cen) |
| wrong | high |  | Proxima Centauri b | period | 11.2186 d | 11.186 (Anglada-Escude 2016); 11.1868 (Faria 2022); 11.18465 (Suarez Mascareno 2025) | [source](https://doi.org/10.1051/0004-6361/202142337) |
| bad_citation | high |  | Proxima Centauri | source DOI (Kervella et al. 2017) | 10.1051/0004-6361/201629201 | 10.1051/0004-6361/201629930 | [source](https://doi.org/10.1051/0004-6361/201629930) |
| bad_citation | medium |  | Proxima Centauri c | period, semi_major_axis, mass_kg | 1928 d, 1.489 AU, 4.18e25 (7.0 M_Earth) | 1900 +96/-82 d, 1.48 AU, 5.8 +/- 1.9 M_Earth | [source](https://doi.org/10.1126/sciadv.aax7467) |
| differs | low |  | Proxima Centauri b | mass_kg | 7.58e24 (1.27 M_Earth) | 1.07 +/- 0.06 (Faria 2022); 1.055 (2025) | [source](https://doi.org/10.1051/0004-6361/202142337) |
| differs | low |  | Proxima Centauri d | period, semi_major_axis | 5.15 d, 0.029 AU | 5.122 d, 0.02885 AU | [source](https://doi.org/10.1051/0004-6361/202142337) |

## builtin:solar

11 wrong, 3 bad_citation, 1 unsourced, 5 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| wrong | high |  | Earth | mean_anomaly_at_epoch | 100.464 | 357.53 (J2000) | [source](https://ssd.jpl.nasa.gov/planets/approx_pos.html) |
| wrong | high |  | Titan | orbital plane (inclination, node) | 0.306 / 28.06 used as if from the ecliptic | 27.72 deg to the ecliptic | [source](https://ssd.jpl.nasa.gov/sats/elem/) |
| wrong | medium |  | Moon | mean_anomaly_at_epoch | 115.36 | 135.27 | [source](https://ssd.jpl.nasa.gov/sats/elem/) |
| wrong | medium |  | Moon | axial_tilt_deg note | 6.68, noted "relative to ecliptic" | 6.68 is the obliquity to the Moon's ORBIT | [source](https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html) |
| wrong | medium |  | Triton | orbital plane (inclination, node) | 156.865 / 177.43 used as if from the ecliptic | 130.26 deg to the ecliptic | [source](https://ssd.jpl.nasa.gov/sats/elem/) |
| wrong | low |  | Triton | argument_of_periapsis + mean anomaly | 0.0 + 352.26 | 66.14 + 352.26 (the older JPL table) | [source](https://ssd.jpl.nasa.gov/sats/elem/) |
| wrong | low |  | Io | orbital plane (inclination, node) | element to the Laplace plane used as if from the ecliptic | 2.213 deg to the ecliptic | [source](https://ssd.jpl.nasa.gov/sats/elem/) |
| wrong | low |  | Europa | orbital plane (inclination, node) | element to the Laplace plane used as if from the ecliptic | 1.791 deg to the ecliptic | [source](https://ssd.jpl.nasa.gov/sats/elem/) |
| wrong | low |  | Ganymede | orbital plane (inclination, node) | element to the Laplace plane used as if from the ecliptic | 2.214 deg to the ecliptic | [source](https://ssd.jpl.nasa.gov/sats/elem/) |
| wrong | low |  | Callisto | orbital plane (inclination, node) | element to the Laplace plane used as if from the ecliptic | 2.017 deg to the ecliptic | [source](https://ssd.jpl.nasa.gov/sats/elem/) |
| wrong | low |  | Ganymede | axial_tilt_deg | 0.33 "estimated" | 0 to 0.067 | [source](https://arxiv.org/abs/1205.3628) |
| bad_citation | medium |  | Titan | source URL | NASA Titan Fact Sheet, .../titanfact.html | HTTP 404 | [source](https://nssdc.gsfc.nasa.gov/planetary/factsheet/galileanfact_table.html) |
| bad_citation | medium |  | Triton | source URL | NASA Triton Fact Sheet, .../tritonfact.html | HTTP 404 | [source](https://nssdc.gsfc.nasa.gov/planetary/factsheet/galileanfact_table.html) |
| bad_citation | medium |  | Planet Nine | mass_kg and mass_note | 4.5e25 kg (7.5 Earth masses), noted "predicted (Batygin & Brown 2016)" | 10 Earth masses (5.97e25 kg) | [source](https://doi.org/10.3847/0004-6256/151/2/22) |
| unsourced | low |  | Callisto, Titan | axial_tilt_deg | 0.19, 0.33 "estimated" | 0.046-0.244; about 0.3 to 0.32 | [source](https://arxiv.org/abs/1104.2741) |
| differs | low |  | Pluto | axial_tilt_deg | 122.53 | 119.51 | [source](https://nssdc.gsfc.nasa.gov/planetary/factsheet/plutofact.html) |
| differs | low |  | Planet Nine | eccentricity, inclination | 0.60, 30 deg | 0.2-0.5, 15-25 deg | [source](https://doi.org/10.1016/j.physrep.2019.01.009) |
| differs | low |  | Eris | mean_anomaly_at_epoch | 198.177 labelled J2000 | 194.29 at J2000 | [source](https://ssd.jpl.nasa.gov/horizons/) |
| differs | low |  | Io | axial_tilt_deg | 0.05 "estimated" | 0.0015 to 0.0027 | [source](https://arxiv.org/abs/1205.3628) |
| differs | low |  | Europa | axial_tilt_deg | 0.10 "estimated" | 0.033 to 0.055 | [source](https://arxiv.org/abs/1205.3628) |

## builtin:trappist-1

2 unsubstantiated, 4 wrong, 1 bad_citation, 12 differs

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| unsubstantiated | medium |  | TRAPPIST-1b to h | mean_anomaly_at_epoch | 0.0 for all seven at J2000 | transit times are published | [source](https://doi.org/10.3847/PSJ/abd022) |
| unsubstantiated | low |  | TRAPPIST-1d to h | argument_of_periapsis | 180.0 for five planets | -8.73, 108.37, 368.81, 191.34, 338.92 | [source](https://arxiv.org/abs/1802.01377) |
| wrong | medium |  | TRAPPIST-1c | radius_km | 7620 | 6989 (1.097) R_Earth | [source](https://doi.org/10.3847/PSJ/abd022) |
| wrong | medium |  | TRAPPIST-1d | radius_km | 5350 | 5020 (0.788) R_Earth | [source](https://doi.org/10.3847/PSJ/abd022) |
| wrong | medium |  | TRAPPIST-1g | radius_km | 7660 | 7193 (1.129) R_Earth | [source](https://doi.org/10.3847/PSJ/abd022) |
| wrong | medium |  | TRAPPIST-1h | radius_km | 5680 | 4810 (0.755) R_Earth | [source](https://doi.org/10.3847/PSJ/abd022) |
| bad_citation | medium |  | TRAPPIST-1b to h | eccentricity; argument_of_periapsis of b, c | 0.00622, 0.00654, 0.00837 ... w 336.86, 282.41 | Grimm et al. 2018, Table 3 | [source](https://arxiv.org/abs/1802.01377) |
| differs | low |  | TRAPPIST-1b | radius_km | 7200 | 7110 (1.116) R_Earth | [source](https://doi.org/10.3847/PSJ/abd022) |
| differs | low |  | TRAPPIST-1e | radius_km | 5790 | 5861 (0.920) R_Earth | [source](https://doi.org/10.3847/PSJ/abd022) |
| differs | low |  | TRAPPIST-1f | radius_km | 6710 | 6658 (1.045) R_Earth | [source](https://doi.org/10.3847/PSJ/abd022) |
| differs | low |  | TRAPPIST-1 | mass_kg | 1.687e29 (0.0848 M_sun) | 0.0898 +/- 0.0023 M_sun (1.786e29) | [source](https://doi.org/10.3847/PSJ/abd022) |
| differs | low |  | TRAPPIST-1 | radius_km, teff_k, luminosity | 84550 km (0.1215), 2516 K, 5.286e-4 | 0.1192 R_sun (82930 km), 2566 K, 5.53e-4 | [source](https://doi.org/10.3847/PSJ/abd022) |
| differs | low |  | TRAPPIST-1b | period | 1.51088 | 1.510826 | [source](https://doi.org/10.3847/PSJ/abd022) |
| differs | low |  | TRAPPIST-1c | period | 2.42179 | 2.421937 | [source](https://doi.org/10.3847/PSJ/abd022) |
| differs | low |  | TRAPPIST-1d | period | 4.04982 | 4.049219 | [source](https://doi.org/10.3847/PSJ/abd022) |
| differs | low |  | TRAPPIST-1e | period | 6.09957 | 6.101013 | [source](https://doi.org/10.3847/PSJ/abd022) |
| differs | low |  | TRAPPIST-1f | period | 9.20669 | 9.207540 | [source](https://doi.org/10.3847/PSJ/abd022) |
| differs | low |  | TRAPPIST-1g | period | 12.35294 | 12.352446 | [source](https://doi.org/10.3847/PSJ/abd022) |
| differs | low |  | TRAPPIST-1h | period | 18.76730 | 18.772866 | [source](https://doi.org/10.3847/PSJ/abd022) |

## mechanics constants

1 bad_citation, 1 unsourced, 3 differs, 1 inferred, 2 not_checked

| Verdict | Severity | Row | Object | Column | On file | Source says | Link |
|---|---|---|---|---|---|---|---|
| bad_citation | low |  | OBLIQUITY_J2000_DEG (orientation.py) | Comment | 23.4392911, "IAU 2006" | 84381.448 arcsec = 23.4392911 is the IAU 1976 value | [source](https://ssd.jpl.nasa.gov/astro_par.html) |
| unsourced | low |  | GALACTIC_CENTRE_DISTANCE_LY (orientation.py) | Constant | 26670 ly (8.177 kpc), no citation | GRAVITY 2019: 8178 pc | [source](https://arxiv.org/abs/1904.05721) |
| differs | medium |  | Star-colour factor (stellar_colour.py) | KOPPARAPU_2013_RUNAWAY | 1.0512, 1.3242e-4, 1.5418e-8, -7.9895e-12, -1.8328e-15 (original Table 3) | Publisher's erratum: 1.0385, 1.2456e-4, 1.4612e-8, -7.6345e-12, -1.7511e-15 | [source](https://doi.org/10.1088/0004-637X/770/1/82) |
| differs | low |  | Star-colour factor (stellar_colour.py) | Docstring | Proxima (2980 K) f = 1.217 | 1.2154 with the code's own coefficients; 1.2005 with the erratum | [source](https://doi.org/10.1088/0004-637X/770/1/82) |
| differs | low |  | M_SUN_KG (units.py) | Constant | 1.98892e30 | 1.98841e30 (JPL GM_sun over CODATA 2018 G, the G in this file) | [source](https://ssd.jpl.nasa.gov/astro_par.html) |
| inferred | medium |  | Star-colour factor (stellar_colour.py) | Assumption | A water-atmosphere runaway-greenhouse flux ratio scales the band of every solvent | Kopparapu et al. model H2O and CO2 atmospheres with surface water only | [source](https://arxiv.org/abs/1301.6674) |
| not_checked | medium |  | HOST_CONCENTRATION | Source | no citation | No source on file and none found or opened here |  |
| not_checked | low |  | HOST_CONCENTRATION, MW_BULGE_SCALE_KPC, disc 3.0/0.28 kpc (galactic_orbits.py) | Constants | 10; 0.5 kpc; Bovy 2015 | Bovy 2015 read as an abstract only; the other two name no source | [source](https://arxiv.org/abs/1412.3451) |
