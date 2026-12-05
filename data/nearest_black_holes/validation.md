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
- **GX 339-4's distance basis reworded** (value unchanged): 8.4 +/- 0.9 kpc is Parker et al. 2016,
  quoted by the cited paper, which itself adopts 10 kpc.
- **Gaia BH1 is on the first tab only**, so the candidates tab holds 99 rows.
- **Positions filled** for the 38 confirmed rows and 6 candidates the sheet leaves blank.
- Nothing else differs from the sheet's own value. Ranks are recomputed.

## Found and left as the sheet has it

- **NGC 300 X-1's distance.** 1.87 (+0.115/-0.108) Mpc is not in the cited paper, which assumes
  2.0 Mpc. Where it comes from was not found.
- **LMC X-3's period.** 1.705 d was not found in a source opened; the cited table prints 40.8 h
  (1.700 d).
- **Three distances depart from BlackCAT on purpose**, each from a paper that itself relays it:
  GS 2000+25 at 2.0 kpc (BlackCAT 2.7), XTE J1859+226 at 6.3 (12.5), GX 339-4 at 8.4 (> 5). Each
  row's Checked cell says where it would rank otherwise.
- **Gaia BH1 at 477 pc** is Nagarajan & El-Badry's table; the discovery paper prints 480.
- **The eleven active nuclei are "Confirmed" by activity alone.** Their masses come from a host
  scaling relation; Goulding et al. 2010 call NGC 5195's poorly determined and NGC 1792's a lower
  limit.
- **NGC 205** is a detection its own paper hedges: 6.8 (+95.6/-6.7) thousand Msun at 3 sigma.
- **M63** rests on a gas rotation curve (Blais-Ouellette et al. 2004).
- **One galaxy, three distances.** M59's two dwarfs are at 16.5 Mpc; Graham 2026 puts M59 at 17.6
  and Ahn et al. at 14.9. M31 is 0.75 Mpc for its nucleus and B023-G078 (whose paper uses 0.77),
  while M32 and NGC 205 beside it are 0.805 and 0.82.

## Left out: membership is not settled

The list prefers Graham 2026, then takes van den Bosch 2016 for galaxies Graham lacks. By that
rule these are nearer than the hundredth row (16.5 Mpc) and absent:

| Object | Distance | log M | From |
|---|---|---|---|
| NGC 4565 | 10.0 Mpc | 7.56 | Annuar et al. 2025, Table 1 (McKernan et al. 2010) |
| NGC 4486B | 16.5 Mpc | 8.60 | van den Bosch 2016 (Saglia et al. 2016, stellar dynamics) |
| NGC 7331, NGC 4203, NGC 5005, NGC 4143, NGC 4278, NGC 3992, NGC 3953, NGC 4698 | 12.2 to 16.4 Mpc | 7.3 to 8.3 | van den Bosch 2016 (Beifiori et al. 2012, gas; M63 is the same kind of measurement and is on the list) |
| G1 in M31 | 0.73 Mpc | 5.24 | van den Bosch 2016 (Gebhardt et al. 2005; disputed) |

Consistently excluded, because Graham 2026 puts them past 16.5 Mpc although van den Bosch has them
nearer: NGC 1097, NGC 613, NGC 4388, NGC 4501, NGC 4596. M87 is at 16.8 Mpc in Graham, just out.

Among stellar-mass objects, NGC 3201 has a third candidate the sheet omits (ACS 5132, minimum mass
4.40 +/- 2.82 Msun, "needs more observations to be confirmed"), which is right for a confirmed list.

None of these was added. Adding the two firm ones (NGC 4565, NGC 4486B) would drop two of the four
rows tied at 16.5 Mpc.
