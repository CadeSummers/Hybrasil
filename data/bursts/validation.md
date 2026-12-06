# The burst sheet, checked (1 Dec 2026)

What was checked in the owner's sheet (`data/Burst_distance_rankings.xlsx`, 100 FRB sources and
100 GRBs), against what, and what came of it. `research.py` reruns every comparison from
`research/*.json` and prints the lists below.

## Sources read

| Source | Used for |
|---|---|
| Wang & Fang 2026, arXiv:2611.31805, Table A1 (117 FRBs) | FRB position, redshift, dispersion measure |
| Zhang et al. 2026, arXiv:2606.29761, Appendix A (127 FRBs) | FRB galactic position, redshift, dispersion measure, repeater type |
| GRBweb summary table | GRB position, T90, time, fluence, redshift |
| J. Greiner's table of localized GRBs | GRB redshift, the instrument that found it |
| McGill Online Magnetar Catalog | the three giant-flare magnetars |
| GCN circulars, Greiner's per-burst pages, and the papers named in `research/grb_rulings.json` | the 33 GRB rulings |
| CHIME/FRB Catalog 2 (arXiv:2601.09399), the CHIME/KKO Outrigger catalogue (arXiv:2502.11217), Shannon et al. 2025 (arXiv:2408.02083), Law et al. 2024 (arXiv:2307.03344), discovery papers, the Blinkverse compilation | each FRB source's discovery burst |

| The circular or paper that measured each redshift (`research/grb_redshift_sources.json`), opened 2 Dec 2026 | the 50 GRB distances the sheet gave with no redshift |
| The host-distance papers in `research/frb_distance_sources.json`, opened 2 Dec 2026 | the 7 FRB distances with no redshift |
| The circulars and papers in `research/grb_t90.json`, opened 2 Dec 2026 | a duration where GRBweb has none |
| Crossref (api.crossref.org) | the DOI of each cited paper (`research/links.json`) |

Not read: the BRIGHT short-burst catalogue, the Swift table and the GCN circulars the sheet's
Methods tab also names. Rows that rest on those alone were not checked against them.

## What passed

- **Internal consistency.** Ranks in order, no name twice, the ranking tab agrees with both
  detail tabs, galactic and equatorial coordinates agree to under 0.4 arcsec.
- **Distances from redshift.** All 143 rows with a redshift reproduce as comoving distance in
  flat LCDM (H0 70, Omega_m 0.3), to 0.2%.
- **FRB positions and redshifts.** 98 of 100 are in one or both papers; positions agree to a
  few arcsec and redshifts to 0.0006, apart from the rows below.
- **GRB positions.** 96 of 100 are in GRBweb and agree to its precision. GRB 170817A's GRBweb
  position is Fermi's 12-degree error circle; the sheet uses the kilonova's position, correctly.
- **GRB distances without a redshift.** For the 50 rows whose distance came with no redshift,
  the redshift the distance implies agrees with GRBweb or Greiner to 0.003, apart from the
  rows below.

## What changed

- **Two FRB pairs are one source each.** FRB 20231204A and FRB 20190303A are 0.5 arcmin apart
  with dispersion measures 221.0 and 222.4 and redshifts 0.0644 and 0.064; FRB 20231128A and
  FRB 20191106C are 0.4 arcmin apart with 331.6 and 332.2 and 0.1079 and 0.1077. Each later
  name is a burst of the repeater. The tab keeps the repeater's row.
- **Two FRBs added** to make up the hundred, the next two by redshift in Table A1:
  FRB 20211203C (z = 0.34386) and FRB 20230808F (z = 0.3472).
- **Six GRBs added, six dropped** (the rulings below). Added, all tentative: GRB 110106A (z = 0.093),
  GRB 081211B (0.216), GRB 041219A (0.31), GRB 210726A (0.37), GRB 200219A (0.48), GRB 070729 (0.52).
  Dropped, as the farthest: GRB 100508A, GRB 260114A, GRB 081007, GRB 060729, GRB 090618, GRB 100621A.
- Nothing else on the tabs differs from the sheet's own value.
- **Two candidate giant flares added to the flares tab** (6 Dec 2026, `revise.py`), which now holds
  nine rows: GRB 070222 in M83 (Burns et al. 2021, ApJL 907, L28; 4.5 ± 0.3 Mpc, Thim et al. 2003)
  and GRB 180128A in NGC 253 (Trigg et al. 2025, A&A 694, A323; 3.5 ± 0.2 Mpc, Radburn-Smith et al.
  2011, as GRB 200415A's row). Both are `candidate`, placed at the host's centre. They come from
  the owner's pulsar and magnetar research of 5 Dec 2026, which lists six extragalactic candidates
  where the tab held four. Trigg et al.'s A&A page refuses robots: the paper was read as arXiv v1 only.

## The 33 GRB rulings

GRBweb gives 33 bursts a redshift under the sheet's hundredth row (0.542) that the sheet does not
list. Each was looked up in the circulars; `research/grb_rulings.json` has the verdict, the reason
and the circulars for every one.

- **The rule.** A burst enters, as tentative, where it has an arcsecond afterglow position and a
  redshift of the galaxy or cluster at that position.
- **None is secure.** No afterglow spectrum, and no host both spectroscopic and certain.
- **Six pass**, on these grounds:

| Burst | Redshift | What it rests on |
|---|---|---|
| GRB 110106A | 0.093 | a spectrum of a galaxy 4.3 arcsec from the XRT position (GCN 11530) |
| GRB 081211B | 0.216 | a galaxy cluster the XRT position lies in; no host found under it (GCN 8914) |
| GRB 041219A | 0.31 (+0.54, -0.26) | photometric, of a faint host at the afterglow (Goetz et al. 2011) |
| GRB 210726A | 0.37 (+0.32, -0.17) | photometric, of a candidate host 3 arcsec away (Nugent et al. 2022) |
| GRB 200219A | 0.48 | photometric, of a host 1 arcsec from the XRT position (Nugent et al. 2022) |
| GRB 070729 | 0.52 (+1.19, -0.28) | photometric, of the one galaxy in the XRT circle (Nugent et al. 2022) |

- **27 fail.** Sixteen are the host of an unrelated transient or source in a wide error region,
  four a galaxy that only lies inside an arcminute box, three a galaxy near the afterglow that its
  finders do not call the host, two not a measurement (a limit or a pseudo-redshift), one a value
  in no source read, and one (GRB 180618A) a real host at 0.554, beyond the hundredth row.
- **The nearest miss** is GRB 090417A (z = 0.088): a spectroscopic galaxy at the edge of the 2.8
  arcmin BAT circle, with no afterglow position. Its finders put 97% on the link.
- **Second hand.** The Nugent et al. 2022 values are as quoted on Greiner's pages; the paper, Fong
  et al. 2022 and the BRIGHT catalogue were not opened.

## What each distance rests on (2 Dec 2026)

The sheet gave 57 distances with no redshift and no citation ("Distance adopted from original
atlas"). Each is now traced; the tab's Redshift source (GRBs) and Distance source (FRBs) say to what.

- **50 GRBs** (`research/grb_redshift_sources.json`): every one has a circular or paper that states
  the redshift, opened on the day. All agree with the redshift the sheet's distance implied to
  0.003. The published value is now the row's Redshift z and its distance is that redshift's
  comoving distance: unchanged for 42, moved by 4 to 37 Mly for seven (GRB 230307A, 060505,
  031203, 150101B, 050724, 171010A and XRF 020903).
- **GRB 170817A** keeps a measured distance, not a redshift's: its host NGC 4993 at 40.7 Mpc by
  surface brightness fluctuations (Cantiello et al. 2018). The sheet's 130 Mly is 39.9 Mpc.
- **13 of the 50 are not secure**, and the cell says why: the redshift is a galaxy's, and the
  burst's link to that galaxy is by position alone. The sheet already flags six of them tentative;
  it calls GRB 230307A, 130822A, 050509B, 120305A, 210919A, 090417B and 111005A confirmed.
  - **GRB 261010A is the weakest row on the tab.** Its 0.070 is a galaxy 25 arcsec away (GCN
    45912); a galaxy 2 arcsec from the afterglow is at 0.785 (GCN 45928). At 0.785 it is not a
    nearby burst at all.
  - **GRB 130822A:** two candidate hosts, at 0.154 and 0.045; GCN 15178 does not choose.
  - **GRB 061201:** the nearest bright galaxy, or the cluster Abell 995 at 0.087.
- **GRB 050724:** the sheet's 0.254 is Fong et al. 2022's re-reduction; the circulars and Berger et
  al. 2005 give 0.257 to 0.258, which the row now holds.
- **7 FRBs** (`research/frb_distance_sources.json`): each agrees with the paper to 5% or lies in its
  range, and the sheet's value is kept.
  - FRB 200428 has no single accepted distance: 6.6 kpc (Zhou et al. 2020) to 12.5 kpc (Kothes et
    al. 2018), and Bailes et al. 2021 argue for under 6.5. The McGill catalogue lists none.
  - FRB 20221022A's paper gives a luminosity distance of 65.2 Mpc (212.7 Mly); the sheet's 207 Mly
    is 2.7% under it and 1.2% under the comoving distance.
  - FRB 20171020A's host is a probable association of a burst with a wide error region.
  - FRB 20250316A: a later paper is said to use 33.2 Mpc where this one adopts 40; not opened.
- **Second hand still:** GRB 111005A's redshift is a catalogue value quoted in GCN 12414, and GRB
  120305A's is Fong et al. 2022's as quoted on Greiner's page.

## Found by, and durations (2 Dec 2026)

- **Found by was empty on 36 GRB rows for a matching fault, not for want of a source.** Greiner's
  table marks a short burst "S" and an X-ray flash "X" after its name, so "060218X" was never
  matched to GRB 060218. Matched on his page's file name, 99 rows have his instrument; GRB 261010A,
  not yet in his table, is Swift by GCN 45889.
- **Five durations added** (`research/grb_t90.json`): GRB 030329 (22.8 s), GRB 050709 (0.07 s, the
  short spike alone), XRF 020903 (9.8 s, in X-rays), GRB 031203 (40 s) and GRB 250806A (about
  20 s). The last two are a "duration" in their source, not a formal T90.
- **Two have none published:** GRB 150518A and GRB 251129A. T90 source says what was reported.

## Links (2 Dec 2026)

Every row has a Links cell (`links.py`): a circular by its number, an arXiv paper by its ID, a
journal paper by its DOI, Greiner's page, the Transient Name Server page, the catalogue.

- **A DOI is never guessed.** It is taken from Crossref only where one record has the cited
  journal, volume and first page. 82 papers are linked.
- **Four citations found no such record and have no link:** Michalowski et al. 2018 (A&A 616,
  A169), Yang et al. 2015 (Nat. Commun. 6, 7323), Troja et al. 2019 (MNRAS 489, 2104) and Lu et al.
  2022 (ApJL 931, L23). All four are recalled citations, so a wrong page number is as likely as a
  spelling Crossref files differently. Check them.
- **All 454 addresses answered** when fetched on 2 Dec 2026.
- **A link is where to check, not proof it was checked.** The research files' `read` says what
  was opened.

## The FRB discovery bursts

`research/frb_measures.json`: for each source, the telescope that found it and its first-detected
burst's fluence, width and observing frequency, each read from the table its `source` names.

- **Coverage.** Telescope 100, fluence 81, width 85, frequency 98.
- **Not one scale.** A CHIME catalogue fluence is a lower limit; a CHIME/KKO one is beam-corrected
  and 1.4 to 8 times larger for the same burst. Widths are boxcar, intrinsic or scattered: the tab's
  Width kind says which.
- **From a compilation, not the paper:** 19 sources (Blinkverse), among them 15 DSA-110 bursts with
  a search width and no fluence.
- **FRB 20220912A:** the entry is the burst that carries the name; the catalogue lists an earlier
  burst of the same repeater a day before.
- **Band centres:** 600 MHz for CHIME and 1405 MHz for DSA-110 are the band's, not the burst's.

## What disagrees, left as the sheet has it

| Row | Sheet | Other source | Note |
|---|---|---|---|
| FRB 20231120A | z 0.0368 | 0.070 (Zhang) | the sheet flags it tentative and says why |
| FRB 20211212A | z 0.0707 | 0.0715 (Zhang) | 1% in distance |
| FRB 20200430A | z 0.161 | 0.16 (Zhang) | rounding |
| FRB 20220831A | position | 2 degrees away in Zhang | Wang & Fang agrees with the sheet; Zhang's row is wrong |
| FRB 20121102A | position | 49 arcsec away in Zhang | Wang & Fang agrees with the sheet |
| GRB 211211A | z 0.0763 | 0.108 (GRBweb) | the published redshift is 0.0763; GRBweb is wrong |
| GRB 100206A | z 0.407 | 0.41 (GRBweb) | rounding |
| GRB 190114C | z 0.425 | 0.42 (GRBweb) | rounding |
| GRB 170428A | z 0.453 | 0.45 (Greiner) | rounding |
| GRB 140129B | z 0.43 | 0.515 (GRBweb) | not settled; the sheet's is BRIGHT's |
| GRB 061006 | z 0.461 | 0.4377 (GRBweb and Greiner) | not settled; the sheet's is BRIGHT's |
| GRB 070809 | z 0.473 | 0.3459 (GRBweb), 0.2187 (Greiner) | the sheet flags it tentative |
| GRB 060512A | z 0.4428 | 1.2714 (GRBweb), 2.1 (Greiner) | the sheet flags it tentative |
| GRB 050803A | z 0.422 | 3.5 photometric (Greiner) | the sheet flags it tentative |

## Open

- **The GRB list is the nearest 100 by the sources read**, not by a search of every burst: a burst
  in neither the sheet nor GRBweb's redshift column was never a candidate.
- **FRB 20221027A** has z = 0.229 in Zhang et al. and is not on the sheet. Wang & Fang's
  verified catalogue gives it a different redshift; left out.
- **The fifty GRBs that came with a redshift** cite the sheet's own catalogue, and whether GRBweb
  and Greiner's table give the same value. They were not traced to their circulars as the other
  fifty were.
- **Recalled, not re-read.** The repeaters paper B does not mark (4), the GRB classes that are
  exceptions to the duration rule (9), the supernova and kilonova names (29), the notes, and
  the flares tab's dates, hosts and papers are the literature as the assistant recalled it on
  the day, each with its paper named. The three magnetars' positions and distances are the
  McGill catalogue's.
- **Not researched.** Host galaxy names beyond the five the sheet gives, and host sizes and tilts.
  A GRB's energy in the viewer is arithmetic on the tab's fluence and distance, not a published value.
- **Events after mid-2026**: GRB 260708A, 261010A and 260310A were traced to their circulars;
  GRB 260610B was checked against GRBweb and Greiner only.
