# The black hole sheet, checked (4 Dec 2026)

What was checked in the owner's sheet (`Nearest_Black_Holes.xlsx`: 100 confirmed black holes, and
the 100 nearest including candidates), against what, and what came of it. `build.py` rebuilds the
two tabs from the sheet, `research/*.json` and the changes it lists in `CHANGES`.

## Sources read

| Source | Used for | Kept as |
|---|---|---|
| BlackCAT, all 73 entries (astro.puc.cl/BlackCAT) | the 20 X-ray binaries: mass, distance, period, donor, position | `research/blackcat.json` |
| Graham 2026, arXiv:2604.24084, Tables 1 to 3 (137 galaxies) | 39 nuclei: distance, log M, morphology | `research/graham.json` |
| van den Bosch 2016, VizieR J/ApJ/831/134 (CfA mirror) | 6 nuclei; the method and position of the others; what is left out | `research/vdb.json` |
| Mueller-Horn et al., Zenodo record 19181131, both catalogues | the 92 survey candidates, every column | not kept (18 MB); the comparison is reproducible from the record |
| Gaia DR3 archive | the five likely-spurious sources | in `build.py` (`POSITIONS`) |
| SIMBAD through the CfA Sesame resolver | positions the sheet leaves blank | `research/sesame_positions.json` |
| The single papers each remaining row cites | 22 claims about stellar-mass rows, 34 about extragalactic rows | `research/check_galactic.json`, `research/check_extragalactic.json` |

CDS in Strasbourg (SIMBAD, VizieR) was down that evening, so both were read through the CfA
mirrors. Publisher pages that refuse automated readers (OUP, A&A) were read as their arXiv versions.
Not opened: Soto et al. 2007 (OGLE-00-BUL-43), Orosz et al. 2007 (M33 X-7's older mass),
MNRAS 530, 3240 (NGC 3593's second source), and the BHCAT page behind the Gaia BH rows.

## What passed

- **Every cited address answers** and is the work the row needs, apart from the one below.
- **The 20 X-ray binaries are BlackCAT's 20 dynamically confirmed black holes**, no more and no
  fewer, and every mass, period, donor type and inclination is BlackCAT's value.
- **The 39 Graham 2026 rows** match its tables in distance, log M, its error and morphology. The
  sheet's method column agrees with van den Bosch's where both have the galaxy.
- **The 6 van den Bosch rows and the 11 Annuar et al. 2025 rows** match those tables exactly.
- **The 92 survey candidates** match the Zenodo catalogue in mass, its errors, period, parallax,
  primary mass and position, and are exactly the catalogue's flagged, over-3-Msun rows nearer than
  the sheet's last one. All 92 are main-sequence; the nearest red-giant candidate is at 557.9 pc,
  just past the cut.
- **The five likely-spurious sources** match Nosirov et al. 2026 and the Gaia archive.
- Gaia BH1 to BH3, OGLE-2011-BLG-0462, Cygnus X-1, NGC 3201's two, oMEGACat BH-2, Sgr A*, VFTS 243,
  B023-G078, the Nguyen et al. nuclei, NGC 3593 and the three ultracompact dwarfs match their papers
  in mass.

## What changed on the tabs

- **M33 X-7's citation.** The sheet cited doi:10.1103/PhysRevLett.132.191403, which is "Constraints
  on Neutrino Natal Kicks from Black-Hole Binary VFTS 243". The numbers are Ramachandran et al. 2022
  (arXiv:2208.07773: 11.4 +3.3/-1.7 Msun, 3.45301 d, 840 kpc), now cited.
- **M59-UCD3's distance, 14.9 to 16.5 Mpc.** Ahn et al. 2018 derive the 4.2 million Msun at 16.5 Mpc;
  14.9 is the Greene, Strader & Ho review's table. The sheet's own rule keeps a mass with the
  distance it was derived at. The row moves from rank 84 to 97.
- **Citations added where the cited work only relays the number:** Orosz et al. 2014 for LMC X-3,
  Seth et al. 2014 for M60-UCD1, Goulding et al. 2010 for the eleven host-scaling masses,
  Nagarajan & El-Badry's arXiv address in place of ResearchGate.
- **Uncertainties filled into Mass detail** for LMC X-1, LMC X-3, VFTS 243, M33 X-7 and the three
  ultracompact dwarfs, from the papers.
- **Gaia BH1 is on the first tab only**, so the candidates tab holds 99 rows.
- **Positions filled** for the 38 confirmed rows and 6 candidates the sheet leaves blank.
- Nothing else differed from the sheet's own value until the rulings below. Ranks are recomputed.

## The owner's rulings (4 Dec 2026, after the check)

- **GX 339-4: 10 kpc.** The cited paper adopts 10 kpc (8 to 12) and only quotes Parker et al.
  2016's 8.4 +/- 0.9. The row moves from rank 26 to 28.
- **NGC 300 X-1: 2.0 Mpc**, the distance Binder et al. 2021 assume for the mass. The sheet's
  1.87 (+0.115/-0.108) Mpc is not in that paper and its origin was not found.
- **LMC X-3: period 1.700 d**, the cited table's 40.8 h. The sheet's 1.705 d was not found in a
  source opened.
- **GS 2000+25 and XTE J1859+226 stay as the sheet has them**, 2.0 and 6.3 kpc, each from a paper
  that relays it, against BlackCAT's 2.7 and 12.5. Checked reads DISTANCE IN QUESTION and Distance
  basis gives BlackCAT's value and where the row would rank with it.
- **The eleven active nuclei are marked CONFIRMED BY ACTIVITY ALONE** in Checked and Notes. Their
  masses come from a host scaling relation; Goulding et al. 2010 call NGC 5195's poorly determined
  and NGC 1792's a lower limit.
- **Ten nuclei added** (below). The tab keeps every row and ranks them all: 110 rows, the hundred
  nearest and the ten beyond them out to 16.5 Mpc.
- **The tab stays at 110 rows** (5 Dec 2026). It is not cut back to a hundred; the tab's name is
  left as it is.

## Added: ten nuclei the owner's sheet lacks

The list prefers Graham 2026, then takes van den Bosch 2016 for galaxies Graham lacks. By that
rule these are no farther than the sheet's hundredth row (16.5 Mpc) and were absent:

| Object | Distance | log M | From | Standing |
|---|---|---|---|---|
| NGC 4565 | 10.0 Mpc | 7.56 | Annuar et al. 2025, Table 1 (McKernan et al. 2010, not opened) | method not checked |
| NGC 4486B | 16.5 Mpc | 8.60 | van den Bosch 2016 (Saglia et al. 2016, stellar dynamics, not opened) | a dynamical measurement |
| NGC 7331, NGC 4203, NGC 5005, NGC 4143, NGC 4278, NGC 3992, NGC 3953, NGC 4698 | 12.2 to 16.4 Mpc | 7.33 to 8.27 | van den Bosch 2016 (Beifiori et al. 2012, gas, not opened) | marked ROUGH |

Each takes its distance and log M from the one table, its position from SIMBAD, and has no
`Owner's sheet rank`. NGC 4565 was called firmly measured when the check was first reported; that
was too strong, since the paper its mass comes from was never opened.

## Found and left as the sheet has it

- **Gaia BH1 at 477 pc** is Nagarajan & El-Badry's table; the discovery paper prints 480.
- **NGC 205** is a detection its own paper hedges: 6.8 (+95.6/-6.7) thousand Msun at 3 sigma.
- **M63** rests on a gas rotation curve (Blais-Ouellette et al. 2004).
- **One galaxy, three distances.** M59's two dwarfs are at 16.5 Mpc; Graham 2026 puts M59 at 17.6
  and Ahn et al. at 14.9. M31 is 0.75 Mpc for its nucleus and B023-G078 (whose paper uses 0.77),
  while M32 and NGC 205 beside it are 0.805 and 0.82.

## Disputed candidates (the owner's ruling, 5 Dec 2026)

A cluster with a published claim of a central black hole that is not confirmed goes on the
candidates tab as a `Disputed candidate`, if it is no farther than the farthest black hole on
either tab (16.5 Mpc). Mass and distance are the most recent published; the others are noted in
the row. Thirteen rows were written, all Intermediate mass; the owner then ruled NGC 6397 refuted
(below), so twelve are on the tab, ranked 100 to 111:

| Object | Distance | Mass on the tab (Msun) | The claim | Against it |
|---|---|---|---|---|
| M4 (NGC 6121) | 1.85 kpc | 800 ± 300 of dark mass | Vitral et al. 2023 | black hole or remnants, undecided; radio limit < 390 |
| ~~NGC 6397~~ (off the tab, refuted) | 2.48 kpc | 600 ± 200 | Kamann et al. 2016 | Vitral & Mamon 2021, Vitral et al. 2022: the dark mass is extended |
| 47 Tucanae | 4.52 kpc | 2,300 (+1,500 / −850) | Kızıltan et al. 2017 (Mann et al. 2020: 808 to 4,710, not opened) | Della Croce et al. 2024: < 578 at 3σ |
| Omega Centauri | 5.43 kpc | at least 8,200 | Häberle et al. 2024 | Bañares-Hernández et al. 2025: < 6,000 at 3σ, an "apparent tension" |
| M62 (NGC 6266) | 6.03 kpc | 2,000 ± 1,000 | Lützgendorf et al. 2013 | Baumgardt 2017; radio limit < 1,130 |
| NGC 6624 | 8.02 kpc | at least 950 | Wang & Xie 2022 (Perera et al. 2017: > 7,500) | Gieles et al. 2018; Baumgardt et al. 2019: < about 1,000 |
| NGC 6517 | 9.23 kpc | at least 9,000 | Xie et al. (arXiv:2311.11478) | its authors lean to remnants; none found, and no confirmation |
| M15 (NGC 7078) | 10.71 kpc | at least 100 | Huang et al. 2025 (Gerssen et al. 2002: 3,900) | den Brok et al. 2014: remnants; none found against Huang |
| NGC 5286 | 11.10 kpc | 1,500 ± 1,000 | Feldmeier et al. 2013, at 1 to 1.5σ | Baumgardt 2017: not significant |
| NGC 6388 | 11.17 kpc | 28,000 ± 4,000 | Lützgendorf et al. 2011, 2015 | Lanzoni et al. 2013: none, or no more than 2,000 |
| M79 (NGC 1904) | 13.08 kpc | 3,000 ± 1,000 | Lützgendorf et al. 2013 | Baumgardt 2017: no black hole |
| M54 (NGC 6715) | 26.28 kpc | about 9,400 | Ibata et al. 2009 | radial orbits fit as well; radio limit < 3,000 |
| G1 (Mayall II) in M31 | 0.780 Mpc | 18,000 ± 5,000 | Gebhardt, Rich & Ho 2002, 2005 | Baumgardt et al. 2003; Miller-Jones et al. 2012 |

- **Read**: `research/g1.json` and `research/globular_clusters.json` hold what each paper says, the
  address it was read at, and whether in full or as an abstract. Most of the cluster follow-ups
  were abstracts. Each arXiv number cited was checked against arXiv's own record
  (`research/arxiv_titles.json`). The search for later work was by arXiv and web search, not a
  full citation trawl.
- **Read in full since** (5 Dec 2026, `build.py revise-full-read`): the 21 cluster papers first
  read as abstracts, as arXiv PDFs, each statement checked against the line of the PDF text it
  came from. Every phrase quoted and every mass on the tab is its paper's; no value, status or
  rank changed. Ten Checked cells and two Notes were rewritten, and each row's Checked now says
  what the body adds. What the abstracts had hidden:
  - 47 Tucanae: not every later dynamical study is against. Della Croce et al. 2024 name Mann et
    al. 2020 (ApJ 893, 86) as favouring a black hole of 808 to 4,710 Msun. **Not opened**; the
    json's quote of Mann et al. 2019 ("make an IMBH unnecessary") is the paper it corrects.
  - Omega Centauri: Bañares-Hernández et al. 2025 call their limit's conflict with the fast stars
    an "apparent tension" and suggest a way out (a 10% higher escape velocity) they do not test.
    The fast stars are not in their fit. No model that fits both was found.
  - NGC 6388: Lützgendorf et al. 2015 say their mass rests on the outer bins, not the disputed
    central one; the two groups also adopt 11.6 and 13.2 kpc.
  - NGC 6624: Baumgardt et al. 2019's limit is about 3,000 Msun from kinematics and about 1,000
    with the brightness profile. Wang & Xie 2022's 950 is a minimum and they do not answer it.
  - M4: 0.016 pc is a half-mass radius and rests on one star; without it, 0.034 pc.
  - M15: Huang et al. 2025's 98% holds if the star was thrown out by a black hole's break-up of a
    binary. Gerssen et al.'s models without a black hole are in their addendum
    (astro-ph/0210158), still read as an abstract only.
  - M62, NGC 6517, NGC 5286, M54: each paper's own text allows no black hole.
  - **NGC 6397 (ruled refuted)**: read in full, Vitral & Mamon 2021 and Vitral et al. 2022 say a
    black hole is disfavoured and never that it is excluded; the 2022 paper halves the dark mass
    to about 800 Msun and finds by likelihood that "it is difficult to tell whether it is
    extended or not". The paper that excludes one is Baumgardt 2017. The ruling is the owner's
    and stands; this is put to the owner.
- **Distances and positions** of the twelve clusters are the Baumgardt globular cluster
  database's, 4th version (Baumgardt & Vasiliev 2021; `research/baumgardt_distances.json`). G1's
  0.780 Mpc is M31's, as Greene, Strader & Ho 2020 list the mass; Gebhardt et al. 2005 state no
  distance, and Federici et al. 2012 give G1 its own, about 0.82 Mpc.
- **van den Bosch 2016's globular-cluster table has four entries that are not their source's**:
  G1's log M 5.24 is ten times Gebhardt et al. 2005's (log 4.26); Omega Centauri's 8,700 is a
  conditional fit of a paper that concludes with an upper limit, and its distance is 47 Tucanae's;
  M15's log M 2.70 matches nothing read; M62's second citation is not a detection.
- **Calls made, and the owner's rulings on them (5 Dec 2026)**, written by `build.py revise-rulings`:
  - Omega Centauri stays `disputed`, not confirmed: the fast stars give a lower limit of 8,200 Msun
    and a later pulsar study an upper limit of 6,000, and nothing found reconciles them.
  - NGC 6397 is **refuted and off the tab** (`REFUTED` in `build.py`): the later work finds the dark
    mass spread out, not a point. It had been listed as `disputed`. A refuted claim is not a candidate.
  - M80 (NGC 6093) stays out. Göttgens et al. 2021 (abstract only read) find two similarly probable
    solutions round two cluster centres 2.4 arcsec apart: the one near the photometric centre needs
    no black hole, the other needs one of 4,600 (+1,700 / −1,400) Msun. So it is not a black hole
    whose place is unknown: it is about even between none and one. Their N-body models allow up to
    6,000 Msun, **but their models without a black hole fit the surface brightness profile better**,
    and Lützgendorf et al. 2013 put an upper limit of under 800 Msun.
- **Not listed, having an upper limit only** (left out on the owner's ruling, 5 Dec 2026): NGC 1851, M3, NGC 5694, NGC 5824, M13, M92 and M80
  of van den Bosch's fourteen; NGC 2808. **No claim**: NGC 6535 (a simulation match), NGC 6752.

## Still left out

- **Excluded consistently**, because Graham 2026 puts them past 16.5 Mpc although van den Bosch has
  them nearer: NGC 1097, NGC 613, NGC 4388, NGC 4501, NGC 4596. M87 is at 16.8 Mpc in Graham.
- **NGC 3201's third candidate** (ACS 5132, minimum mass 4.40 +/- 2.82 Msun, "needs more
  observations to be confirmed"), which is right for a confirmed list.

## Since: 17 December 2026

Nine nuclei left the confirmed tab (101 rows): eight whose source, Beifiori et al. 2012, gives an upper limit and not a
mass, and M63, whose claim is disputed. Gaia DR4's orbits contradict 44 of the survey candidates. Those 44 and the eight
stay on the candidates tab without a rank and are not drawn. `data/corrections_2026_12/` has the log; `build.py` and
`plan.json` here are what the tabs held before.
