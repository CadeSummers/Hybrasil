# TODO

Issues noticed while adding 55 Cnc g and drawing multi-star catalog systems
whole (23 September 2026). None of them was fixed in that change.

## Check up on new research (13 December 2026)

The exoplanet tabs go stale as releases come out. `major-upcoming-publications.md` lists
what is expected and when; the workbook's **Research log** tab says when each tab was last
researched. When a date below has passed, re-research the tabs it names from their
`Last researched` date onward (the December 2026 pass, `data/research_2026_12/`, is the
pattern: one brief, one agent per topic, report before writing), then update the log and
the markdown.

- **Monthly:** NASA Exoplanet Archive news (it is folding Gaia DR4 in through about Feb 2027),
  the TOI table, the Gaia DR4 papers list.
- **Jan 2027:** Roman coronagraph observations of nearby stars begin to appear; Terra
  Hunting status (25-26 Jan).
- **Mar 2027:** JWST Cycle 6 programme list.
- **Jul-Sep 2027:** TOIs from TESS sectors 115-116 (sky never observed before).
- **During 2027:** Gaia DR4's RV-constrained exoplanet orbits and SB2 orbit papers.
- **2028:** PLATO's first public data; Rubin DR1 (Jul-Nov).
- **Not before Dec 2030:** Gaia DR5.
- Not a trigger: Roman's microlensing planets (thousands of light years away).
- Still to do from the December 2026 pass: match Gaia DR4 into Known within 100ly and
  Planetless 4+ Stars, and the two black hole tabs (DR4 reports new dormant black holes).

### Left open by the December 2026 pass (`data/research_2026_12/REPORT.md`)

- **Upsilon Andromedae d's inclination.** Lammers et al. 2026 (arXiv:2612.06296) and four Gaia DR4
  fits put planet d at i = 100-105 deg; the featured system is drawn from Deitrick et al. 2015
  (24.55 deg, HST astrometry), and with it the mutual inclination the system is known for. The
  row is flagged; the built-in and `tests/test_upsilon_andromedae.py` are unchanged. Decide
  whether to redraw it.
- **Inclinations for 74 more planets on file** are in Gaia DR4, but its own fits disagree with
  each other for them (`agent_output/V2.json`, `known_planet_updates`). Only the 24 with one
  clear source were written. Revisit when the DR4 RV-constrained orbit papers appear (2027).
- **Four parameter updates not written** because the agent read them from garbled PDF text:
  HD 168009 b (refit), 51 Eri b (a 9.36 au, e 0.574, arXiv:2611.25120), LTT 1445 A b and c
  (arXiv:2611.17300). Re-read the PDFs. HD 48948 b/c/d waits on an erratum nobody has opened.
- **New hosts that are members of multiple stars have no Multi-stars rows.** Their Systems rows
  count the stars and name the companions in `System stars`; the companions are not drawn.
- **GJ 896 A b** was not recovered by Gaia DR4 (one sentence in arXiv:2612.15775). Flagged, kept.
- **HD 109647 b** is probably its host's new stellar companion (HD 109647 B, Gaia DR4). Flagged.
- **HD 127506 B** is named by this workbook: the Gaia paper calls it 'Known' and the older
  radial-velocity paper was not opened. Find its published designation.
- **The archive pull drops rows with no distance.** G 268-110 b and SPECULOOS-3 b were missed in
  September for that reason. Filter on parallax as well next time.
- **0.937285 R-earth is a copied default**, still on TOI-2427 c and HD 3651 B (fixed on
  TOI-4324 b; right for TOI-6662 b). Rejected candidates' GJ 275.2 Ab carries a template
  radius formula (`=3.22/...`) it has no source for.
- **SB9, WDS, ORB6 and the MSC could not be queried on 13 Dec 2026** (CDS was down). The
  Multi-stars research rests on Gaia DR4 and arXiv alone; retry the catalogues.
- **Exomoons:** nothing new was found that belongs on the tab; no row changed.
- **Six Gaia DR4 candidates were held back:** five whose host is a brown dwarf (2MASS
  J07003664+3157266, GJ 1001 BC, DENIS J082303.1-491201, 2MASS J20360316+1051295, GJ 3517),
  since a brown dwarf is a planet and cannot be a host row, and G 245-25 (100.12 ly). Decide
  how a planet round a starless brown dwarf is filed, with Luhman 16 and WISE J0336.
- [x] **A candidate tiered `unlikely` refutes nothing** (the owner, 15 Dec 2026): refuted is for
  a system whose every candidate is on Rejected candidates. The 17 Gaia DR4 hosts are ordinary
  stars in Nearby Stellar Motion again, their candidates kept, listed in the panel and not drawn
  (13 refuted systems, 507 drawn by default; 14 and 506 since GJ 518's candidate was rejected on 17 Dec).
- **EO Psc has no radial velocity on file**, so the new star pair has no motion arrow.
- **20 new host rows have no luminosity** (white dwarfs, late M dwarfs): no band is drawn there.

## Left open by the December 2026 verification (18 December 2026)

Corrected on 17 Dec (`data/corrections_2026_12/`); references and estimates done on 18 Dec (`data/references_2026_12/`).
Still open, the owner's list to come back to:

- [x] **20 hosts whose habitable-zone limits did not follow the formula the other 305 do** (Kopparapu 2013 with its
      erratum, from the L and Teff on file). Explained 18 Dec 2026: eleven were redone on 17 Dec (nine stale, and two
      whose luminosity was corrected); the rest are planet hosts that are companion stars, compared against their
      primary's temperature because the workbook holds no temperature for a companion. Their limits follow the same
      formula with the companion's own temperature (Proxima Cen 2900 K, GJ 667 C 3350 K, 16 Cyg B 5750 K,
      TOI-2267 B 2930 K, GJ 1177 B about 3980 K).
- [x] **61 Cyg b's row carried 61 Cyg A's luminosity and limits** (fixed 18 Dec 2026,
      `data/references_2026_12/fix_61_cyg_b.py`): now 61 Cyg B's own 0.085 L-sun and 4040 K, which the Multi-stars tab
      already held (Kervella et al. 2008).
- [ ] **`companion-host-temperatures`: the other companion hosts' temperatures are not on the planet tabs**, so their
      limits cannot be rechecked from the planet row alone; Multi-stars holds a temperature for some. To do: find each
      planet host that is a companion star, put its own temperature where the planet row can reach it (from
      Multi-stars where it is held, from the literature where not), and recheck its habitable-zone limits against it.
- [ ] **`unfulfilled-data`: the 28,870 cells the verification did not check** (the owner, 18 Dec 2026: likely data
      that is hard to find; left as it is for now): ages, metallicities and habitable-zone columns on some tabs;
      the papers behind 623 radial velocities; about 238 Wikipedia-sourced values; notes on the black hole tabs; most of
      the uncited biochemistry (`data/verification_2026_12/REPORT.md`, "Not checked").
- [x] **`pink-and-orange-border-data-reconciliation`: about 3,000 orange or pink borders missing or misplaced**, mostly Planetless 4+ Stars after a sort. The notes are
      right, and the info panel's estimates footnote reads the notes there, not the borders. Done 19 Dec 2026
      (`data/border_reconciliation_2026_12/`): on Planetless 4+ Stars 1,463 boxes taken off and 1,509 drawn or
      completed, none left over; three pink boxes on Multi-stars moved to the stars the Wikipedia sources tab lists;
      the boxes the Gaia DR4 insertions had cut on the two black hole tabs and on Sgr A* S-stars made whole. Left open
      by it:
  - [ ] **`star-tab-orange-border-reconciliation`: orange boxes are displaced on three star tabs too, and the notes
        there are not a record to move them by**: one star's note sits on many stars (Wolf 359's luminosity note on
        49 stars of Systems and of Known; Alpha Centauri's separation note on 39 cells of Multi-stars). Systems: 63
        noted INFERRED with no box, 72 boxed with no such note. Known: 79 and 81, and 18 boxes short of a side.
        Multi-stars: 114 and 134. Needs the owner's ruling or another record (a writer's log, an export from before
        the sort) before anything is marked.
  - [ ] **Boxed orange with no INFERRED note, and no record either way**: 63 cells on 9 rows of Nearest Black Hole
        Candidates; 58 `Distance from parent` cells on 100 Nearest Galaxies whose note opens CORRECTED; 11 on Planets,
        1 on Unconfirmed and 7 on Magnetars noted WEAK; 6 empty cells on Rejected candidates; one pink box on Known
        (Gl 725 B) the Wikipedia sources tab does not list.
  - [ ] **54 cells of Planetless 4+ Stars are boxed on a writer's record though their note lacks the word INFERRED**
        (26 `Drawing status`, 17 ORB6 separations, 7 `FLOOR -- WEAK` luminosities, 1 `WEAK: ASSUMED`, 3 re-derived
        on 17 Dec). `build_marks.py` reads that tab from its notes, so the estimates footnote leaves them out.
  - [ ] **14 brown dwarfs on the planet tabs carry their old star row's notes on the name cell**, and those notes
        quote "INFERRED", so `build_marks.py` lists the name itself as an estimate (GJ 570 G and eps Ind Ba read
        "Planet" in `object_marks.json`).
  - [ ] **`gs.get_borders()` fails on the whole of Planetless 4+ Stars** (httplib2's `DecodeRatioError`: over 10 MB
        at more than 100:1). `reconcile.py` reads it in row blocks; any other caller will hit the same error.
  - [ ] **The Research log's `Last changed` reads 19 Dec on the five tabs whose borders changed**, though no value
        did, and its `What changed` cells still describe the edit before. The owner's call whether a border-only
        edit counts.
- [ ] **`sulfuric-acid-estimate-reconciliation`: sulfuric acid below 1 bar** (the owner, 19 Dec 2026: a
      reconciliation for later, not a decision to make now). Marked as an estimate, not replaced. A Clausius-Clapeyron
      line through the CRC and Sax points gives 254 and 309 C against the 230 and 290 C on file. Source S12 on Sources
      for Solvent Chemistry is the datasheet for *spent* acid and gives no melting point. To do: reconcile the two
      estimates against a published vapour-pressure curve, and keep or replace the values on file.
- [x] **`SETTLED` in `build_object_sources.py`** names only a few of the values corrected on 17 Dec, so a source that now
      agrees may still read "Gives a different value" (one planet does). Done 19 Dec 2026: five labels settled
      (ksi UMa D's mass, Proxima Centauri b in both built-in systems, and the two Gaia DR4 candidates their authors
      withdrew); 102 still read it, and `tests/test_object_sources.py::TestWhatStillDiffers` holds each to its row.
      Left open by it:
  - [x] **Proxima Cen c's distance on Unconfirmed is still 4.344 ly** against Gaia DR3's 4.2465; the Multi-stars
        and BLC1 cells were corrected on 17 Dec and this one was not. Done 19 Dec 2026
        (`data/gaia_bh1_bh3_and_proxima_2026_12/`): 4.2465 ly, and on Proxima Cen b and d on the Planets tab too, which
        held the same 4.344. The owner named c; b and d were corrected with it so the three agree. The column is a
        formula that looks the host system (alf Cen A) up on Systems, so these three cells hold a value now and each
        formula is kept in that directory's log.
  - [ ] **ksi UMa D**: Wright et al. 2013 reads `Discovery`, though its 14 to 38 M-Jup differs from the 41.9 on file.
  - [ ] **M15** on the candidates tab: 100 M-sun on file is under the source's upper limit of 980, yet the label says
        the source differs; what was compared is not on record.
  - [ ] **26 labels on Rejected candidates** read "Gives a different value" for the paper that refutes the candidate,
        which the tab agrees with. One rule would relabel them; no panel draws that tab.
- [x] Gaia DR4's 23 new black holes, and its 29 uncertain candidates: added 18 Dec 2026 (see Black Holes below).

### What to do next, in suggested order (18 December 2026)

Everything above and the three Gaia DR4 items under Black Holes are still open. The order suggested when PRs #49, #50
and #51 merged, with what the owner ruled on each on 19 Dec 2026:

- [x] **First: `pink-and-orange-border-data-reconciliation`** (above). Mechanical, keyed on names, and it removes the
      largest count of marks known to be wrong. The owner, 19 Dec 2026: fix it; the notes are right, so the borders
      follow the notes. Done the same day, where the notes are a record; three star tabs are not
      (`star-tab-orange-border-reconciliation`, above).
- [x] **Then: the `SETTLED` list** (above) **and the microlensing black hole of arXiv:2612.06217** (Black Holes below).
      Both are small and each closes an inconsistency a reader can see. The owner, 19 Dec 2026: fix the list, add the
      black hole. Both done the same day.
- [ ] **Later: `sulfuric-acid-estimate-reconciliation`** (above). The owner, 19 Dec 2026: not decided now; the 230 and
      290 C estimates stay on file, marked as estimates, until the reconciliation is done.
- [x] **A candidate's info panel names the wrong tab.** A Gaia DR4 candidate's panel (Gaia-BHOI-099) read
      "100 Nearest Black Holes" as its dataset, though the row is on Nearest Black Hole Candidates. Seen on 18 Dec 2026.
      The owner, 19 Dec 2026: resolve it. Done the same day: the link named the first tab passed for any row added
      since the verification, so all 29 Gaia DR4 candidates read it. `object_sources.add()` takes the row's own tab
      now, from the black hole, pulsar, burst and stellar motion views and the planet loader.
- [x] **A browser test that failed once in CI**: `test_picking_the_pulsar_view_opens_on_the_golden_record` put its mark
      23 px off centre on PR #50's first run (limit 2 px), then passed on the rerun and locally on the same commit.
      Likely timing. The owner, 19 Dec 2026: not an issue; if it fails again, come back to it (make the test wait for
      the flight to finish).
- [ ] **PR #48 (the MCP connector)**: rebased onto `main` on 19 Dec 2026 and no longer in conflict. One test fails
      after the rebase: the Sgr A* Cluster's facts file is 141,253 characters against the test's limit of 75,000, since
      every star now carries its sources (#49, #51). The owner, 19 Dec 2026: leave the pull request as it is for now.
- [ ] **Open, and not part of this order**: `companion-host-temperatures` and
      `star-tab-orange-border-reconciliation` (above); `gaia-dr4-companion-spectral-types` and
      `gaia-dr4-microlensing-candidates` (Black Holes below). `gaia-bh1-bh3-dr4-reconciliation` was done on 19 Dec.
- [ ] **Parked, and not part of this order**: `unfulfilled-data` (above); black hole validation, the burst redshifts
      and citations, the unverified pulsar and magnetar inputs, and Andromeda XVI's vector (their own sections below).

## Filters that do not span their tab (9 October 2026)

A sort through a tab's basic filter moves only the filter's columns. On 9 Oct 2026 a sort of Planetless 4+ Stars
(filter A:BL of A:BT) left BM:BT behind, and every row carried another star's periastron epoch, position, barycentre
and drawing status until `data/star_counts/realign_planetless_sort.py` put them back. Systems and Multi-stars were
sorted the same day and came through whole, because their filters span every column.

- [x] **Planetless 4+ Stars and Planets filters widened to every column** (9 Oct 2026, `data/star_counts/widen_filters.py`,
  workbook `hy-brasil-20261009-1334`): A:BT and A:AQ, sort order and every cell unchanged. A column added to
  either tab later must go inside the filter too.
- [ ] Check five solvent tabs the same way, and widen any whose filter stops short of used columns: Solvent
  Compatibility Matrix, Vehicle & Redox Requirements, Molecular Currency Assessment, Cosmic Occurrence, Liquid
  Range vs Pressure. Their filters cover only part of a 26-column grid.

## Brown dwarf / red dwarf watch list (7 October 2026)

A star fuses protium, or once did; a brown dwarf is a planet
(`docs/hybrasil-instructions.md` section 6). These objects sit at the
hydrogen-burning limit, about 0.075 M_sun and M7.5-L1, and were kept as stars
when the brown dwarfs were migrated to the planet tabs
(`data/star_counts/migrate_bds.py`). Watch them: a lithium test, a dynamical
mass, or the authors calling one a brown dwarf would make it a planet, and its
system's star count would drop.

- **TVLM 513-46546** (Systems, 0.07 M_sun, M8.5 V): a single host.
- **GJ 569 Ba** (Planetless, 0.07, M8.5 V); its partner Bb is a planet now.
- **GJ 9829 D** (Planetless, 0.1 M_sun but class L1).

Settled 9 Oct 2026 by a literature check (`data/star_counts/settle_watch_list.py`, S&P "WATCH LIST SETTLED BY THE
LITERATURE"):

- **GJ 310.1 Bb is a planet.** It is HD 72946 B, a brown dwarf of 72.4 +/- 1.6 M_Jup and type L5 (Maire et al.
  2020); on Planets round GJ 310.1 Ba.
- **GJ 275.2 Ab is rejected.** It rests on one preliminary 1981 astrometric orbit whose 0.94 yr period sits on the
  parallax's, and Gaia DR3 and two imaging surveys see nothing. It is on Rejected candidates now.
- **HR 1099 Bb is a star.** Its only paper (Tokovinin & Gorynya 2001) gives a minimum mass of 0.07 and types it M.
  Gaia DR3 (RUWE 1.03, constant RV) doubts the orbit itself.
- **GJ 747.2 Bb is a star.** It is hollow, with an assumed mass; nothing but Gaia's RUWE 5.3 for B detects it.

Possible brown dwarfs, flagged 9 Oct 2026 (`fill_missing_lum.py`). These are hollow companions whose assumed mass
(the typical-companion rule's, `infer.py`) is at or below the last mass the Pecaut & Mamajek dwarf sequence
tabulates: **L2V, 0.075 M_sun, log L -3.82**. That row is the baseline. Each takes that row's L, 1.51e-4 L_sun, as
a floor, which is an upper bound if it is a brown dwarf. They stay stars under section 6 for now (owner's decision):

- 2MASS J15472982-2755121 Cb 0.039, ADS 9982 Cb 0.033, 1 Hya Cb 0.039, GJ 3725 Cb 0.066;
- GJ 747.2 Bb 0.072, BD+37 1091 Bb 0.075, CD-52 2036 Bb 0.075.

Settled 7 Oct 2026 and off the list:

- **VHS J125601.92-125723.9 A and B are planets.** Dupuy et al. 2023 give
  74 +/- 4 M_Jup each and call them "possibly brown dwarfs"; no source says
  either fuses hydrogen, and section 6 files the undecided as planets. B is on
  Planets round A, A fills the host columns, the system has no star
  (`data/star_counts/migrate_vhs1256.py`).
- **ksi UMa Bb is a star.** Fuhrmann 2008 make it an ordinary M dwarf of
  0.14 M_sun at i ~ 15 deg; Fuhrmann et al. 2016 suggest a white dwarf from
  Ba's barium. Role, mass and inclination rewritten, barycentres and ksi UMa
  D's period re-derived (`data/star_counts/fix_ksi_uma_bb.py`).

Not on the list, but kept as stars for the same want of evidence: the hollow
companions 2MASS J15472982-2755121 Cb, ADS 9982 Cb, 1 Hya Cb, GJ 3725 Cb and
BD+37 1091 Bb. Their low masses are the typical-companion rule's assumption
(0.3 x the primary's, `data/four_plus_stars/infer.py`), not a measurement.

Found on the way, left alone: alf Gem AB's mass reads 4.93 M_sun against its
pair's 4.94 (A 2.76 + B 2.18), from before the migration; Castor's built-in
copies the cell. The Known within 100ly tab was not touched: its typed counts
(e.g. eps Ind A and HD 3651, 1 confirmed planet each) predate the brown dwarfs'
move to Planets.

## Viewer

- **Play over a long span still whirls the inner bodies (12 December 2026).** A
  span now plays for up to 90 s (`animation.play_seconds()`), which is enough
  where the longest orbit is a few hundred of the shortest and not where it is
  millions. Counted over the snapshot, 488 systems with spans: 157 spans reach
  the cap, and at 90 s the quickest body still turns
  - over 1,000 times a second in 62 (sig CrB: 3 million; 55 Cancri's star span:
    234,000; Upsilon Andromedae's: 15,000; Castor's: 2,300),
  - 100 to 1,000 in 33, 10 to 100 in 41 (55 Cancri's planet span: 84; Alpha
    Centauri: 63; the Solar System, Eris over Mercury: 26),
  - under 10 in 21 (Upsilon Andromedae's planet span: 3).
  No run time fixes the first group. An idea, not decided: a body turning faster
  than a few times a second stops being drawn as a moving marker (its orbit ring
  is what the blur would be) and the menu row says which bodies that is.

- **Phone layout (12 December 2026): the playback dock and the fit to the window,
  still open.** See `docs/architecture/three-renderer.md`, "The dock" and "Fitting
  the window".
  - **Not seen on a real phone.** Checked in headless Chromium at 390x844, 360x740
    and 844x390 only. A phone browser's moving toolbars (`dvh`), notch insets
    (`env(safe-area-inset-*)`) and emoji widths are untested.
  - **A phone on its side frames a system small.** The Solar System's outermost
    orbit takes about a third of the window's height at 844x390: `fitDistance()`
    stands back by what the bar and the dock take, which there is nearly half the
    height.
  - **A long reference-arrow label runs off the left edge** of an upright phone
    ("Galactic Center: 26,670 Light Years / ..." in the Solar System).
  - More Modeled Systems' type buttons and rows still act on `mousedown`, on
    purpose (the search box keeps its focus); a tap fires it. Toolbar buttons
    are 34 px tall on a phone, not the 36 first planned.
  - Why Play was once not shown at all on the owner's phone was never written
    down; the dock is over every panel now, which covers the likeliest cause (the
    info panel drawn over the toolbar).

- **In the Plotly viewer, a moon's orbit ellipse stays where its planet
  started.** The three.js viewer (the default) moves it with the planet since
  26 September 2026. See rule 5 in `docs/architecture/three-renderer.md`.
  - Plotly frames only update marker traces. Carrying the ellipse would mean
    either putting every moon orbit in every frame (the Solar System: 7 moons
    × 120 frames × 360 points) or restyling it per frame.
  - Either way, it has to go through `updateSceneVisibility()`'s cached
    geometry (`zoom-and-visibility.md`).
  - The trace already carries `meta.follows`, naming its planet.
  - **Solvent bands likewise** (three.js since 8 October 2026). A band's
    trace already carries `meta.body`, its star's marker label. Bands are
    meshes, and frames writing to them by index are how the torus bug
    happened, so any fix must keep the `test_system_switch.py` hazard tests
    meaningful.

- **The Plotly viewer throws a JavaScript error on every system switch.**
  `TypeError: Cannot read properties of undefined (reading '18')`, from
  `prepareFn` inside Plotly's animation code (`plotly-3.4.0.min.js`). Seen
  switching solar → alpha-centauri → 55-cancri → solar → trappist-1 with
  `--renderer plotly`. The code before the change throws the same error, so
  it is not new. The band flat-disc tests still pass through it.
  - The likely suspect is an `animate` call still pending against the
    previous system's traces. That is the same family as the torus-of-beads
    bug in `CLAUDE.md`, so read that section before touching it.
  - The three.js viewer does not throw.

- **Low priority: three things to verify in the combined-flux bands and the 3D
  heatmap** (25 November 2026). None is known to be wrong; each is an
  assumption or a gap worth a look later. See "More than one star" in
  `docs/architecture/solvent-bands.md`.
  - **Shadowing.** One star eclipsing another is not modelled: every star
    lights every point as though nothing stood between them
    (`mechanics/combined_flux.py`). Check how much a band or shell would change
    in the tightest pairs (Castor's spectroscopic binaries), and whether that
    is worth drawing.
  - **One albedo and greenhouse for all light.** Each star keeps its own
    colour factor, but the slider albedo and greenhouse offset apply to the
    summed light. The Kopparapu colour factor was fitted for single stars, so
    summing colour-weighted fluxes is an approximation. Check it against the
    literature on habitable zones in binaries, a G star with a red dwarf
    companion in particular.
  - **Unequal-star tests.** `tests/test_combined_flux.py` covers unequal stars
    only through the built-in systems (Alpha Centauri, Castor). Add a
    synthetic G star plus red dwarf, and a case of three or more nearby stars,
    in 2D and in the shells.
- [ ] **A stale systems list for up to an hour after a deploy** (opened 1 Dec 2026). Not urgent: it
  clears itself, and an hour's wait is accepted for now.
  - **What was seen.** After the Galaxies deploy (#23), hybrasil.app in a regular window showed the
    Galaxies System Type with "Search 0 systems" and "No systems of this type yet". An incognito
    window showed Nearest Galaxies. Screenshot: `tests/screenshots/galaxies not appearing.png`.
  - **Why.** Cloudflare serves the page with `max-age=0, must-revalidate`, so a browser always
    gets the newest one. Everything under `/api/` (the systems list and every scene) is served
    with `max-age=3600`, from `HEADERS` in `hybrasil/web/static_site.py`. A browser that visited
    in the hour before a deploy pairs the new page with its cached old list. Incognito starts
    with an empty cache.
  - **The same hazard for scenes.** A cached old scene can be drawn by a new page after any
    deploy that changes the scene format. Not seen yet; it follows from the same header.
  - **Option 1, revalidate `/api/*` every time.** Change that header to
    `max-age=0, must-revalidate`. The systems list already carries an ETag, so an unchanged file
    costs a short "not modified" reply and no download. One line and a test
    (`tests/test_static_site.py`). Recommended.
  - **Option 2, stamp each build.** Put a build hash on the list and scene URLs
    (`systems.json?v=abc123`), then cache them for as long as wanted. Repeat visits make no
    requests at all. Touches the page builder (`app_page`'s `index_url`), each index entry's
    `url` and the tests.
  - **Neither option affects the arrival map fade.** The page decides to play it from the
    navigation type (`_INTRO_PICK` in `viz/three_viewer.py`), not from anything cached, and the
    maps are under `/intro/` with their own one-day header. Under option 1 a repeat visitor's
    browser makes one short round trip each for the list and the scene, inside the map's 1.5 s
    hold. Read from the code, not timed against the live site.
  - **Until then, to force it:** clear cached files for hybrasil.app, or reload with DevTools
    open and "Disable cache" ticked.

## Unconfirmed-candidate search: finished 27 September 2026, follow-ups

The search is complete; see [`unconfirmed_search.md`](unconfirmed_search.md) §8 and
`data/unconfirmed_search/run2/`. What it left:

- **Confirmed-tab errors: the plainly wrong ones are fixed** (27 Sep 2026, run 3;
  `hy-brasil-20260927-1700`, S&P lines 5055-5182; records in `data/unconfirmed_search/run3/`).
  Nine refuted rows moved to Rejected, 20 orbit rows corrected, 7 distances resolved, 43 star
  rows added to Multi-stars (GJ 65 B and 61 Cyg B among them), six planets added, Gaia ids
  fixed. What is left from `unconfirmed_search.md` section 8.4 is the judgement calls:
  - ~~contested planets (26)~~ **done 28 Sep 2026** (run 5, `hy-brasil-20260928-1315`, S&P 5213-5272;
    `unconfirmed_search.md` §8.5): 11 moved to Unconfirmed as `ambiguous`, 15 kept with a flags note;
  - ~~brown dwarfs by true mass~~ (Feng 2022): HD 111232 c, HD 153557 d, GJ 676 A c stay on Planets. Since
    7 Oct 2026 a brown dwarf is a planet (`docs/hybrasil-instructions.md` §6), so 13 MJ removes nothing;
    the reverse migration of brown-dwarf "stars" is in `data/star_counts/README.md`;
  - **HD 8326, GJ 9689, TOI-1801 lie just beyond 100 ly** (and HIP 86221 probably). Kept
    and flagged in their distance notes by the owner's decision; 7 CMa and gam Cep keep
    Hipparcos distances because Gaia's are perturbed.
  - **Incidental finds, recorded not fixed**, in each run-3 agent's JSON: GJ 86's age
    (11.3 vs ~2.7 Gyr), 61 Cyg A's [Fe/H] sign, host masses for gam Cep, HD 150706,
    HD 27442 and HD 204941, the 14 Her b / GJ 3929 b hybrids, GJ 65's RUWE-12 distance,
    and Feng 2025's corrections to other Feng 2022 companions.
- **Systems-tab gaps filled** (27 Sep 2026, run 4; `hy-brasil-20260927-1851`, S&P 5183-5212;
  `data/unconfirmed_search/run4/`): Stellar Class, Host mass, Effective temp, Luminosity class and
  Host luminosity now have 0 blanks across 427 rows. Follow-ups the research turned up, not yet done:
  - ~~**DE CVn** is a WD + M3V pair with a circumbinary planet but has one star and no Multi-stars rows;
    its luminosity (0.0172) is the pair's, beside the white dwarf's 8000 K, so the star-colour factor is off.~~
    Done 28 Sep 2026, run 7 (`unconfirmed_search.md` §8.7): Multi-stars rows DE CVn A (WD) and B (M3 V).
  - **RR Cae b's host luminosity** (Unconfirmed H) is the white dwarf's alone (0.000655), though the
    planet is circumbinary and RR Cae B is 6x brighter; DE CVn b's carries the pair's. Pick one rule.
  - **Six UPM/LSPM/SCR/LHS stars** have only a photometric type (`~M4`, Sebastian et al. 2021); no
    spectroscopic type is published.
  - **GJ 667 A and HIP 86221** Teff come from blended A+B light (low confidence).
  - Recorded, not fixed: LAWD 37's 7600 K (sources give 7880-8062), WD 2105-820's age (progenitor
    lifetime, not total), WD 2149+021's class text, GJ 237's planet host should read GJ 237 B, GJ 65's
    class is just "M" (M5.5 V published), psi1 Dra A's Gaia id (1651268660203160448) is missing.
- [x] **Tschudi 2026's 11 false positives: none is on file** (13 Dec 2026). The tables were opened
  (TOI-785.01, 789.02, 864.01, 1738.01, 4567.02, 5775.01, 6408.01, 7281.01, 5311.01, 5575.01,
  6524.01); nothing to move. The survey's v2.0 revision has since dropped one of its own new
  candidates that IS on file (TOI-4353's 2.93 d signal): it is flagged on Unconfirmed and moves
  to Rejected candidates once the revised paper is out.
- [x] **Van Maanen 2 b went to Rejected candidates** (13 Dec 2026): Gaia DR4 removes the
  proper-motion anomaly. DR4's own 6.2 d candidate for the star is a separate Unconfirmed row,
  tiered `unlikely`.
- **GD 140 b stays `ambiguous`**: Kervella 2022 finds its anomaly at S/N 3.5, the HGCA at
  1.5 sigma, and Gaia DR4 has no orbit or acceleration solution for it (mild evidence against).
- **Keep it current** (§5.6): re-pull the TOI table whenever the tab is revisited, and
  watch for Gaia DR4 (December 2026).

## Known within 100ly (reference tab, added 28 Sep 2026)

- **Classify the unplotted objects.** Nearby Stellar Motion draws the tab's ~10,200 unplotted rows as one purple
  "Unclassified" layer (`star_motion.UNCLASSIFIED_COLOUR`, behind the ✚ Known within 100 ly button), because
  their `Stellar Class` / `Luminosity class` cells are blank. The data needed to classify them is to hand:
  - SIMBAD spectral types, already fetched for most of them in
    `data/known_within_100ly/kinematics/cat/simbad_*.json` (`sp_type`, `otype`);
  - Gaia DR3 G and BP-RP.

  Once classified, draw each object in its class colour (`spectral_kind()`), in the class groups.
- **Motion columns** (8 Oct 2026, `data/known_within_100ly/kinematics/`; `status.py` says where it stands):
  - **Done:** the bulk Gaia DR3 + SIMBAD pass filled 10,206 rows. 30 literature batches then added 438 RVs and 20 PMs.
  - **Left:** 2,881 rows still have no RV.
    - K031–K033 (the faintest, ~300 rows) await a decision. Yield fell to 1–7 RVs per 100 by K021.
    - Review the decisions in `kinematics/LEDGER.md` ("For the user's judgement"), in particular:
      - blended components: the bulk pass kept Gaia's combined-light RVs, but the agents held them back;
      - DESI DR1's 3–6 km/s offset for late-M dwarfs, and Hsu 2026 (JWST) reading 5–7 km/s low;
      - the misnamed or duplicate rows the agents found (GJ 4378 B, GJ 257 A, GJ 10108 B, GJ 11905 A /
        GJ 11906 B, ...).
- **Tab membership review:** later batches were mostly anonymous G ≈ 19.5–21 Gaia sources toward the bulge
  (RA 255–300°). Many are probably spurious parallaxes rather than objects within 100 ly (e.g. GJ 12699,
  GJ 12151).
  - **Flagged 9 Oct 2026, not cut** (`data/existence/`): 689 objects only Gaia DR3 lists. They have no SIMBAD
    entry and no CNS5 row, and every one has `fidelity_v2` < 0.05. Their `Existence` cell reads
    `unconfirmed: only cited in Gaia DR3`, and the view draws them aquamarine.
  - Open: remove them from the tab (or set them aside) if the owner decides they are not within 100 ly.
    72 more rows have `fidelity_v2` < 0.5 but are listed by SIMBAD or CNS5; they stay purple.
- **Winters et al. 2026 (ApJ 1004, 224) Table 5:** machine-readable only, not yet on VizieR. It holds weighted-mean
  RVs for 15 pc M dwarfs that would improve or add a few rows (GJ 11218 B, GJ 12566, GJ 10537, GJ 10690,
  G 161-7, LP 12-382).

- **Reconcile the tab with what the app plots.** `data/known_within_100ly/` built it from
  `data/Nearby stars within 100 light years.xlsx`; S&P rows 5311-5337 carry the method.
  - **Plotted but not on the tab (38):** the file has no separate entry for them. Decide per
    object: add a row, or record why none exists.
    - Just past 100 ly on Gaia DR3's parallax (Systems says 100.09-100.76 ly): TOI-1801, GJ 9689, HD 8326,
      and LP 375-24, TOI-1801's companion. The Systems tab keeps them; the file's parallax cut drops them.
      Settle one boundary rule for both.
    - Not in Gaia DR3 or CNS5 as a separate source: nu Oct A, and 33 companions, mostly
      unresolved from their primary: alf Cen B, HD 180617 B, LTT 1445 C, LTT 1445 B, GJ 667 B, HD 238090 B, tau Boo B, HD 190360 B, HD 153557 C, HD 149806 B, GJ 900 C, GJ 900 B, RR Cae B, LTT 3780 B, TOI-1450 B, TOI-4336 C, TOI-4336 B, HD 207496 B, HD 199509 B, HD 134606 B, HD 134606 C, GJ 3473 B, HIP 86221 B, HIP 86221 C, GJ 773 Bb, HIP 55507 B, gam Cep B, nu Oct B, HD 19994 B, HD 19994 C, Ross 458 B, TOI-2267 B, DE CVn B.
  - **Matched without a Gaia id (37):** each row's `Gaia DR3 source_id` is blank or disagrees with the file,
    so the match rests on something weaker. Confirm each, then write the Gaia id (or CNS5 id) onto its
    Systems / Multi-stars row so the next rebuild matches it directly.
    - By position (RA/Dec carried to J2016 with the row's proper motion): eps Ind A, G 264-012, TOI-1450 A, TOI-4336 A, psi1 Dra A, BD-210397.
    - By name (GJ + component, or 'Sun'): Sun, Gl 725 B, GJ 15 B, GJ 896 B, GJ 667 C, GJ 414 B, GJ 720 B, GJ 676 B, GJ 3021 B, GJ 9714 B.
    - By SIMBAD identifiers: Proxima Cen, alf Cen A, GJ 667 A, HD 62509, HD 115404 B, HD 140901 B, HD 153557 B, HD 189733 B, alf Ari, alf Tau, 16 Cyg B, 16 Cyg C, HD 18143 C, HD 18143 B, psi1 Dra B, HD 39855 B, G 229-20 B, G 229-20 A, HD 155918 B, HIP 86221, HD 75289 B.
    - Unresolved CNS5 entries took the primary: alf Cen A = 'GJ 559 AB', GJ 667 A = 'GJ 667 AB', so B has no
      row of its own.

## Planetless 4+ Stars (reference tab, added 28 Sep 2026; first named "4+ Stars only")

- **Class and luminosity: filled 29 Sep 2026** (`data/four_plus_stars/fill.py`): 26 published,
  280 inferred from the Pecaut & Mamajek dwarf sequence (orange), 44 blank with a note saying why.
  Left to do:
  - ~~The 44 blanks~~ filled 9 Oct 2026, with the rest of the stars that drew no band. The seven evolved stars
    were split from combined light, and only ksi UMa Bb, GJ 2130 C, GJ 187.2 Ab and HR 1099 Bb are still blank
    here. See "Stars with no luminosity" below.
- **Disputed classes: corrected 29 Sep 2026** (`data/four_plus_stars/classes.py`, S&P 5382–5392).
  Capella A/B → G8III/G0III, GJ 275.2 Ba/Bb → DA, HR 2158 C → F9V, alf2 Lib Ba → F4V; GJ 275.2 Ab's
  'DA' withdrawn (unseen companion). HR 1099 Aa/Ab classes and luminosities swapped, MSC masses kept.
  The Luminosity class formula is now case-sensitive on all three tabs (`dM1` read "White dwarf").
  Left to do:
  - alf Leo Ab reads "No luminosity class"; check what the companion is. (ksi UMa Bb's `WD?`
    was settled 7 Oct 2026: a star, M dwarf or white dwarf; see the watch list.)
  - GJ 275.2 Ba's MSC mass is 0.8 Msun; Limoges 2015 and Holberg 2016 give 0.50–0.63 per
    component. The MSC masses were left alone.
  - GJ 275.2 Aa (G 107-69, M4.0 V) reads 0.19 Msun (MSC); Winters et al. 2021 give 0.147 +/- 0.014. Left alone
    (9 Oct 2026).
  - Teff, age and [Fe/H] are still blank.
- **Planet hosts off the list.** psi1 Dra and GJ 896 (both 4+ systems) were removed because they
  host planets on file; if they are wanted as 4+ systems too, they belong on Multi-stars.
- **Reconcile with Multi-stars.** Systems on both tabs model them differently. Decide which is
  current and carry it across.
- **Draw them.** Castor is drawn (featured, 30 Sep 2026): `orbits.py` added periastron epochs, RA/Dec and
  barycentres to the whole tab, `castor.py` completed Castor from the literature, and `data/hierarchy.py`
  builds any system's rows into bodies with barycentres. Left to do:
  - **Research pass done (30 Sep 2026, `research.py`, `companions.py`):** ORB6 / SB9 / Gaia DR3 checked; 19 orbits
    newer or new, Gaia i/node for 4, photocentre a and two inconsistent periods from Kepler, omega convention for
    every pair, two hypothetical companions added. The Kepler check found no other factor-of-ten period slip.
  - **Inferred pass done (30 Sep 2026, `infer.py`):** every pair now has a complete orbit -- 132 wide pairs face-on
    at today's position angle, 21 SB tilts/nodes assumed, 31 suspected companions typical and hollow. **Drawn:**
    `planetless_loader.py` lists all 81 other systems under High Star Count (Planetless) in the web app.
  - ~~BD+08 2134 Aa-Ab's T~~ done 30 Sep 2026: Fuhrmann 2005's epoch is a paywalled table image, so the pair
    took SB9's Griffin 1991 orbit whole (`bd08_2134.py`).
  - ~~Paper check of 17 Cyg A-B, HR 1099 A-B, iot UMa A-BC~~ done 1 Oct 2026 (`cyg17.py`, S&P 5438–5443): all
    three ORB6 orbits are Izmailov 2019 short-arc fits with no mass constraint (x4.7, x5.6, x2.3 the tab's mass;
    now in `research.py`'s `REJECT_ORB6`). 17 Cyg A-B took Romanenko et al. 2025's AMP orbit (ARep 69, 398;
    solution 1 of two that fit equally, the other in the notes). iot UMa keeps Zhuchkov 2012. HR 1099 keeps
    Hopmann 1964, with its discrepancies noted on Orbit source: dropped from ORB6, mass agreement possibly
    built in, T = 1900.0 exactly, grade 5. Left open: check Hopmann 1964's T and elements against the paper.
  - ~~BD+39 496 Bb, the refuted single brown dwarf of HD 13507~~ done 4 Oct 2026 (`hd13507.py`, S&P 5471–5477):
    replaced by Grandjean et al. 2021's two (b 0.02, c 0.03 M_sun m sin i at 4.2 / 5.4 au), both hollow. B is now
    Bab + Bc, as Castor's C is Cab + Cc. Left open: the MSC's single-orbit fit uses Fischer 2014's Lick RVs,
    which Grandjean did not; a joint fit of all three datasets would settle it.
  - **GJ 570 A-B:** ORB6 Kpp2020f (6489 yr) vs the tab's Hle1994 (2130 yr). Not taken because the periods differ
    by more than research.py's 1.5x match window (not by the year rule). Kpp2020f gives 1.9x the tab's mass at the
    tab's parallax, Hle1994 0.9x.
  - **Izmailov & Khovritchev 2025** (RAA 25, 015016; 850 wide pairs; tables at `izmccd.puldb.ru/vds6/`) is the
    successor to Izmailov 2019 and may reach ORB6. Same method, so check its orbits against the tab's masses before
    taking any: its 17 Cyg A-B (2405 yr, 22.03") needs ~17 M_sun. `research.py`'s Kepler filter catches a
    factor-of-2 failure, but re-run the plan and read the matches whenever ORB6 is refreshed.
  - **The two added companions are doubtful** (GJ 187.2 Ab: SB9 grade 2, no Gaia orbit; GJ 3347 Aa2: likely a Gaia
    SB1 alias of Ab). Check Gaia DR4 when it is out.
  - The CLI (`--source catalog`) and the file page still skip the tab; only `--serve` draws the 81.
  - ~~Offer them in Nearby Stellar Motion, off by default~~ done 1 Oct 2026: the data is on the tab
    (`kinematics.py`, S&P 5444-5451) and the view's **Planetless Systems** button adds the 82, ringed in white
    (docs/architecture/star-motion.md, "The planetless systems, behind a button").
- **The viewer mirrors sky-frame orbits in depth.** It draws published Omega, omega and i with z toward Earth,
  while the published convention puts the ascending node where the star recedes. Sky positions are right, and
  which star is nearer us is reversed -- for every sky-frame system (Alpha Centauri, Upsilon And, 55 Cnc,
  Castor), consistently. Castor's YY Gem, for one, is drawn with Cb behind Ca at primary minimum.
- **Plotly: a page error on every system switch** ("Cannot read properties of undefined (reading 'N')" in
  Plotly's prepareFn), present before Castor (reproduced on e409147 with Alpha Centauri). The browser tests
  do not listen for page errors on the Plotly page, only on the three.js one.
- **Weak periods.** 'Period basis' = "MSC estimate from separation" marks order-of-magnitude
  periods for wide pairs; treat them as such anywhere they are used.

## Catalog workbook

- **Unconfirmed tab, column T: every candidate gets the same radius.**
  Rows 2–41 carry a fixed `=1.031487/'Planets within 100 ly'!$C$544`, so every
  TOI and Gaia candidate reads 1.03 R⊕. The Gaia astrometric rows (37–41) have
  no radius at all; their own flags say so. It looks like a formula filled
  down from one row. Check against the TOI table's `pl_rade` before changing
  anything, and follow `docs/hybrasil-instructions.md`.
- **Gl 725 B has no habitable-zone limits on the sheet.** So Gl 725 B c
  (Planets row 540) shows no HZ position, although its paper places it in B's
  habitable zone (0.45 S⊕). The same is true of 55 Cnc B. Kopparapu limits
  need B's Teff, which is not on file either.
- **GJ 900 A b's orbit is its projected separation.** 12,000 au, from direct
  imaging (Rothermich et al. 2024), is stored as its semi-major axis, and its
  1.26 Myr period is Kepler III on that value. Both are orange and WEAK.
  Replace them if an orbit is ever fitted.
- **1 catalog system still opens as its stars and bands only: HD 109647.**
  The archive does not list its Unconfirmed-tab candidate. On 26 September
  2026 the NASA Exoplanet Archive (`pscomppars`) filled orbits for 95 of the 99
  planet rows that had none, and host masses for six stars that needed one.
  CD-35 2722 b and G 80-21 b were then drawn by hand, and GJ 773 B was split
  into its two stars. Details are on Sources & Provenance, rows 4085–4192.
- **GJ 773 B is drawn as Ba + Bb, an SB2 in a 406 d orbit** (Multi-stars rows
  93 and 95).
  - The orbit is Gaia DR3's.
  - The masses (0.126 M☉ each) assume the two stars are equal, and the 0.678 au
    is Kepler III on those masses. All of it is orange and inferred.
  - Replace it if the SB2 is ever solved.
- **Unconfirmed's tier colours are on the wrong column.** Three conditional
  formats colour `strong` / `ambiguous` / `unlikely` in AH (Tidal-lock
  expectation), not AJ (Confidence tier). They were copied as-is onto the
  Rejected candidates tab. Probably left behind by a column insert.
- **Nine orbits are WEAK, orange-boxed.**
  - GJ 508.2 b's P and a are lower limits.
  - GJ 504 b, Ross 458 c, WD 0806-661 b, HN Peg b, G 196-3 b and CD-35 2722 b
    (67 au, Wahhaj et al. 2011) are stored with a projected separation as their
    semi-major axis.
  - G 80-21 b (Unconfirmed) is drawn at 1.0 au, the geometric middle of the
    0.5–2 au range in Lagrange et al. 2025. It is a placeholder, not a fit.
  - Replace any of them if an orbit is fitted.
- **Separation disagreements, left as published and recorded in Sources &
  Provenance (MULTI-STARS: SEPARATION COLUMNS AQ:AT ADDED):**
  - GJ 667 C: González-Payo et al. 2024 prints 39.515″ / 286.1 au. Gaia DR3
    (32.42″) and WDS 2022 (32.6″) agree with each other. Gaia's value is
    stored.
  - TOI-4336 C: the Role cell says "2900 AU". Gaia DR3 gives 98.50″, which is
    2212 au.
- **HD 134606 C is the weakest separation on the sheet.** Its 5.36 au rests on
  González-Payo's "of the order of 0.2 arcsec", which they read from a
  bimodal Gaia light curve. Nothing has resolved the pair.

## Data consistency

- **55 Cnc g's orbit comes from a different fit than 55 Cnc d's.** The
  featured 55 Cancri draws d from Bourrier et al. 2018 (P = 5574 d), but g
  comes from Moutou et al.'s six-planet fit, where d has P = 4799 d. The two
  orbits cross. d's tilt and node now come from a third fit, Xiao et al. 2026
  (P = 5084 d). Consider moving d to one fit throughout.
- **The catalog marks a loosely fitted orbit as "confirmed".** A
  `semi-major axis` row counts as a solved orbit, so 55 Cnc B (1259
  +826/−431 au) and tau Boo B (221 +138/−62 au) are drawn solid and
  confirmed. Consider an orbit-quality column, or treat large errors as
  hypothetical.
- **55 Cnc B's planets are drawn in B's orbit plane by assumption.** Nothing
  measures their tilt. Replace it if a transit, astrometric orbit or spin-orbit
  constraint ever appears.
- **The same paper is cited with two different years.** The existing 55 Cnc B
  rows call it "Moutou et al. 2026, A&A". The new g entries say "2025, A&A
  accepted" (arXiv v1, 13 Oct 2025). Settle the year and volume once it is
  published.

## Stars with no luminosity, so no solvent band (9 October 2026)

**Filled 9 Oct 2026** (`data/four_plus_stars/fill_missing_lum.py`, `hy-brasil-20261009-1658`, S&P 5674-5692;
research records with a quote for every number in `data/four_plus_stars/lum_research/`). Of the 49:

- 3 published (plain): ups And B, GJ 644 C, HD 23439 Ba;
- 17 derived from published inputs (orange);
- 15 inferred from mass, WEAK (orange): the hypothetical companions, plus HD 23439 Bb;
- 7 floored at the dwarf sequence's last tabulated mass, L2V at 0.075 M_sun, log L -3.82 (orange, WEAK); see the
  watch list;
- 7 left blank, each with a note saying why.

No value came from Wikipedia. ups And B's luminosity is in `builtin_systems.py` too, so the featured system draws
its band stack.

Left blank:

- **nu Oct B:** a white dwarf with no Teff. A cooling-track estimate (~2.3e-4 L_sun) would rest on a press-quoted
  cooling age of ~2 Gyr.
- **ksi UMa Bb:** probably a white dwarf (Fuhrmann et al. 2016), and no Teff exists.
- **HD 151613 B and HD 207496 Bb:** unseen, and their nature is undecided.
- **GJ 2130 C and GJ 187.2 Ab:** the literature doubts both exist; see below.
- **HR 1099 Bb:** its nature is unknown and its orbit is doubted.

What the research turned up, not yet acted on (the cell notes and research records give the evidence):

- **GJ 187.2 Ab: reject?** The 391.7 d orbit (Abt 1965) was not confirmed by Abt & Levy 1974. The RV variation of
  9 Aur A is its own gamma Dor pulsation (Krisciunas et al. 1993, 1995), and the MSC marks it 'false?'.
- **GJ 2130 C: a duplicate?** HST and Gaia see no third star; Winters et al. 2019's third star is the SB2 secondary
  Bb.
- **HR 1099 Bb:** Gaia DR3's RUWE 1.03 and near-constant RV sit badly with an orbit that should wobble B by
  >= 5.8 mas. Revisit the 9 Oct "star" decision.
- **GJ 644 C is GJ 643** (Wolf 629, M3.5 V, near-solar metallicity), the MSC's component C. SIMBAD's "GJ 644 C" is
  vB 8, the MSC's F. Consider renaming the row and dropping the class's "sd".
- **kap Tuc distance:** 75.87 ly is A's Gaia parallax, corrupted by the Aa,Ab orbit (RUWE 10.4). Tokovinin 2020
  adopts 47.66 mas, i.e. 68.4 ly. Aa's L (3.95) is at 68.4 ly.
- **Masses:**
  - ksi UMa Bb is 0.17 (+0.13/-0.05) M_sun (Fuhrmann et al. 2016), not 0.14.
  - HD 149806 Bb is ~0.4 M_sun, not 0.27 (An et al. 2025: B's dynamical mass is 0.829).
  - GJ 376 Bb is confirmed double-lined (Winters et al. 2026, P 945 d, q 1.03), so its separation is ~1.1 AU, not 3.
- **Notes to correct:**
  - HD 207496 Bb's "dark companion": Gaia's 0.199-0.645 range assumes a luminous companion.
  - GJ 684 B's K3 V: its brightness fits K6-K7.
  - HD 142 B's 3922 K: Mugrauer's extinction is implausible at 26 pc, so it is probably ~3750 K.
- **Class is still blank** for the hypothetical companions. fill.py's last tier would infer it from the mass too.

## Galaxies (27 November 2026)

The first model beyond stars and stellar motion. The data is the workbook's 100 Nearest Galaxies tab
(`data/nearest_galaxies/`, read by `hybrasil/data/galaxies_loader.py`), drawn since 1 Dec 2026 by the Nearest
Galaxies view (`hybrasil/viz/galaxies.py`, `docs/architecture/galaxies.md`). Bursts, Supernovas and Black Holes
follow below.

- [x] **A Galaxies System Type**: a listed view's own `kind`, `KIND_OPTIONS` / `KIND_NAMES`.
- [x] **A scene unit beyond `"AU"` and `"ly"`**: kly.
- [x] **Draw each galaxy as what it is**: an ellipse on the plane of the sky, or a tilted disc where an
  inclination is on file.
- [x] **Motion**: a space-velocity arrow or a radial-only one, blue approaching and red receding, in the Milky
  Way's rest frame or the Sun's.
- [x] **Satellites grouped by parent**, or by type at a switch; the two satellite planes as optional sets.
- [x] **Compress distances.**
- [x] **Disputed and candidate objects drawn hollow.**
- [ ] **Tilted discs: near side and line of nodes** (opened 1 Dec 2026).
  - **The issue.** Six rows have an inclination: the LMC, the SMC, Leo T, IC 1613, IC 10 and M31. An
    inclination and a position angle fix a disc's plane only up to a mirror image: the same ellipse on the sky
    comes from tilting either edge toward us. The tab has no column that says which edge is nearer, so
    `viz/galaxies.py` (`outline_axes`) uses one convention for all: the edge a quarter turn anticlockwise on
    the sky from the position angle is the near one.
  - **What is right and what is not.** The convention gives M31's north-west edge as nearer, which is the
    published one (`test_andromeda_is_a_tilted_disc_with_its_north_west_edge_nearer`). For Leo T and IC 1613
    it is unchecked: a coin toss. For the LMC it is likely wrong in a second way too: the tab's position angle
    (227 deg) is the photometric major axis, and the LMC's disc tilts about its line of nodes, which the
    literature puts near 120 to 150 deg with the north-east edge nearer. The SMC and IC 10 have an inclination
    but no position angle, so they are drawn as circles on the plane of the sky and not tilted at all.
  - **What it affects.** Only the outline mesh's orientation in 3-D. Seen from the Sun every outline projects
    to the right ellipse either way; the error shows when the view is rotated. Positions, sizes and arrows do
    not depend on it. Each panel's "Outline drawn" row already says the near edge is not on file.
  - **To resolve.** Two new columns on the 100 Nearest Galaxies tab, sourced per galaxy: `Line of nodes
    position angle (deg)` and `Near side` (a compass direction, or the sign). Then: the loader and
    `models.Galaxy` read them; `outline_axes` tilts about the line of nodes where there is one (else the
    position angle) toward the stated near side, and falls back to today's convention, said so in the panel,
    where there is none; a position angle for the SMC and IC 10; a test per galaxy with a published near side.
    A column change goes through its own writer, not `data/nearest_galaxies/revise.py` (it asserts the
    columns are unchanged). See `docs/architecture/galaxies.md`, "One galaxy" and "Not done".
- [ ] **Plane membership on the galaxies**: mark the members of the VPOS and of M31's plane (the Association
  column names them) when a plane is switched on.
- [x] **Play along an orbit**, not a straight line (2 Dec 2026): 500 Myr either side of today, each galaxy with
  a space velocity integrated in the pull of the Milky Way, the LMC and M31 (`mechanics/galactic_orbits.py`,
  `docs/architecture/galaxies.md`, "Motion over time").
- [x] **Look for motions of the 33 galaxies Play leaves still** (2 Dec 2026): searched, with the journal
  references confirmed, the Sohn et al. 2023 proceedings read and an ADS search run. Summary in
  `data/nearest_galaxies/motion_search.md`, sources in `research/still_galaxies_motion.json`. No galaxy gains a
  published proper motion.
  - Andromeda XVI's published velocity vector (Patel et al. 2026, ApJ 999, 174, Table 1) is on the tab, by the
    owner's decision; it now moves, its orbit dashed. 32 rows stay still.
  - Cetus II's one-star radial velocity (Webber et al. 2023) is not adopted, by the owner's decision.
- [ ] **Replace Andromeda XVI's vector** with one computed on the tab once its proper motion is published.
- [ ] **Look again when these are published**: HST GO-16273 (Sohn, Patel et al., in prep.: Andromeda II, XV, XVI,
  XXVIII), Fardal et al. (Messier 32), GO-18029 (Perseus I, epoch taken Oct 2026; Lacerta I, July 2027).
- [x] **M31's still satellites**: M31 moves about 120 kly in 500 Myr and left 22 of them behind. Since 4 Dec
  2026 they ride with M31, marked as assumed and with no orbit line (`rides_with`, `galaxies.md`). Each gets
  an orbit of its own when its motion is published (above).
- [ ] **Orbit model, left out**: dynamical friction (matters for the LMC and Sagittarius), M33 (not on the tab),
  and an error cone from the proper-motion uncertainties in place of one path per galaxy.
- [ ] **Past 100**: the whole Local Group (M33 and the far M31 satellites fall outside the nearest 100), then
  the Local Volume.
- [ ] Whatever `data/nearest_galaxies/validation.md` and the tab's `CHECK:` notes leave unsettled.

## Bursts (1 December 2026)

FRBs, GRBs and magnetar giant flares: the workbook's 100 Nearest FRBs, 100 Nearest GRBs and Magnetar Giant
Flares tabs (`data/bursts/`, read by `hybrasil/data/bursts_loader.py`), drawn by the Nearest Bursts view
(`hybrasil/viz/bursts.py`, `docs/architecture/bursts.md`) and, for the five within 2,600 kly, by a switch in
Nearest Galaxies.

- [x] **The owner's sheet checked** against the catalogues it names (`data/bursts/validation.md`).
- [x] **A Bursts System Type and a view in Mly**: shape by kind, colour by class, hollow where in doubt.
- [x] **The bursts inside the Galaxies view's range**, as an Even more features switch there.
- [x] **The GRB list ruled on.** Each of the 33 bursts GRBweb lists nearer than the sheet's hundredth row was
  checked against the GCN circulars (`data/bursts/research/grb_rulings.json`): six entered as tentative, 27
  were rejected, and the sheet's six farthest rows left the tab.
- [x] **The telescope that found each FRB, and its discovery burst's fluence and width**
  (`data/bursts/research/frb_measures.json`): a telescope for all 100, a fluence for 81, a width for 85.
- [x] **Andromeda's distance as a yardstick**: a sphere round the Sun at 2.532 Mly, an Even more features
  switch in the Bursts view.
- [x] **Expansion arrows, jets, host galaxies and size by brightness**, each behind an Even more features
  switch that says what it is and is not (`docs/architecture/bursts.md`).
- [x] **What each distance rests on, and links** (2 Dec 2026). The 57 distances the owner's sheet gave with
  no redshift are each traced to the circular or paper that measured them (`research/grb_redshift_sources.json`,
  `research/frb_distance_sources.json`); every GRB has a Found by and a duration or the reason there is none;
  every row has a Links cell the info panel draws (`data/bursts/links.py`).
- [x] **Play: each burst's light, from its source to the Sun** (4 Dec 2026). Two acts, the journey and the
  arrivals by date, from the first emission 5.2 billion years ago to 10 October 2026
  (`docs/architecture/bursts.md`, "Play"; `mechanics/light_travel.py`). Every row now has a light-travel
  time; the fourteen with no redshift are inferred from the distance, orange on the sheet and dotted in Play.
- [ ] **Play, left out**: the later bursts of the 18 repeaters (only the first is on the tab), a time of day
  for the FRBs and the flares (the GRBs have one, unused), nearby stars as landmarks in the arrivals, and a
  flash where a source sends or a burst lands.
- [ ] **Settle GRB 261010A.** Its 0.070 is a galaxy 25 arcsec away; a galaxy 2 arcsec from the afterglow is at
  0.785 (GCN 45928). At 0.785 it leaves the tab. Also undecided: GRB 130822A (0.154 or 0.045) and GRB 061201.
- [ ] **Trace the other fifty GRB redshifts** to their circulars, as the fifty without a redshift were. They
  cite the owner's catalogue; GRB 061006, 140129B and 070809 disagree with GRBweb or Greiner.
- [ ] **Four citations with no DOI found** (`research/links.json`, `unresolved`): recalled, so check the page
  numbers. Michalowski et al. 2018, Yang et al. 2015, Troja et al. 2019, Lu et al. 2022.
- [ ] **Read the short-burst host papers themselves** (Fong et al. 2022, Nugent et al. 2022, the BRIGHT
  catalogue). Four of the six bursts ruled in rest on photometric redshifts quoted from them at second hand,
  and GRB 090417A (a galaxy at the edge of its BAT circle, 97% by its finders) is the nearest miss.
- [ ] **Put the FRB fluences on one scale.** A CHIME catalogue fluence is a lower limit, a CHIME/KKO one is
  beam-corrected, and 19 sources come from the Blinkverse compilation, not their papers. Fifteen DSA-110
  sources have no published fluence. Size by brightness draws them as they are.
- [ ] **Real host galaxies.** Each host is a stand-in disc the Milky Way's size, facing the Sun. Sizes, tilts
  and names (beyond the five on the sheet) would come from the host papers.
- [ ] **Measured motions.** No burst has one; SGR 1806-20 and SGR 1900+14 have published proper motions,
  which would be arrows in the Galaxies overlay, not here.
- [ ] **Re-read what was recalled.** The classes that are exceptions to the duration rule, the supernova and
  kilonova names, the repeaters paper B misses, and the flares tab's dates and papers were written from
  memory with the paper named (`RECALLED` in `data/bursts/research.py`). Check each against its paper.
- [ ] **The rows that disagree between sources** (GRB 140129B, GRB 061006; `validation.md`).
- [ ] **A sky-map mode**: every burst at one distance, as the owner's Burst sky map draws them, for reading
  directions without depth.
- [ ] **More flares**: the FRB-like bursts of other Galactic magnetars. (GRB 180128A in NGC 253 and GRB 070222
  in M83 went on the flares tab on 6 Dec 2026.)

## Supernovas (27 November 2026)

Not started. To decide before any research:

- [ ] **The list.** Candidates: the historical Milky Way supernovae (SN 185, 1006, 1054, 1181, 1572, 1604,
  Cas A) and their remnants; SN 1987A; the nearest and the brightest extragalactic ones; the nearest
  supernova candidates still to go (Betelgeuse, IK Pegasi), which are stars already on other tabs.
- [ ] **The fields**: type, date of first light, host galaxy, position, distance and its uncertainty, peak
  apparent and absolute magnitude, progenitor, remnant (and its size and expansion speed), compact object
  left behind, light-curve reference.
- [ ] **Sources**: Green's catalogue of Galactic supernova remnants, the Transient Name Server, the Open
  Supernova Catalog (frozen since 2022).
- [ ] The tab, its loader, and how it is drawn: a point in time as well as in space, so the view needs a date.
- [ ] Link each supernova to its host on the 100 Nearest Galaxies tab.

## Black Holes (27 November 2026)

Sgr A* and its S-stars are already drawn (`data/sgr_a_loader.py`,
`docs/architecture/galactic-centre.md`); this is the wider list. The owner's sheet was checked and written as two
tabs on 4 Dec 2026 (`data/nearest_black_holes/validation.md`), and drawn on 5 Dec 2026 by the Nearest Black Holes
view (`hybrasil/viz/black_holes.py`, `docs/architecture/black-holes.md`).

- [x] **The two tabs**: 100 Nearest Black Holes (110 ranked rows) and Nearest Black Hole Candidates (111: the owner's 99 and 12 disputed).
- [x] **A loader, a view and a Black Holes System Type** (5 Dec 2026): confirmed filled, candidates hollow,
  shape by mass class, distances compressed to begin with.
- [x] **The owner's changes to the view** (5 Dec 2026): it opens at true distances, as the other views do;
  Andromeda's distance is a sphere under Even more features; Galaxies, Bursts and Black Holes share one
  System Type, Other.
- [x] **The confirmed tab stays at 110 rows** (the owner, 5 Dec 2026). Superseded 17 Dec 2026: nine nuclei came off
  it, 101 rows (`data/corrections_2026_12/`).
- [x] **Gaia DR4's 23 new black holes** (added 18 Dec 2026, `data/gaia_dr4_black_holes/`): Gaia BH4 to BH26 on the
  confirmed tab (124 ranked rows; Gaia BH21 is the nearest), and the 29 Gaia calls uncertain on the candidates tab
  (97 ranked). Every value is the archive table's.
  - [x] **`gaia-bh1-bh3-dr4-reconciliation`**: Gaia BH1, BH2 and BH3 kept their discovery-paper values; DR4's differ
        a little (BH3: 31.1 Suns, 4399.6 d). Done 19 Dec 2026 on the owner's ruling
        (`data/gaia_bh1_bh3_and_proxima_2026_12/`): the tab holds Gaia DR4's mass, period and distance for all three,
        worked out as BH4 to BH26 were, and each row keeps what it held before (Mass detail, Distance basis, Source,
        Checked, hover notes). No rank changed. Left as it was: each row's position, which is the owner's sheet's
        Gaia DR3 one; Gaia DR4's is within 0.04 arcsec of it.
  - [x] The microlensing black hole of arXiv:2612.06217 (found by the verification): Izanamisia, the lens of
        GaiaDR4-ULENS-0826, added 19 Dec 2026 to the confirmed tab at rank 21 of 125, 5.44 Suns at 1.51 kpc
        (`data/microlensing_black_hole_2026_12/`). The paper is a preprint, not refereed yet, and the row says so.
        The Gaia DR4 microlensing catalogue (arXiv:2612.04044) fits the same event at 1.33 kpc, which would be
        rank 17; the row records both.
  - [ ] **`gaia-dr4-microlensing-candidates`**: the same paper's three silver candidates (Acherysia, Velysia,
        Anubysia, 8.5 to 13.1 Suns) and four bronze (Nyxia, Arawnisia, Asphodelysia, Erebysia, 1.9 to 4.9 Suns)
        are on neither tab. Their masses, distances and source ids are in that directory's README. To do: decide
        whether they go on Nearest Black Hole Candidates, and under what status.
  - [ ] **`gaia-dr4-companion-spectral-types`**: no spectral type for the companions of Gaia BH4 to BH26 or of the 29
        uncertain candidates: the table gives a mass, and a note for three kinds of star. To do: look each companion
        up (SIMBAD, the DR4 astrophysical parameters, follow-up spectroscopy as it is published) and fill the class,
        orange where it is inferred from the mass.
- [x] **G1 in M31 and the globular clusters** (the owner, 5 Dec 2026): a cluster with a published, unconfirmed
  claim is a Disputed candidate on the candidates tab, out to the farthest black hole on either tab. Thirteen
  added, drawn as hollow diamonds; twelve since NGC 6397 was ruled refuted the same day.
- [ ] **Black hole validation** (opened 5 Dec 2026; consolidated and parked by the owner the same day, to
  take on at a future point). Everything still open about what the two tabs say, in one place. Detail:
  `data/nearest_black_holes/validation.md` ("Disputed candidates", "Read in full since").
  - [ ] **NGC 6397: refuted, or disputed after all?** The owner's ruling to make; "refuted" stands until then.
    - Where it stands: ruled refuted and taken off the candidates tab on 5 Dec 2026 (it is in `REFUTED` in
      `data/nearest_black_holes/build.py`; the tab has 111 rows without it), on later work finding the dark
      mass spread out (remnants, not one black hole).
    - What changed: the papers were then read in full. Vitral & Mamon 2021 and Vitral et al. 2022 say a black
      hole is disfavoured, never excluded (`VITRAL_FULL` in `build.py`; `validation.md`). "Refuted" now rests
      on Baumgardt 2017 and the radio limit alone.
    - The case for disputed: it is how the tab treats every other cluster whose claim later work contests
      without excluding.
    - To put it back: remove it from `REFUTED`, give the run its own lines function beside
      `full_read_lines()`, write (the row count grows to 112, so `revise()`'s row-count assert needs the
      added row allowed), report the sheet link, then `python -m hybrasil.data.export_snapshot`.
  - [ ] **A citation trawl.** Parked 5 Dec 2026, to come back to. "Nothing later found" rests on arXiv and
    web searches. Check each claim's citing papers (ADS, by the arXiv number in the row's Links cell) for a later
    confirmation or refutation.
    - Where it matters most, the rows whose Checked says "nothing later found" or "no confirmation or rebuttal
      found": M4 (Vitral et al. 2023), NGC 6517 (Xie et al. 2023), NGC 5286 (Feldmeier et al. 2013), M79
      (Lützgendorf et al. 2013), M15 (Huang et al. 2025), and Omega Centauri ("no published model that fits
      both" Häberle et al. 2024 and Bañares-Hernández et al. 2025).
    - Start with Mann et al. 2020 (ApJ 893, 86), **not opened**: Della Croce et al. 2024 say it favours a black
      hole of 808 to 4,710 Msun in 47 Tucanae, which reverses Mann et al. 2019 ("make an IMBH unnecessary", the
      quote in `research/globular_clusters.json`). If it does, 47 Tucanae has two claims, not one.
    - Named by the papers read in full and in no row yet: Peuten et al. 2014 and Perera et al. 2017b (NGC 6624);
      Strader et al. 2012, an upper limit of 980 Msun, and van den Bosch et al. 2006 (M15); Pechetti et al. 2024,
      Baumgardt et al. 2019, Dickson et al. 2024 (Omega Centauri, against); Cseh et al. 2010 (NGC 6388, radio);
      McNamara et al. 2012 (M62); Paduano et al. 2024 (47 Tucanae, a central radio source).
    - Still an abstract only: Gerssen et al.'s addendum on M15 (astro-ph/0210158).
    - To apply a finding: edit the row in `DISPUTED` (`data/nearest_black_holes/build.py`), give the run its own
      lines function beside `full_read_lines()` (that one records the 5 Dec full read and must not be reused),
      write, then `python -m hybrasil.data.export_snapshot`. A claim moved to `REFUTED` is the owner's ruling.
  - [ ] **The van den Bosch 2016 table.** Parked 5 Dec 2026, to come back to. The table (arXiv:1606.01246,
    VizieR J/ApJ/831/134; kept as `research/vdb.json`, 290 rows) has four globular-cluster entries that are not
    their sources' (`validation.md`, "Disputed candidates"): G1's log M 5.24 (Gebhardt et al. 2005 give 4.26);
    Omega Centauri's 8,700 Msun, a conditional fit of a paper that concludes with an upper limit, at 47
    Tucanae's distance; M15's log M 2.70, which matches nothing read; M62's second citation, not a detection.
    - What to check: the rows the tabs take from it, against the papers it cites. NGC 4486B (16.5 Mpc, log M
      8.60, Saglia et al. 2016) and the eight gas-kinematic nuclei, upper limits only and undrawn since 17 Dec 2026 (NGC 7331, NGC 4203, NGC 5005, NGC 4143,
      NGC 4278, NGC 3992, NGC 3953, NGC 4698; Beifiori et al. 2012) rest on it alone, and neither paper has been
      opened (see "Sources never opened" below). Six of the owner's rows take their values from it too, and the
      others its method and position (`validation.md`, "The 6 van den Bosch rows").
    - The cluster rows no longer lean on it: each mass is its own paper's, read in full.
    - `added_rows()` in `build.py` asserts each such row against `vdb.json`, so a corrected value means
      changing the row's source, not the json.
  - [ ] **Sources never opened**: Saglia et al. 2016, Beifiori et al. 2012, McKernan et al. 2010, Soto et al. 2007,
    Orosz et al. 2007, MNRAS 530, 3240, the BHCAT page.
  - Settled, kept for the record:
    - [x] **Omega Centauri: disputed or confirmed?** Stays disputed (the owner, 5 Dec 2026). Listed as a Disputed candidate. It is the strongest of the
      thirteen: Häberle et al. 2024's fast stars give a lower limit of 8,200 Suns, but Bañares-Hernández et al.
      2025's pulsar timing gives an upper limit of 6,000, and nothing found reconciles them. Confirming it moves
      the row to the confirmed tab.
    - [x] **NGC 6397: disputed or refuted?** Refuted, and off the tab (the owner, 5 Dec 2026). It was
      listed, on "unless confirmed", though later work finds the dark mass spread out (remnants, not one black
      hole).
    - [x] **M80: left out.** Stays out (the owner, 5 Dec 2026). Its one paper finds two equally likely cluster
      centres: one needs no black hole, the other one of 4,600 Suns, and its models without a black hole fit the
      brightness profile better. Noted on Sources & Provenance and in `validation.md`.
    - [x] **Upper limits only: left out.** They stay out (the owner, 5 Dec 2026). Seven clusters have a
      published limit and no claim, so there is nothing to dispute, and the tab takes no status for one.
    - [x] **Read the cluster papers in full.** Done 5 Dec 2026 (`build.py revise-full-read`): the 21 papers
      read as abstracts, read as arXiv PDFs. Every quote and mass held; ten Checked cells and two Notes were
      rewritten. Still an abstract only: Gerssen et al.'s addendum (astro-ph/0210158).
- [ ] **In the view, left out**: a hover distance in light years (it reads in Mly), the nearest rows as a
  switch in Nearest Galaxies, a mark of their own for the eleven nuclei confirmed by activity
  alone.

The list as first planned, kept for what the tabs still lack (spin, eccentricity, inclination):

- [ ] **The list.** Stellar-mass: the dynamically confirmed X-ray binaries (Cyg X-1, V404 Cyg, A0620-00) and
  the dormant ones found by astrometry (Gaia BH1, BH2, BH3). Supermassive: the nearest (Sgr A*, M31*, M32) and
  the two imaged (M87*, Sgr A*). Intermediate-mass candidates (omega Cen) flagged as such.
- [ ] **The fields**: mass and its method, spin, distance, companion and orbit (period, eccentricity,
  inclination), detection method, confidence (confirmed, candidate, disputed), host.
- [ ] **Sources**: BlackCAT, WATCHDOG, the Gaia discovery papers, the Event Horizon Telescope papers.
- [ ] The tab, its loader, and the view. A black-hole binary with a full orbit is a `StarSystem` and can be
  drawn as one, the way Sgr A*'s cluster is.
- [ ] A black hole is not a star by `docs/hybrasil-instructions.md` §6 as written (it never fuses now, though
  its progenitor did): settle the wording before the tab is filled.
- [ ] Link each galaxy's central black hole to the `Central black hole mass` column of the 100 Nearest
  Galaxies tab.

## Pulsars and magnetars (6 December 2026)

The owner's research was checked and written as two tabs on 5 Dec 2026
(`data/nearest_pulsars_and_magnetars/validation.md`), revised on 6 Dec (proper motions, assumed distances) and
drawn that day by the Nearest Pulsars and Magnetars view (`hybrasil/viz/pulsars.py`,
`docs/architecture/pulsars.md`).

- [x] **The two tabs**: 100 Nearest Pulsars (100 ranked rows since 17 Dec 2026) and Magnetars (35, 28 with a published distance).
- [x] **A loader, a view and a `pulsars` kind under Other**: model and assumed distances and candidates
  hollow, shape by kind, arrows for proper motion, a line for each model distance's range.
- [x] **The Voyager pulsar map and the Golden Record opening** (7 Dec 2026): a third tab, Voyager Pulsar Map
  (14 rows, `data/voyager_pulsar_map/`), drawn behind a switch as fifteen lines from the Sun; the view opens on
  NASA's photograph of the record's cover, which fades into them (`hybrasil/web/opening/golden-record/`,
  `docs/architecture/web-app.md`, "Opening"). At the owner's word the same day, the slides are cut round
  the map, its centre at theirs, so picture and scene fade about the Sun in the middle of the window; then it starts on the whole record
  and zooms in to the map, and the camera stays on the map afterwards (no easing out). **Not released**: a pull request on top of the special objects'.
- [ ] **The opening, still open**: the etched lines are the 1971 distances and so longer or
  shorter than the drawn ones; Sagan et al. 1972 was not opened (the identifications are Johnston's reading).
- [ ] **Magnetosphere panel.** The owner's `user_magnetosphere.svg` and the field-falloff formulas of
  `CALCULATIONS.md` (`calculations.dipole_equatorial_g`, the light cylinder) as a per-object diagram. The info
  panel draws no diagrams today, so this is a viewer feature first.
- [ ] **Low impact: revisit the neutron stars left as they are** (the owner, 6 Dec 2026).
  - The two thermal X-ray neutron stars, J1856-3754 and J0720-3125, are off the pulsar tab, as the owner's
    file leaves them. They are nearer than most of the tab; they could go on as a class of their own.
  - Eight pulsar distances stand at ATNF's best estimate and not at the 1/parallax of the research files
    (J0437-4715, J2144-3933, Geminga, J0108-1431, Vela, J1741-2054, J1825-0935, J0630-2834; Geminga's 0.19
    against 0.156 kpc is the largest).
- [ ] **Unverified inputs** (`validation.md`): RCW 103's 3.3 kpc; SGR J1830-0645's timing and Swift
  J1555.2-5402's derivative; Chrimes et al. 2026 never opened; the 22 FAST candidates.
- [ ] **Magnetars confirmed since McGill froze** (Nov 2020): no search was made beyond the owner's three.
- [ ] **SGR 0755-2933's assumed 3.5 kpc** is the distance of a Be star that its own paper says is likely not
  the burst's source. The rule (a paper's value, else the median) put it there; the owner may prefer the median.
- [ ] A marker shape of its own for a rotating radio transient: the viewer draws a disc, a diamond or a square.

## Special objects (6 December 2026)

Notable objects to show in the views they touch, each behind a switch under Even more features:
spacecraft, the interstellar objects, the Solar System's boundaries, the Wow! signal, humanity's
messages, single messengers. The data is on the sheet (`Special Objects`, 45 rows; `Special Object
Trajectories`, 8,013 rows; `data/special_objects/validation.md`), drawn by `viz/special_objects.py`.

- [x] **The two tabs**, researched and written, with `tests/test_special_objects.py`.
- [x] **The owner's rulings** (6 Dec 2026, `validation.md`): both Wow! horns drawn from minimum to maximum, so
  labelled; Ehman's positions; the radio shell from 10 Jan 1946; Mariner 10 keeps its row.
- [x] **A loader and a model** (`data/special_objects_loader.py`, `models/special_object.py`).
- [x] **The viewer feature** (6 Dec 2026, `viz/special_objects.py`, `docs/architecture/special-objects.md`):
  one switch per kind in Even more features; tracked bodies and two Play spans that start in the past in
  the Solar System; rays, points and the Wow! minimum-to-maximum lines in the light-year views.
  A browser test of the switches (7 Dec 2026). **Not released**: a pull request, unmerged until the owner
  has looked at it (`python -m hybrasil.cli --serve`).
- [ ] **Before release**: the owner's look at it; labels overlap near the Sun with every set on; a craft in orbit round a planet
  zigzags (the tab's thinning is wider than its orbit: re-thin those legs, or draw them planet-centred).
- [ ] **Ideas**: flyby markers along each path; each escape craft's star encounters drawn in Nearby Stellar
  Motion; the Huygens descent; more craft (Mars cruises, Giotto, NEAR) if the owner wants them.

## ai-agent-accessibility (13 December 2026)

Goal: when someone asks an AI assistant for a map of a star system, the assistant uses hybrasil
(a link, a resource, or the viewer itself in the chat) instead of drawing its own, and credits
Cade Summers as its developer. None of this is started. What cannot be had: being an assistant's
default answer (it only calls a tool its user has enabled), and steering what training data
teaches a model.

**Where it stands (checked 13 Dec 2026).**

- `/llms.txt` and the page's JSON-LD exist (`web/discovery.py`, from `about.json`): author, ORCID,
  licences, citations, where to propose changes. `AGENTS.md` is its twin for coding agents.
- **There is no link to a system.** The viewer reads one query parameter, `?intro=0`; the system it
  opens on is random on arrival, or the last one seen. An assistant can only link the front page.
- `/llms.txt` lists no systems and no data URLs, so an assistant cannot learn from it what the
  site holds or where a system's scene file is.

**Done 15 Dec 2026** (`docs/architecture/mcp.md`; on the branch `pr/mcp-connector` until it is
merged): routes 1 and 2 below but for the lines marked open. A link to every system
(`?system=<slug>`), a facts file a system, `llms-full.txt` and `sitemap.xml`, the MCP server at
`/mcp` with five tools, and the viewer as a panel in the conversation.

- [ ] **After the first deploy: look at the panel inside Claude and inside ChatGPT.** It is tested
  against a stand-in host only; the import map is the likeliest thing to fail there.
- [ ] **Watch the function's CPU** (error 1102): a search that falls to its typo tier measured 10
  to 15 ms against the free plan's 10.
- [ ] *Minor:* per-system static HTML pages (title, description, bodies, the citation) with an
  `og:image` preview and JSON-LD, for a fetcher that runs no JavaScript: one more way to be picked
  up by LLMs and by search, and what makes a link unfurl as a picture. Left out on purpose
  (the owner, 15 Dec 2026).

**1. Findable and linkable** (cheap, all ours; do first, everything below rests on it).

- A stable URL per system and view (`?system=<id>` or a path), opening on it with no intro and
  no random pick, and updated as the reader switches. Optionally a body to frame, and bands on.
- Every system listed for machines: the index in `/llms.txt` (or an `llms-full.txt`), a
  `sitemap.xml` of the system URLs, and the static site's index and scene JSON documented as a
  read-only data API.
- Something for a fetcher that runs no JavaScript: per-system static HTML (title, description,
  bodies, the citation) and an `og:image` preview, so a link unfurls as a picture of the system.
- JSON-LD per system page, not only for the site.

**2. A connector (MCP server)** (a small project of its own; the route to the viewer in a chat).

- Tools along the lines of `find_system(name)`, `show_system(id)` and `system_facts(id)`,
  answering from the same index and scene files, each result carrying the link and the citation.
- The same content as MCP resources, so an assistant can be handed a system's data.
- An interactive panel: Claude and ChatGPT each let a connector's tool render a view inside the
  conversation, which is where the three.js viewer would appear and what saves the user tokens.
  To find out: the current mechanism on each (MCP Apps, ChatGPT's Apps SDK), its size and
  sandbox limits, and whether the viewer needs a lighter embed mode (`?embed=1`: no intro, no
  menus).
- Hosting: the site is static on Cloudflare Pages; a remote MCP server could be a Pages
  Function or a Worker beside it. Read-only, so no accounts.

**3. Listed in the assistants' directories** (after 2; each vendor reviews).

- Unlisted, every user adds the connector by URL. Listed, it is one click, still opt-in.
- To find out: Anthropic's and OpenAI's submission rules, and which other directories count.

**4. Credit that travels with the work.**

- Every machine-readable answer carries the attribution: tool results, per-system pages, scene
  JSON (`creator`, licence, citation). CC BY-SA requires the credit, so say so where a model
  reads it.
- The DOIs `about.json` is waiting for (Zenodo for the software and the dataset), then
  `CITATION.cff`, JSON-LD and `/llms.txt` pick them up.
- An embedded viewer keeps its "Created by" credit and a link home.

**5. Known to the models at all** (slow, indirect, not steerable).

- Public, cited, openly licensed pages are what search indexes and training sets draw on: the
  per-system pages of 1 do most of it. Check `robots.txt` lets the AI crawlers in.
- Places a model or a search already trusts: a Zenodo record, a write-up, catalogue listings.

**Open questions for when this is picked up.**

- The URL form for a system, given ids like `catalog:tau Cet` and `planetless:sig CrB`.
- Whether per-system HTML is worth adding to a 420 MB site build.
- How to tell it worked: referrers from assistants, and asking each assistant for a map of
  Proxima Centauri before and after.

## CI time, and handoff and onboarding time (19 December 2026)

Goal: a change reaches the live site, and a new session reaches its first edit, in less time. Not
started; the owner asked for the entry on 19 Dec 2026.

**Measured 19 Dec 2026.**

- `tests` on a pull request takes 19 to 25 min, and pytest is all but a minute of it (19:20 of
  20:38 on #57). Of main's 1,835 tests the 1,621 without a browser run in about 3 min here, so the
  214 browser tests are the rest.
- `pages` on main runs the same suite again before it deploys (25 min of its 30), on a tree the
  pull request's check has usually just passed: a squash merge onto an unmoved main is that tree.
  So a change is tested twice, and is live about 50 min after its last push.
- A browser test that waits a fixed time costs a whole run when it loses: #56's deploy failed on
  one (900 ms) on a tree that had passed, and was run again.
- Onboarding a session re-runs the non-browser suite to show the tree is sound (2:42 to 3:00),
  minutes after the handoff ran the same line on the same tree.

**Ideas, none tried.**

- [ ] Skip the suite on main where its tree has already passed a pull request's check (a record
  keyed on `git rev-parse HEAD^{tree}`); the weekly scheduled run stays whole.
- [ ] Run the browser tests in parallel: `pytest-xdist`, or shards as a job matrix under one job
  still named `tests`, which is the required check.
- [ ] Find the slow ones first (`pytest --durations=40`), and share a page load across a class
  where each test now opens its own.
- [ ] No browser run for a change that cannot reach the viewer (`TODO.md`, `docs/`, a research
  readme), with `tests` still reporting.
- [ ] Replace each fixed wait in `tests/test_browser.py` with a wait on the state it is for.
- [ ] A stamp for handoff and onboarding: one command that runs the suite and records the commit,
  the tree and the counts, and a check of it that answers at once where it covers HEAD and a
  clean tree, so onboarding runs the suite only where the stamp does not.
- [ ] Look at what a handoff and an onboarding read and run besides the suite, and cut what the
  next step does not need.
