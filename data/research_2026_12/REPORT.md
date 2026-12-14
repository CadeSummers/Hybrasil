# December 2026 research refresh: findings, for the owner's go-ahead

13 December 2026. Nothing here has been written to the workbook. Seven research
agents (A to G) produced 525 findings on 455 objects; two independent verifiers then
re-opened the sources. Verifier 1 checked the 35 objects that change what the workbook
says exists (21 confirmed, 9 confirmed with corrections, 2 not supported, 3 could not
be verified). Verifier 2 re-pulled Gaia DR4's candidate table and reconciled the three
agents' lists. Raw output: `agent_output/`. Since the last research (23-28 Sep 2026)
the big event is Gaia DR4 (2 Dec 2026); Roman has no planet data yet.

## 1. Proposed changes I recommend writing

### Retractions and demotions

| Object | Change | Grounds |
|---|---|---|
| Gliese 48 b | Planets -> Rejected | Authors withdrew the paper 29 Oct 2026 (arXiv:2605.11123v3, input-data error); NASA made it a False Positive Planet 19 Nov. Its Systems row stays (the star is real) with 0 planets |
| GJ 9404 b | Planets -> Unconfirmed, ambiguous | Stefanov et al. 2026 (arXiv:2611.26667): no planet preferred once activity is modelled. One paper; exoplanet.eu says Controversial, NASA still confirmed |
| EO Psc b | Unconfirmed -> Rejected; EO Psc B added to Multi-stars (1 -> 2 stars) | Gaia DR4 double-lined orbit of the host: P 10.984 d, e 0.041, secondary about 0.89 M-sun. The RUWE excess the candidate rested on is that star |

### Confirmed, moving from Unconfirmed to Planets

| Object | Change | Grounds |
|---|---|---|
| TOI-6981 b | Unconfirmed -> Planets; P 425.45 -> 60.778853 d; a 0.1997 au | Scott et al. 2026 (arXiv:2609.37597), statistically validated. The period on file was an alias. Eccentricity left blank (the paper gives only e <= 0.58); mass is a mass-radius estimate, so not entered as measured |

### New planets: hosts not on file (new Systems rows)

| Planet | ly | Key values | Source and standing |
|---|---|---|---|
| TOI-4616 b | 91.9 | R 1.22 R-earth, P 1.55382 d | Lang et al. 2026 (arXiv:2603.10905); in the NASA archive |
| G 268-110 b (GJ 1028 b) | 31.9 | Msini 1.52 M-earth, P 1.43263 d | Kaminski et al. 2025, A&A 696, A101; authors call the period tentative. Missed in September: the archive gives the host no distance |
| SPECULOOS-3 b | 54.6 | R 0.977 R-earth, P 0.719126 d | Gillon et al. 2024, Nat. Astron. Missed for the same reason |
| HIP 88962 b (GJ 4042 b) | 88.9 | 4.83 M-Jup true mass, P 7055 d, e 0.718, i 91 deg | Boss et al. 2026 (arXiv:2611.16032), preprint, in the NASA archive |
| HD 126053 b | 57.0 | Msini 3.60 M-earth, P 10.9145 d | Gupta et al. 2026, NEID Earth Twin Survey VI (arXiv:2609.32097), submitted |
| 2MASS J19262435-1045398 b | 85.3 | brown dwarf, about 44.5 M-Jup, P 175.47 d, i 26.7 deg | Kalinowski et al. 2026 (arXiv:2611.41859); Gaia orbit confirmed by RVs. A planet by the brown-dwarf rule |

### New planets: systems on file

| Planet | Host | Key values | Source and standing |
|---|---|---|---|
| Gaia-9 b | sig1 CrB (on Planetless 4+ Stars as sig CrB B) | 1.29 M-Jup, P 932 d | Gaia Collaboration 2026 (arXiv:2612.15775), confirmed with independent RVs. **The sig CrB quintuple becomes a planetary system** |
| HD 361 b | HD 361 | 3.76 M-Jup true mass, P 20.26 yr | Two independent papers (arXiv:2611.35711 Wu et al., the tighter fit; arXiv:2611.31419) |
| HD 127506 B | HD 127506 | brown dwarf, 48-50 M-Jup, P 2660 d | Gaia DR4 (arXiv:2612.06171 gives 48.1, the archive 50.3). Found by three agents |

### Multi-stars

- **Five pairs go from a projected separation to a full orbit** (Gaia DR4 nearest-stars
  paper, arXiv:2612.03619): Gl 725 AB (P 1166 yr, a 93.7 au, e 0.40), GJ 15 AB (1065 yr,
  87.5 au, e 0.73), GJ 896 AB (228.06 yr, 30.19 au, e 0.197), GJ 338 AB, GJ 257 AB. For
  GJ 338 take a, e and i only (its fitted masses contradict the photometric ones); for
  GJ 257 the paper swaps the A/B labels, so I re-check which star is which before writing.
- **Orbits refreshed DR3 -> DR4:** GJ 4113 B, APM 89 B, GJ 773 Bb, HD 207496 Bb
  (P 1048.6 -> 978.3 d), HD 23439 Bb (true mass 0.1085 M-sun, i 97.5 deg).
- **GJ 376 Bb:** assumed orbit replaced by a measured one (P 938 d, e 0.51); stays a
  star for now, hollow marking removed, mass range noted.
- **HD 109647 B:** a second star (1.04 arcsec, 27 au projected, parallax agrees at
  2.1 sigma). Add it, flagged; the RV-trend candidate HD 109647 b stays on Unconfirmed
  with a note that this star may be the cause.

### Parameter updates to planets on file (new archive rows since 26 Sep)

GJ 143 b, HD 21749 b/c, pi Men c/d, TOI-4324 b and TOI-2540 b (radii), HD 168009 b
(refit), 51 Eri b (GRAVITY: a 9.36 au, e 0.574), LTT 1445 A b/c, and smaller rescalings
of HD 219134 b/c/d/f. Not entered: HD 219134 d/f "radii" (pure-iron lower limits).
HD 48948 b/c/d waits until the authors' erratum is read (not opened by any agent).

### Unconfirmed tab

- TOI-7931.01: new candidate (84.0 ly by Gaia; the TIC says 99.96).
- TOI-4353.01 (39.899 d, now six events), TOI-6284's two candidates, 61 Cyg b,
  HD 107146's candidate, LAWD 37 b (anomaly strengthens in DR4), Proxima c (tentative
  DR4 photocentre orbit): value or note updates.
- Tschudi 2026's 11 false positives: none is on any tab. That TODO item closes.
- G 80-21 b: no orbit fitted; stays at its placeholder.

### Exomoons

No ruling since September on any of the 31 on file. Nothing I recommend adding
(see decision 6).

## 2. Dropped or held back after verification

- **HD 168009's 61.3 d candidate -> Rejected: not supported.** The quoted sentence is
  about HD 126053. No change.
- **HD 207496 "new companion": already on file** as HD 207496 Bb. Only the period update above.
- **TOI-4642 b, TOI-5735 b, TOI-2540 c -> Planets: held.** Only exoplanet.eu's status
  flag; no paper found for two of them, NASA still lists all three as candidates.
- **SCR J1214-2345 b:** separation is about 38 au, not 370; its mass is not in the
  discovery paper. Held with GJ 1048 b (may be a star) and LHS 5166 b: old wide
  companions, not new science (decision 5).
- **HIP 79431 b as a 31 M-Jup brown dwarf:** one disputed preprint. It stays on Planets
  either way; I would add the true mass as a note, not replace Msini.

## 3. Decisions for the owner

1. **Gaia DR4 candidates on Unconfirmed.** Verifier 2 found 152 records within 100 ly:
   35 are planets already on file, 14 are excluded (spurious, SB2 or stellar), and 103
   are candidates: **10 strong, 74 ambiguous, 19 unlikely**, on 94 new hosts and 9 on
   file. The tiers follow Gaia's own columns (strong = Gaia's exoplanet probability
   above 0.5 with no warning flag; see Appendix B). Caveats: the Gaia paper's own
   predicted false-positive rate for M-dwarf astrometric planets is near 50%, every one
   of the ten "strong" hosts has an entry in the binary check (a double-star identifier,
   a resolved neighbour, or a mass limit that does not exclude a star), and
   nobody has vetted them star by star. Adding all 103 would take Unconfirmed from 178 rows to
   about 280 and Systems from 427 to about 520; the recommendation below adds 84
   candidates on 76 new hosts.
   **Recommended:** add the 10 strong and 74 ambiguous, skip the 19 unlikely (the
   loader never draws `unlikely`), each row carrying Gaia's flags and an orange border
   on the inferred semi-major axis.
2. **True masses and inclinations for planets on file.** Of 107 rows, Gaia's own fits
   disagree with each other by more than 10 deg or 30% for 49. **Recommended:** write
   only the 24 where one source is named (Appendix C: Handley et al. 2026 for GJ 876,
   HD 82943, HD 128311, 14 Her, GJ 317; a single Gaia table for the rest) as notes,
   since the workbook has no angle columns, and leave the 74 "do not write yet".
3. **Upsilon Andromedae.** Four DR4 fits and Lammers et al. 2026 (arXiv:2612.06296) put
   planet d at i = 100-105 deg; the built-in system draws it at 24.55 deg (Deitrick
   2015, from McArthur 2010's HST astrometry). Planet c is unconstrained. This reverses
   the mutual inclination the system is known for. **Recommended:** do not change the
   built-in in this pass; record it in TODO.md and decide once the Gaia RV-constrained
   paper (2027) is out. It is a code and test change, not a sheet edit.
4. **Weak retractions.** GJ 896 A b ("not detected" in DR4, one sentence):
   **recommended** keep on Planets with a flag note. TOI-4353's 2.93 d candidate
   (dropped in its author's unpublished revision): keep, note. Van Maanen 2 b: the
   proper-motion anomaly it rested on is an artefact, but DR4 lists a separate 6.24 d
   candidate that verifier 2 tiers unlikely (white dwarf, P < 10 d): **recommended**
   move the old row to Rejected and do not add the new one. GD 140 b: stays ambiguous.
5. **Weaker new planets.** del Eri b (Msini 0.103 M-Jup, P 601.6 d; contested, and
   Gaia's own del Eri row is a spurious one-year signal), HD 114853 b, HD 35854 b,
   GJ 393 c (e 0.85, P 2.003 yr; the paper footnotes it as a candidate), HD 38973 b
   (arXiv:2605.21306), HD 33636 b (Gaia says 6.3 +/- 2.0 M-Jup against HST's 0.14 M-sun
   in 2007; verifier 2 tiers it ambiguous), HD 150433 b (2011 preprint, 99.1 ly).
   **Recommended:** all to Unconfirmed (strong for HD 114853 b; ambiguous for the
   rest), not Planets. The old wide companions GJ 1048 b, LHS 5166 b and
   SCR J1214-2345 b: leave out of this pass.
6. **Exomoons.** beta Pic b-i is a prediction never observed, and 2026 JWST and CRIRES+
   results remove its premise: **recommended** not added. STORM 58's three candidate
   moons (8 Dec 2026) and Kepler-167 e's signal are far beyond 100 ly: recorded here only.
7. **Hosts just over the line.** TOI-1801 b (100.76 ly) and HD 8326 b (100.16 ly) were
   kept by your earlier decision; no change proposed.
8. **Starless brown-dwarf pairs** (Luhman 16 AB, WISE J0336-0143 AB): the archive
   counts the secondaries as planets. No Systems row has no star today.
   **Recommended:** leave out.

## 4. What was not reached

- **CDS (SIMBAD, VizieR) and USNO were down on 13 Dec**: SB9, WDS and ORB6 were not
  queried, MSC only partly. Multi-stars is therefore researched from Gaia DR4 and
  arXiv only; 88 Multi-stars rows with no Gaia id were not matched to DR4.
- **arXiv's API rate-limited every agent.** astro-ph.EP was screened in full (971
  entries); astro-ph.SR was not. ADS was not searched (no key).
- The contested planets kept with a flag in September were re-checked at title and
  abstract level only. The archive keeps no history of its controversial flag.
- The exomoon listing was read back to April 2026 only.
- No star-by-star literature vetting of the Gaia candidates.

## 5. Found on the way, outside this pass

- **A distance filter on the NASA archive must add "or the distance is blank".** That
  is how two confirmed planets were missed in September.
- **463 planets on file differ from today's archive by more than 10% in some field**,
  mostly rows that came from the Open Exoplanet Catalogue (`A_raw/param_diffs.json`).
- **The radius 0.937285 R-earth sits on five planets** (TOI-4324 b, TOI-2427 c,
  HD 3651 B, Gliese 48 b, TOI-6662 b): a copied value.
- Twelve confirmed planets carry NASA's controversial flag with no note on file
  (tau Cet f/g/h, GJ 667 C e/f/g, HD 20794 e, HD 40307 g, HD 219134 f/g, AU Mic e, rho CrB b).
- Possible brown-dwarf pairs absent from the planet tabs (HD 130948 BC, GJ 417 BC,
  GJ 1001 BC, GJ 337 CD): from an agent's memory, not verified.

## Appendix A: verifier 1, object by object

| Object | Proposed | Verdict | What the source says / corrections |
|---|---|---|---|
| TOI-6981 b | move Unconfirmed -> Planets | confirmed_with_corrections | Scott et al., 'TOI-6981 b: a transiting sub-Neptune at the water ice line', v2 4 Nov 2026, accepted MNRAS. Table 3: P = 60.778853 (+0.000055/-0.000077) d, Rb = 2.51 +/- 0.11 Re, a = 0.1997 (+0.0132/-0.0140) au, e <= 0.58 (95% upper limit), parallax 39.48 +/- 0 **Corrections:** a_au (agent C): 0.208 +/- 0.012 -> 0.1997 (+0.0132/-0.0140); C's figure is the TESS limb-darkening coefficient u2 (0.208 +/- 0.012) on the same table line, not the semi-major axis; a_au (agent D): 'not quoted directly' -> it is quoted: 0.1997 au; e: upper limit only (<= 0.58, 95%); do not enter as a |
| TOI-4616 b | new_system -> Planets | confirmed | Lang et al. (47 authors), 'TOI-4616 b: a benchmark Earth-sized planet transiting a nearby M4 dwarf', 11 Mar 2026, 'Submitted to MNRAS'. Table 3: P = 1.55382 d, e fixed 0; abstract R = 1.22 Re, 28.10 +/- 0.07 pc, FPP 0.0135 against a 0.015 threshold. **Corrections:** status: arXiv comment still says 'Submitted to MNRAS' (v1 only); the validation clears the TRICERATOPS threshold narrowly (0.0135 vs 0.015) |
| G 268-110 b | new_system -> Planets | confirmed | Kaminski et al. 2025, A&A 696, A101 (CARMENES). Table 3: P = 1.432630 (+0.000072/-0.000076) d, Msini 1.52 +/- 0.25 Me. Text: 'We first derived a tentative orbital period ... However, the RV data suffer from strong aliasing'. |
| SPECULOOS-3 b | new_system -> Planets | confirmed | Gillon et al. 2024 (Nature Astronomy). P = 0.71912603 +/- 0.00000057 d, R = 0.977 +/- 0.022 Re, a = 0.007330 +/- 0.000055 au, i = 89.44 deg; parallax 59.701 +/- 0.043 mas, 16.750 pc. No mass measured. |
| HD 126053 b | new_system -> Planets | confirmed | Gupta et al., NEID Earth Twin Survey VI, 26 Sep 2026, 'Submitted to AAS Journals'. P = 10.9145 (+0.0014/-0.0012) d, K = 1.11 +/- 0.10 m/s, msini = 3.60 +/- 0.34 Me, a = 0.0933 +/- 0.0010 au, e = 0.07 (+0.08/-0.05); Gaia DR3 parallax 57.271 +/- 0.038 mas, 17.45 **Corrections:** status: submitted, not yet accepted |
| HD 168009 candidate P=61.3d | move Unconfirmed -> Rejected | not_supported | The quoted sentence ('no evidence for the 21 d and 61 d signals that were present in the archival data ... transient or spurious') is about HD 126053, not HD 168009: Fig. 5 caption 'For HD 126053, we detect signals at 21 d and 61 d in the combined periodogram. **Corrections:** object of the quoted sentence: HD 168009 -> HD 126053; 27.76 d signal: agent says 'not proposed as a candidate' -> the paper calls it 'HD 168009 c candidate signal' (Sect. VI.3): unable to confirm, but 'no compelling evidence to attribute the signal to stellar activity' |
| del Eri b | new_system -> Planets | confirmed | Li, Currie et al. (8 authors), 23 Nov 2026, submitted to AJ and resubmitted after referee comments. HIP 17378 b: P = 601.6 +/- 2.6 d, K = 2.07 +/- 0.11 m/s, msini = 0.103 +/- 0.006 MJup, a = 1.542 +/- 0.004 au, e = 0.185 +/- 0.092; star at 9.08 pc. 'a bona fid |
| HD 361 b | add -> Planets | confirmed | Both arXiv ids are real and both report HD 361 b independently. Li et al. (2611.31419): true mass 4.37 (+1.2/-0.91) MJup, a = 8.6 (+3.6/-1.2) au, e = 0.17 (+0.24/-0.12), P = 24.4 (+18/-3.7) yr, i = 61 or 116 deg, 27.31 pc. Wu et al. (2611.35711, v2 1 Dec 2026, **Corrections:** a_au (agent C): 8.61 -> 8.6 (+3.6/-1.2) |
| HD 35854 b | new_system -> Planets | confirmed_with_corrections | HIP 25421 (HD 35854, GJ 1079), K2/3 V, 17.86 pc. RV signal at ~1871 d; orvara: true mass 0.102 (+0.088/-0.037) MJup, e = 0.18 (+0.22/-0.13), i = 92 +/- 50 deg; semi-major axis posterior has two peaks, 1.36 (+0.12/-0.15) au (P 1.78 yr) and 2.81 (+0.34/-0.37) au **Corrections:** period_d: 1871 is the RV periodogram period; the adopted orbit is a 2.81 au with P 5.30 yr (about 1936 d). The orbit is bimodal and the alternative (1.36 au, 1.78 yr) is not excluded |
| HD 114853 b | new_system -> Planets | confirmed | HIP 64550 (HD 114853), G1.5 V, 25.01 pc: P = 74.092 +/- 0.092 d, K = 2.21 +/- 0.23 m/s, msini = 0.043 +/- 0.005 MJup (13.7 Me), a = 0.3382 +/- 0.0003 au, e = 0.14 +/- 0.09. orvara did not converge; Octofitter 15.9 Me. |
| GJ 393 c | add -> Planets | confirmed | HIP 51317 c: msini 0.052 +/- 0.008 MJup, a = 1.209 +/- 0.001 au, e = 0.853 +/- 0.036, K = 3.86 +/- 0.45 m/s, P = 731.6 +/- 0.8 d (2.003 yr); Octofitter i = 90 +/- 41 (prior-dominated). Star at 7.04 pc. |
| HD 150433 b | new_system -> Planets (known planet, host missing) | confirmed | HIP 81681 (G5V, 30.38 pc): known planet, literature period 1096.2 d, RV period found 1011.1 d; Octofitter mass 0.179 (+0.078/-0.040) MJup, a = 1.96 (+0.15/-0.18) au, e = 0.082, i = 91 +/- 40 deg (prior-dominated), P = 2.764 yr. **Corrections:** mass type: 'true mass' overstates it: the inclination is prior-dominated, so 0.18 MJup is effectively msini; 'known RV planet': it is known only from an unrefereed 2011 preprint (the exoplanet.eu row says 'submitted', and NASA has never listed it); Li et al. 2026 is its first independent re-detectio |
| Gaia-9 b | add -> Planets (host sig CrB, on Planetless 4+ Stars) | confirmed | Gaia Collaboration, Sozzetti et al., 9 Dec 2026, accepted A&A. sigma1 CrB, 'one of the components of the notable quintuple stellar system sigma CrB': MAO candidate Mc = 1.1 MJ, P = 932 d; 105 HIRES RVs over 22 yr give K = 11 +/- 2 m/s, P = 952 +/- 9 d, e = 0.2 **Corrections:** a_au: 1.89 is the agent's Kepler III derivation, not a catalogue value (the agent says so) |
| HD 33636 b | new_system -> Unconfirmed (strong) | confirmed | Paper: MAO solution P = 1650 +/- 466 d, e = 0.53 +/- 0.04, a0 = 0.72 +/- 0.29 mas, i = 77 +/- 5 deg, Mc ~ 6.3 +/- 2.0 MJ, Pexo 0.95; Orbital solution P = 1890 +/- 151 d, i = 77 +/- 2 deg. 'HD 33636 b is confirmed by Gaia as a planetary-mass companion and shoul **Corrections:** mass (agent C): 896 MJup is the UPPER bound of the nss_masses range, not a mass; the paper's value is ~6.3 +/- 2.0 MJup; mass (agents B, E): 6.28 MJup is the lower bound of the archive range and the paper's adopted value; the range itself runs to 0.86 Msun |
| GJ 896 A b | move Planets -> Unconfirmed | confirmed | 'the only other exoplanet candidate inferred by astrometry (GJ 896 A b, Curiel et al. 2022) is not detected by Gaia: the archive contains only nss_acceleration_astro solutions for both GJ 896 A and GJ 896 B, despite the expectedly well-sampled period of ~238 d |
| GJ 9404 b | move Planets -> Unconfirmed | confirmed | Stefanov, Suarez Mascareno, Gonzalez Hernandez et al. (7 authors), 'Stellar activity demotes GJ 9404 b to a planetary candidate', 19 Nov 2026, accepted in RNAAS. Re-analysis of the same 54 HARPS-N RVs: 'Current evidence supports the existence of planets in the |
| Gliese 48 b | retract Planets -> Rejected | confirmed | Conzo, Moriconi & Correa Jr, 'Detection and characterization of the temperate super-earth Gliese 48 b'; v3 of 29 Oct 2026 is a 1 KB withdrawal: 'The authors are withdrawing this paper due to an error identified in the input dataset extraction and processing, w |
| HIP 88962 b | new_system -> Planets | confirmed | Boss, Butler, Teske et al. (10 authors), 11 Nov 2026. Table 1: P = 7055 (+688/-481) d, K = 94.9 (+5.2/-4.2) m/s, e = 0.718 (+0.032/-0.029), i = 91 (+22/-23) deg, Omega 210 deg; abstract: true mass 4.83 MJup, a = 6.15 +/- 0.5 au; K7V, 0.62 Msun, 27.3 pc. Xuan e **Corrections:** mass type: 'true mass' is honest only loosely: i = 91 +/- 22 deg, so the mass is Msini with a weak inclination constraint (exoplanet.eu lists the same 4.83 as both mass and msini) |
| HD 38973 b | new_system -> Planets (agent could not find the paper, verified=false) | confirmed_with_corrections | The paper exists: Errico, Wittenmyer, Horner, Carter & Wallace, 'HD 38973 b -- a cold Saturn orbiting a Sun-like star', arXiv:2605.21306, 20 May 2026 (AAT + HARPS RVs). P = 2733 (+210/-190) d, Mp sin i = 0.22 +/- 0.03 MJup, a = 3.91 (+0.21/-0.19) au, e = 0.23  **Corrections:** source: exoplanet.eu row only -> Errico et al. 2026, arXiv:2605.21306; 'new since September': the preprint is dated 20 May 2026, before the last literature pass; it was missed then, not published since; mass: 0.22 MJup is msini; the paper also gives a true-mass estimate 0.240 (+0.102/-0.040) MJup (a |
| 2MASS J19262435-1045398 b | new_system -> Planets (brown dwarf) | confirmed | Kalinowski, Albrecht, Marcussen, Winn et al. (8 authors), v2 1 Dec 2026, submitted to A&A. Table 1 column 2MASS J19262435-1045398: P = 175.47 +/- 0.12 d, e = 0.3150 +/- 0.0040, i = 26.69 (+0.92/-0.86) deg, K1 = 1.5913 km/s, M2 = 44.5 (+1.7/-1.6) MJup, a = 0.42 |
| GJ 1048 b | new_system -> Planets (wide brown dwarf, catalogue row only) | confirmed_with_corrections | Gizis, Kirkpatrick & Wilson 2001: 'a probable L1 companion to the nearby K2 dwarf GJ 1048 ... projected separation of 250 A.U. ... GJ 1048B may be a high-mass brown dwarf below the hydrogen-burning limit'. Seifahrt, Neuhauser & Mugrauer 2004 prove common prope **Corrections:** a_au: 250 au is a projected separation, not a semi-major axis; mass: 65 MJup is a model-dependent catalogue figure; the discovery paper says only that it 'may be' substellar. An L1 dwarf sits on the stellar/substellar boundary: whether it is a planet-tab brown dwarf or a Multi-stars star depends on  |
| LHS 5166 b | new_system -> Planets (wide brown dwarf, catalogue row only) | confirmed_with_corrections | Seifahrt, Mugrauer, Wiese & Neuhauser 2005, 'New brown dwarf companions to dM(e) stars': 'new astrometric and spectroscopic data to confirm two new M/L dwarf systems, G124-62 and LHS5166'. exoplanet.eu: mass 58 MJup, a 160 au, 18.69 pc, discovered 2005. **Corrections:** values: mass 58 MJup and separation 160 au are exoplanet.eu's; I confirmed the paper and the companion's existence from the abstract but did not read the numbers in the paper body; a_au: a projected separation |
| SCR J1214-2345 b | new_system -> Planets (catalogue row only) | confirmed_with_corrections | Scholz 2021 (RNAAS): SCR J1214-2345 B, G = 20.58, parallax 94.18 +/- 1.08 mas, 'was measured next (separation 3.5 arcsec) to the nearby M4.5 dwarf SCR J1214-2345' (parallax 92.89 +/- 0.03 mas, d = 10.77 pc); 'the faintest brown dwarf discovery made by Gaia so  **Corrections:** a_au: 370 -> about 38 au projected (3.5 arcsec x 10.77 pc; my arithmetic). The exoplanet.eu 370 au is ten times too large against the discovery paper; mass: 10 MJup is exoplanet.eu's; the discovery note gives no mass (it assumes a 0.5 Msun system total for an orbital-motion estimate). A T1 +/- 3 fie |
| TOI-4642 b | move Unconfirmed -> Planets (exoplanet.eu only, verified=false) | could_not_verify | exoplanet.eu lists TOI-4642 b as Confirmed (P 3.60224 d, R 0.1044 RJup, updated 2026-11-17). NASA: not in pscomppars; TOI-4642.01 is still TFOPWG 'PC' (rowupdate 2024-09-27). No arXiv paper has TOI-4642 in title or abstract. |
| TOI-5735 b | move Unconfirmed -> Planets (exoplanet.eu only, verified=false) | could_not_verify | exoplanet.eu lists TOI-5735 b as Confirmed (P 2.120816 d, R 0.0749 RJup, i 86.62, 'discovered 2025', updated 2026-11-17). NASA: not in pscomppars; TOI-5735.01 is still 'PC' (rowupdate 2025-02-14). No arXiv paper has TOI-5735 in title or abstract. |
| TOI-2540 c | move Unconfirmed -> Planets (exoplanet.eu only, verified=false) | could_not_verify | exoplanet.eu lists TOI-2540 c as Confirmed (P 22.081997 d, R 0.2043 RJup, updated 2026-11-17). NASA: pscomppars has only TOI-2540 b (Collier et al. 2026); TOI-2540.02 is TFOPWG 'APC' (ambiguous planet candidate, rowupdate 2024-09-17), not PC. **Corrections:** radius: exoplanet.eu gives c the identical radius it gives b (0.2043 RJup = 2.29 Re): possibly copied from b, though the TOI table's own value for .02 is 2.287 Re |
| TOI-4353 candidate P=2.93d | move Unconfirmed -> Rejected | confirmed | arXiv v3 (3 Aug 2026) abstract still says '13 new transit candidates of 0.7-2.0 Earth radii'. The repository README for the revision says 'eight small planet candidates (0.88-2.16 R_Earth, 1.96-7.35 d) survive every stage'. TIC 176797879 (TOI-4353) is absent f **Corrections:** arXiv comment: the on-file row says 'submitted to A&A'; arXiv and the README say The Astronomical Journal |
| EO Psc b | move Unconfirmed -> Rejected | confirmed | DR4 AstroSpectroSB2 (significance 15.2): P = 10.98357 +/- 0.00012 d, e = 0.0412 +/- 0.0023, i = 133.96 +/- 8.25 deg, a0 = 0.931 +/- 0.061 mas, K1 = 39.07 +/- 5.42 km/s, K2 = 47.49 +/- 6.58 km/s, 36 RVs for each component. nss_masses: m1 = 1.083 (0.489-2.536),  |
| EO Psc B | add -> Multi-stars (Stars in system 1 -> 2) | confirmed | Double-lined: K2 = 47.49 km/s measured from 28 good secondary RVs; m2 = 0.891 Msun (16-84%: 0.402-2.085), flux ratio 0.374 (0.263-0.474). A star on any reading. **Corrections:** a_au: 0.121 au is agent G's Kepler III derivation (stated as such), not a catalogue value |
| HD 109647 B | add -> Multi-stars (Stars in system 1 -> 2) | confirmed | DR4: host parallax 38.249 +/- 0.030 mas, G 8.277, pm (111.94, -20.42) mas/yr, RUWE 2.70; neighbour parallax 38.553 +/- 0.139 mas, G 12.175, BP-RP 2.965, pm (90.89, +20.01) mas/yr, RUWE 9.95. Separation 1.04 arcsec from the DR4 positions. DR3: the neighbour had |
| HD 127506 B | add -> Planets (brown dwarf) | confirmed_with_corrections | Archive AstroSpectroSB1 (significance 67): P = 2661.88 +/- 39.82 d, e = 0.6876 +/- 0.0064, i = 131.80 +/- 0.38 deg, a0 = 9.275 mas, K1 = 0.916 +/- 0.054 km/s; nss_masses m1 = 0.705, m2 = 0.048046 Msun (0.04500-0.05118) = 50.3 MJup (47.1-53.6). Archive OrbitalA **Corrections:** mass, 48.1 vs 50.3 MJup: both are real and neither agent misread: 48.1 MJup is the paper's value, tied to the astrometry-only OrbitalAlternative solution (P 2660 +/- 37); 50.3 MJup (47.1-53.6) is the archive's nss_masses value from the combined astrometric + spectroscopic solution (P 2661.9 +/- 39.8 |
| HD 207496 unseen stellar companion (DR4 orbit) | add -> Multi-stars | not_supported | The DR4 numbers are as the agent gives them: source 6356417496318028928, OrbitalAlternativeAcceleration, significance 143, P = 978.29 +/- 2.79 d, e = 0.4370 +/- 0.0099, i = 76.78 +/- 0.29 deg, a0 = 15.195 mas; nss_masses m1 = 0.517, m2 0.135-0.409 Msun. But th **Corrections:** action: add -> update: the companion is already on Multi-stars as 'HD 207496 Bb', added 2 Oct 2026 from the Gaia DR3 orbit of the same source id (P 1048.57 +/- 6.38 d, e 0.406, m2 >= 0.199 Msun). DR4 revises that row: P 1048.57 -> 978.29 +/- 2.79 d, e 0.406 -> 0.437, m2 lower bound 0.199 -> 0.135 Ms |
| beta Pic b-i (hypothetical moon) | add -> Exomoons (tier unlikely) | confirmed | Poon, Rein & Pham 2024 (Open J. Astrophys.): a moon of 'at least a Neptune-mass' (>~ 15 Me, moon/planet mass ratio >~ 6e-3) at 0.03-0.05 au (40-70 planet radii), period 3-7 weeks, could excite a ~60 deg obliquity; 'a nonzero obliquity detection of beta Pictori |
| HIP 79431 b | update on Planets: reclassified as a 31 MJup brown dwarf (stays on Planets) | confirmed_with_corrections | Xuan, Gan, Feng et al. (25 authors), 23 Nov 2026, submitted: 'HIP 79431B ... is a brown dwarf with a true mass of 31.32 (+8.46/-9.65) MJ on a nearly face-on orbit (i = 176.3 +0.7/-1.6 deg)'; P = 109.919 +/- 0.008 d, a = 0.358 au, e = 0.332 +/- 0.010; fitted Hi **Corrections:** status of the 31 MJup mass: one preprint using Hipparcos + Gaia DR2/DR3 catalogue astrometry with a large fitted jitter. Agent B reports that Gaia DR4's own RV-constrained fits of the epoch astrometry give 1.9-2.75 MJup at i = 72-92 deg, and Destriez et al. (2610.31006) prefer a second companion; I  |
| Upsilon Andromedae c and d (inclinations) | update on Planets: Gaia DR4 inclinations and true masses | confirmed_with_corrections | Archive RvConstrained: c P 241.257 d, e 0.2596, a0 0.0990 mas, i = 1.308945 rad = 75.00 deg; d P 1276.46 d, e 0.2986, a0 0.5351 mas, i = 1.769327 rad = 101.37 deg. Archive RvCombined: c i = 80.96 deg (+34.7/-36.5), d i = 104.86 deg (+9.0/-10.6). Paper text: Rv **Corrections:** RvConstrained inclinations: the agents' 75.0 deg (c) and 101.4 deg (d) are what the archive holds; the paper's text prints 85 and 121 deg for the same solution, with the same a0 values. Paper and archive disagree with each other, by 10 and 20 deg; the RvCombined numbers agree between the two; formal |

## Appendix B: Gaia DR4 candidates within 100 ly, by tier (verifier 2)


### strong (10)

| Host | ly | P (d) | Mass (M-Jup) | Mass type | Host on file | Binary check |
|---|---|---|---|---|---|---|
| HD 175224B | 40.28 | 1577.992 | 0.4618 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_resolved_pair: resolved bound neighbour 6637963425886794752 at 2.66 arcsec (32.9 au), this star is the |
| * sig CrB B | 73.98 | 932.2055 | 1.124 | m2_lower, MJup: 16th-percent | {"host_on_file": true, "host_rows": ["planetless_4plus:sig C | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| HD 18757 | 76.93 | 1804.346 | 2.111 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | double-star identifiers: ** KUI 11A, ** LDS 9142A, WDS J03042+6142A; m2_upper 913.7 MJup: a luminous stellar c |
| * h UMa B | 77.21 | 1074.436 | 0.8956 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | SIMBAD main id "* h UMa B" is a component of a multiple; double-star identifiers: ** STF 1351B, WDS J09315+630 |
| HIP 55052 | 77.4 | 990.2992 | 3.653 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 502.6 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| HD 199509 | 79.48 | 1946.929 | 3.439 | m2_lower, MJup: 16th-percent | {"host_on_file": true, "host_rows": ["multi_stars:HD 199509/ | workbook lists it in a multiple: multi_stars:HD 199509/HD 199509; multi_stars:HD 199509/HD 199509 B; m2_upper  |
| HD 307727A | 86.6 | 1559.126 | 0.4437 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_resolved_pair: resolved bound neighbour 5252255484159224192 at 3.97 arcsec (105.0 au), primary of pair |
| HD 208536 | 98.11 | 33.47233 | 4.791 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | gaia_source neighbour 1948237679900483968 at 2.0 arcsec (60 au projected), G 18.23, parallax None (within 15%  |
| 2MASS J04201642+3825492 | 98.13 | 804.6117 | 13.68 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 95.12 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| HD 221231 | 98.92 | 848.3896 | 1.661 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | double-star identifiers: ** HJ 5402A, WDS J23310-6905A; gaia_source neighbour 6387813329294043520 at 36.4 arcs |

### ambiguous (74)

| Host | ly | P (d) | Mass (M-Jup) | Mass type | Host on file | Binary check |
|---|---|---|---|---|---|---|
| G 272-61A | 8.8 | 1312.45 | 0.08868 | m2_lower, MJup: 16th-percent | {"host_on_file": true, "host_rows": ["multi_stars:GJ 65/GJ 6 | DR4 OrbitalAlternativeJerk: orbit plus long-term acceleration terms (an outer companion or a second signal); D |
| L 143-23 | 15.77 | 443 | 0.057 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga |  |
| V* AD Leo | 16.19 | 763 | 0.226 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | double-star identifiers: ** STF 1424C |
| G 254-29 | 17.14 | 467 | 0.081 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_acceleration_astro JerkColour, significance 5.024 (long-term acceleration: outer companion) |
| EGGR 180 | 18.0 | 2011.369 | 1.431 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | double-star identifiers: ** STI 2051B, WDS J04312+5858B; m2_upper 855.8 MJup: a luminous stellar companion is  |
| LP 368-128 | 20.74 | 1985.316 | 0.1213 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_acceleration_astro JerkColour, significance 13.43 (long-term acceleration: outer companion); m2_upper  |
| L 788-34 | 23.6 | 5152 | 0.77 | true mass, MJup, from Kervel | {"host_on_file": true, "host_rows": ["systems:GJ 4274"], "ho |  |
| G 258-33 | 24.93 | 1818 | 0.037 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga |  |
| L 499-56 | 25.02 | 142.4 | 0.435 | true mass, MJup, from Kervel | {"host_on_file": true, "host_rows": ["systems:GJ 4248"], "ho |  |
| V* V374 Peg | 29.68 | 461 | 0.261 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga |  |
| EGGR 41 | 30.66 | 403 | 0.38 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga |  |
| L 35-12 | 31.04 | 62.71 | 0.83 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga |  |
| PM J20502-3424 | 31.34 | 773 | 0.113 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga |  |
| LP 655-48 | 31.79 | 1114.415 | 0.4867 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 93.38 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| 2MASS J07003664+3157266 | 36.88 | 221.8959 | 3.709 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeJerk: orbit plus long-term acceleration terms (an outer companion or a second signal); d |
| BD+45 2247B | 38.57 | 1809.213 | 5.44 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_masses ORBITAL_M1 m2_lower = 133.3 MJup (stellar); DR4 OrbitalAlternativeAcceleration: orbit plus long |
| PM J22403-4931B | 38.86 | 275.175 | 0.8289 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| NAME L 362-29 BC | 40.12 | 716.849 | 1.518 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | SIMBAD main id "NAME L 362-29 BC" is a component of a multiple; double-star identifiers: ** ERO 1B, ** GKI 2,  |
| UPM J0838-2843 | 44.52 | 257.0467 | 2.434 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | SIMBAD object type **; double-star identifiers: ** TSN 147, WDS J08386-2843AB; DR4 RUWE 2.115; m2_upper 255.5  |
| G 44-43 | 45.5 | 1015.627 | 0.9792 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | double-star identifiers: ** LWR 10A, WDS J10523+0555A; DR4 RUWE 1.999; m2_upper 103.9 MJup: a luminous stellar |
| WT 795 | 46.39 | 436.4862 | 1.015 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 1.509; m2_upper 127.8 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| LP 593-68 | 47.69 | 2061.069 | 0.7968 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 99.76 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| LP 768-113 | 47.95 | 1335.321 | 0.2777 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 184.1 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| LP 845-23 | 50.07 | 92.82084 | 8.247 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 2.495; m2_upper 162.4 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| CD-33 13497B | 52.42 | 1117.511 | 0.4824 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | SIMBAD main id "CD-33 13497B" is a component of a multiple; double-star identifiers: ** JAO 6B, WDS J18432-332 |
| EGGR 199 | 53.35 | 1895.641 | 2.327 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 856.6 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| * alf Cir | 53.78 | 347.237 | 11.63 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | double-star identifiers: ** DUN 166A, WDS J14425-6459A; m2_upper 1660.0 MJup: a luminous stellar companion is  |
| G 261-23 | 55.42 | 1147.009 | 0.7667 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 99.64 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| WT 562 | 57.01 | 526.6181 | 0.3402 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 98.1 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| StKM 1-1049 | 58.13 | 76.66743 | 1.604 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 343.0 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| * tau01 Hya B | 59.03 | 484.8078 | 2.696 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | SIMBAD main id "* tau01 Hya B" is a component of a multiple; double-star identifiers: ** HJ 1167B, WDS J09291- |
| G 159-34 | 60.14 | 1792.188 | 1.65 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 159.9 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| HD 13579 | 60.62 | 1995.277 | 1.164 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | double-star identifiers: ** ENG 10A, WDS J02157+6740A; m2_upper 758.6 MJup: a luminous stellar companion is no |
| L 541-90 | 62.15 | 1720.414 | 5.757 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 3.157; m2_upper 196.2 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| HD 148653A | 63.02 | 82.98026 | 3.405 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| L 59-2 | 63.82 | 1661.178 | 2.838 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 1.833; m2_upper 273.1 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| L 714-88 | 64.07 | 1922.964 | 14.32 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 5.961; m2_upper 262.7 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| HD 180161 | 65.97 | 1904.935 | 0.6311 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 732.4 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| DENIS J082303.1-491201 | 67.21 | 248.344 | 13.8 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 176.9 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| SCR J1659-6958 | 67.65 | 914.766 | 2.37 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 3.458; m2_upper 122.9 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| G 99-10 | 68.87 | 100.1411 | 8.282 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | SIMBAD object type SB*; double-star identifiers: ** SKF 270A, WDS J05282+0258A; DR4 RUWE 1.463; m2_upper 294.1 |
| L 325-274 B | 68.94 | 256.8793 | 8.966 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| L 140-250 | 70.56 | 1603.597 | 1.315 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_resolved_pair: resolved bound neighbour 5250413836506964992 at 2.75 arcsec (59.5 au), primary of pair; |
| HD 13513B | 73.11 | 1781.35 | 0.9776 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_resolved_pair: resolved bound neighbour 4968258983641774208 at 3.73 arcsec (83.6 au), this star is the |
| HD 59468 | 73.3 | 76.33376 | 18.33 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 1.874; m2_upper 973.6 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| LSPM J0709+0800 | 75.27 | 1979.879 | 2.644 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 2.505; m2_upper 154.1 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| Wolf 237 | 75.72 | 1186.27 | 11.95 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_resolved_pair: resolved bound neighbour 196371544069479168 at 3.72 arcsec (84.4 au), primary of pair;  |
| TYC 3322-300-1 | 75.74 | 601.9509 | 6.469 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 3.614; m2_upper 489.3 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| LP 711-44 | 76.68 | 1006.774 | 3.554 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | double-star identifiers: WDS J03037-1251A; DR4 RUWE 2.407; m2_upper 279.6 MJup: a luminous stellar companion i |
| 2MASS J06595849+1717162 | 78.33 | 893.3988 | 14.79 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 181.4 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| HD 40397 | 78.66 | 1623.193 | 1.865 | m2_lower, MJup: 16th-percent | {"host_on_file": true, "host_rows": ["planetless_4plus:GJ 33 | double-star identifiers: ** A 322A, ** LDS 3684A, WDS J05584-0439A; workbook lists it in a multiple: planetles |
| 2MASS J20360316+1051295 | 80.22 | 769.0756 | 7.353 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 130.6 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| L 255-28 | 81.0 | 1170.803 | 0.6647 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 245.7 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| G 47-33 | 81.14 | 1723.289 | 2.696 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | double-star identifiers: ** LDS 6226A, WDS J09188+2647A; m2_upper 427.5 MJup: a luminous stellar companion is  |
| HD 78727 | 85.19 | 952.6308 | 6.529 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| HD 33632B | 86.11 | 220.1419 | 16.2 | m2_lower, MJup: 16th-percent | {"host_on_file": true, "host_rows": ["planetless_4plus:BD+37 | SIMBAD main id "HD 33632B" is a component of a multiple; double-star identifiers: ** SEI 105B, WDS J05133+3720 |
| LP 721-12 | 86.89 | 281.1448 | 3.847 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_resolved_pair: resolved bound neighbour 2952805860139696384 at 3.02 arcsec (80.3 au), primary of pair; |
| 2MASS J20175647+1114138 | 88.59 | 193.627 | 12.81 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 211.0 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| UCAC4 374-166946 | 88.91 | 596.0417 | 7.165 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| * 59 Dra | 89.9 | 28.52014 | 29.41 | minimum mass, MJup (SB1_M1:  | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 SB1 solution, P 28.52014 d, K1 1.675 km/s |
| UCAC4 427-010701 | 91.38 | 1043.058 | 2.932 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| G 8-52 | 91.47 | 677.1071 | 3.821 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 435.0 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| 2MASS J12492353-2035592 | 93.0 | 1259.851 | 2.404 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 328.3 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| UCAC4 670-055878 | 93.54 | 1749.796 | 1.73 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 96.5 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| LSPM J1703+2433 | 93.8 | 593.694 | 7.678 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_masses ORBITAL_M1 m2_lower = 128.7 MJup (stellar); DR4 OrbitalAlternativeMultiple: orbit plus long-ter |
| G 134-68 | 94.69 | 1003.681 | 5.027 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 2.652; m2_upper 222.5 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| MCC 149A | 95.92 | 42.19804 | 12.25 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| HD 224635 | 96.39 | 1761.038 | 2.172 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_masses PAIR_M1 m2 = 1157.0 MJup (stellar); DR4 nss_masses PAIR_M1 m2_lower = 1024.0 MJup (stellar); DR |
| 2MASS J05220819+3534089 | 96.48 | 545.781 | 9.326 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 111.4 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| G 176-59 | 96.52 | 20.14217 | 14.73 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_acceleration_astro JerkColour, significance 6.808 (long-term acceleration: outer companion); double-st |
| HD 33636 | 96.66 | 1650.355 | 6.277 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| LSPM J1507+7613 | 97.06 | 316.8366 | 1.462 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | double-star identifiers: ** LEP 72B, WDS J15079+7612B; m2_upper 291.0 MJup: a luminous stellar companion is no |
| HD 52265 | 97.65 | 73.11092 | 5.976 | m2_lower, MJup: 16th-percent | {"host_on_file": true, "host_rows": ["systems:HD 52265"], "h | m2_upper 1032.0 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| L 433-62 | 98.07 | 388.209 | 13.53 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 2.908; m2_upper 333.9 MJup: a luminous stellar companion is not excluded by the mass solution itself |

### unlikely (19)

| Host | ly | P (d) | Mass (M-Jup) | Mass type | Host on file | Binary check |
|---|---|---|---|---|---|---|
| Wolf 28 | 14.07 | 6.238435 | 10.24 | m2_lower, MJup: 16th-percent | {"host_on_file": true, "host_rows": ["systems:Van Maanen 2"] | DR4 OrbitalAlternativeJerk: orbit plus long-term acceleration terms (an outer companion or a second signal); m |
| L 100-115 | 21.21 | 4873 | 0.2 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_acceleration_astro JerkColour, significance 12.25 (long-term acceleration: outer companion) |
| Wolf 489 | 27.21 | 7737 | 1.0 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga |  |
| V* AP Col | 28.27 | 4374 | 0.3 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_acceleration_astro JerkColour, significance 11.37 (long-term acceleration: outer companion); double-st |
| LP 666-9 | 28.3 | 2239 | 0.3 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_acceleration_astro JerkColour, significance 12.43 (long-term acceleration: outer companion) |
| EGGR 246 | 29.68 | 2.038417 | 17.78 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 942.8 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| UPM J0815-2344 | 32.28 | 8919 | 0.3 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_acceleration_astro JerkColour, significance 5.731 (long-term acceleration: outer companion); DR4 nss_r |
| HD 75632B | 37.8 | 1.479303 | 22.1 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeJerk: orbit plus long-term acceleration terms (an outer companion or a second signal); D |
| VVV J141159.32-592045.7 | 47.01 | 10.61093 | 9.74 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 900.0 MJup: a luminous stellar companion is not excluded by the mass solution itself; gaia_source nei |
| G 98-7 | 47.74 | 4.902329 | 9.699 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| UPM J0850-2822 | 56.66 | 4.649743 | 9.16 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 177.7 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| PM J05434-3041 | 66.62 | 1564.675 | 2.144 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 SB2 solution, P 39.96822 d, K1 30.92 km/s; DR4 nss_masses ORBITAL_SB2 m2 = 363.5 MJup (stellar); DR4 nss_m |
| 2MASS J21235271-3908176 | 79.43 | 31.07259 | 17.99 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 SB2 solution, P 13.33301 d, K1 20.64 km/s; DR4 nss_masses SB2_M1 m2 = 301.8 MJup (stellar); DR4 nss_masses |
| G 120-37 | 82.19 | 2475.432 | 11.11 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 RUWE 6.102; m2_upper 203.6 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| LP 595-21 | 85.54 | 785.9177 | 1.413 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_acceleration_astro JerkColour, significance 7.526 (long-term acceleration: outer companion); double-st |
| LP 627-13 | 86.19 | 9.157586 | 12.66 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 155.8 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| CD-47 14002 | 92.49 | 448.1097 | 2.423 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 nss_acceleration_astro JerkColour, significance 11.66 (long-term acceleration: outer companion); m2_upper  |
| HD 348282 | 95.25 | 8.550662 | 22.45 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| G 245-25 | 98.77 | 965.0439 | 20.97 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | DR4 OrbitalAlternativeMultiple: orbit plus long-term acceleration terms (an outer companion or a second signal |

### exclude (14)

| Host | ly | P (d) | Mass (M-Jup) | Mass type | Host on file | Binary check |
|---|---|---|---|---|---|---|
| * eps Ind | 11.87 | 1.203769 | 21.79 | m2_lower, MJup: 16th-percent | {"host_on_file": true, "host_rows": ["systems:eps Ind A"], " | DR4 OrbitalAlternativeAcceleration: orbit plus long-term acceleration terms (an outer companion or a second si |
| * tau Cet | 11.91 | None | None | true mass, MJup, from Kervel | {"host_on_file": true, "host_rows": ["systems:tau Cet"], "ho | double-star identifiers: WDS J01441-1556A |
| * del Pav | 19.92 | 385.2 | 1.91 | true mass, MJup, from Kervel | {"host_on_file": true, "host_rows": ["systems:del Pav"], "ho |  |
| * bet Hyi | 24.4 | 379.1699 | 5.451 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 1496.0 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| * pi.03 Ori | 26.18 | 377.7 | 10.9 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | double-star identifiers: ** STT 560A, WDS J04498+0658A; m2_upper 1019.0 MJup: a luminous stellar companion is  |
| * del Eri | 29.7 | 349.7 | 7.4 | true mass, MJup, from Kervel | {"host_on_file": false, "host_rows": [], "host_matched_by_ga |  |
| L 88-59 | 31.71 | None | None |  | {"host_on_file": true, "host_rows": ["systems:Gaia DR3 46984 | candidate-table comment: SPURIOUS |
| G 85-52 | 39.67 | 1.715084 | 14.01 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 356.9 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| HD 76151 | 55.04 | 1.622017 | 26.19 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 1004.0 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| APMPM J0710-5704 | 55.74 | 256.0968 | 10.43 | m2_lower, MJup: 16th-percent | {"host_on_file": true, "host_rows": ["multi_stars:Gaia DR3 5 | SIMBAD object type **; double-star identifiers: ** TSN 140, WDS J07096-5704AB; workbook lists it in a multiple |
| Ross 1063 | 56.62 | 210.5686 | 16.08 | m2_lower, MJup: 16th-percent | {"host_on_file": true, "host_rows": ["multi_stars:Gaia DR3 2 | candidate-table comment: SB2; SIMBAD object type SB*; workbook lists it in a multiple: multi_stars:Gaia DR3 20 |
| LP 754-5 | 58.85 | 411.0637 | 4.787 | m2_lower, MJup: 16th-percent | {"host_on_file": true, "host_rows": ["multi_stars:Gaia DR3 4 | candidate-table comment: SB2; double-star identifiers: ** LDS 4824B, WDS J19573-1234B; workbook lists it in a  |
| HD 52711 | 61.84 | 1.910994 | 25.2 | m2_lower, MJup: 16th-percent | {"host_on_file": false, "host_rows": [], "host_matched_by_ga | m2_upper 1025.0 MJup: a luminous stellar companion is not excluded by the mass solution itself |
| * 54 Cas | 88.31 | None | None |  | {"host_on_file": true, "host_rows": ["systems:Gaia DR3 52213 | candidate-table comment: SPURIOUS |

## Appendix C: known planets, where one source is recommended (verifier 2)

| Planet | Take |
|---|---|
| HD 154345 b | gaiadr4.rv_combined_orbital_solutions: i = 93.31 +5.034/-5.189 deg |
| HD 190360 b | gaiadr4.rv_combined_orbital_solutions: i = 89.9 +21.42/-22.99 deg |
| bet Pic c | gaiadr4.rv_constrained_single_systems: i = 87.83 deg, 9.239 MJup |
| GJ 3021 b | gaiadr4.rv_combined_orbital_solutions: i = 97.3 +9.773/-8.83 deg |
| TYC 2187-512-1 b | gaiadr4.rv_combined_orbital_solutions: i = 87.02 +15.89/-16.85 deg |
| HD 70642 b | gaiadr4.rv_combined_orbital_solutions: i = 31.87 +1.563/-1.601 deg |
| HD 114386 b | gaiadr4.rv_constrained_single_systems: i = 119.7 deg, 1.438 MJup |
| HD 218566 b | gaiadr4.rv_combined_orbital_solutions: i = 63.93 +82.95/-46.28 deg |
| HD 10647 b | gaiadr4.rv_combined_orbital_solutions: i = 75.8 +16.03/-13.48 deg |
| HD 33564 b | gaiadr4.rv_constrained_single_systems: i = 116.0 deg, 9.484 MJup |
| HD 164922 b | gaiadr4.rv_combined_orbital_solutions: i = 98.46 +16.03/-18.65 deg |
| 14 Her b | Handley et al. 2026 (arXiv:2612.06266) Table 4: i = 139.6 +0.4/-0.5 deg, 7.44 +/- 0.22 MJup |
| ups And d | Lammers, Espinoza-Retamal & Winn 2026 (arXiv:2612.06296): i = 102 +7/-8 deg |
| GJ 3512 c | gaiadr4.rv_combined_orbital_solutions: i = 83.6 +3.8/-4.2 deg |
| HD 134987 b | gaiadr4.rv_constrained_multiple_systems: i = 58.39 deg, 1.815 MJup |
| HD 60532 c | gaiadr4.rv_combined_orbital_solutions: i = 74.4 +19.62/-12.48 deg |
| GJ 876 c | Handley et al. 2026 (arXiv:2612.06266) Table 4: i = 53.1 +/- 1.1 deg, 0.832 +/- 0.020 MJup |
| GJ 876 b | Handley et al. 2026 (arXiv:2612.06266) Table 4: i = 52.4 +1.0/-0.9 deg, 2.68 +/- 0.06 MJup |
| HD 113538 c | gaiadr4.rv_constrained_multiple_systems: i = 108.6 deg, 0.9991 MJup |
| GJ 317 b | Handley et al. 2026 (arXiv:2612.06266) Table 4: i = 76.4 +/- 3.2 deg, 1.91 +/- 0.04 MJup |
| HD 82943 c | Handley et al. 2026 (arXiv:2612.06266) Table 4: i = 18.6 +1.5/-1.3 deg, 5.11 +/- 0.42 MJup |
| HD 82943 b | Handley et al. 2026 (arXiv:2612.06266) Table 4: i = 22.2 +1.3/-1.2 deg, 4.10 +/- 0.24 MJup |
| HD 128311 b | Handley et al. 2026 (arXiv:2612.06266) Table 4: i = 76.1 +4.8/-4.7 deg, 1.95 +/- 0.14 MJup |
| HD 128311 c | Handley et al. 2026 (arXiv:2612.06266) Table 4: i = 79.1 +/- 1.7 deg, 3.27 +/- 0.09 MJup |

The other 83 rows are "do not write yet" or have no match on file; see `agent_output/V2.json`, `known_planet_updates`.
