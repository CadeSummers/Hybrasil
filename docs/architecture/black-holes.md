# Nearest Black Holes

The view of two workbook tabs, **100 Nearest Black Holes** and **Nearest Black Hole Candidates**:
the black holes nearest the Sun, and the candidates nearer still, on one map. It is listed
under the **Other** System Type (kind `"black-holes"`, 5 Dec 2026).

| Where | What |
|---|---|
| `data/nearest_black_holes/` | the owner's sheet, the research, `build.py` (wrote and revises the tabs), `validation.md` |
| `hybrasil/data/black_holes_loader.py`, `models/black_hole.py` | the tabs as `BlackHole` rows |
| `hybrasil/viz/black_holes.py` | the figure and the info panels |
| `hybrasil/views.py` | `LISTED_VIEWS["nearest-black-holes"]`, kind `"black-holes"` |
| `tests/test_black_holes_view.py`, `tests/test_browser.py` ("Nearest Black Holes") | what is pinned |

Read `bursts.md` first: this view is built the same way and this file says what differs.

## The data

- **The lists are the owner's sheet**, checked against its sources on 4 Dec 2026
  (`data/nearest_black_holes/validation.md`): what passed, what changed, the owner's rulings and
  what is still open.
- **Two tabs, two standings.** The confirmed tab holds 125 ranked rows; the candidates tab ranks 97:
  55 of the owner's 99, 29 Gaia DR4 candidates, 12 disputed candidates in star clusters (below) and the
  nucleus of M63.
- **Gaia DR4's black holes went in on 18 Dec 2026** (`data/gaia_dr4_black_holes/`; Gaia Collaboration,
  Mazeh et al. 2026, arXiv:2612.04279, and its archive table `gaiadr4.bh_two_body_orbit`). The 23 new
  "solid" ones, Gaia BH4 to BH26, are Confirmed rows, so the confirmed tab holds more than a hundred and
  Gaia BH21 is rank 1. The table's 29 "uncertain" ones are candidates with the status `Gaia DR4 candidate`,
  a legend group of their own, named by archive id (`Gaia-BHOI-nnn`). The 71 the Gaia team itself refutes
  were not added. A distance is 1000 / (parallax less the table's parallax bias), inferred and orange.
  Each row was inserted at its place by distance; nothing was sorted.
- **Izanamisia went in on 19 Dec 2026** (`data/microlensing_black_hole_2026_12/`; Kaczmarek et al. 2026,
  arXiv:2612.06217): the lens of the microlensing event GaiaDR4-ULENS-0826 and the paper's one "golden"
  black hole, a Confirmed row whose System type is `Isolated lens`, as OGLE-2011-BLG-0462's is, and one
  rank ahead of it. Mass and distance are the paper's Table 3. The position is the lensed star's in the
  Gaia DR4 archive, the paper printing none, and `Position source` says so. The paper is a preprint, which
  `Checked` says. Its three "silver" and four "bronze" candidates were not added.
- **Gaia BH1, BH2 and BH3 took Gaia DR4's values on 19 Dec 2026** (`data/gaia_bh1_bh3_and_proxima_2026_12/`): mass,
  period and distance from the same archive table, worked out as BH4 to BH26 were. Each row keeps what it held
  before (its discovery paper's values) in Mass detail, Distance basis, Source and `Checked`, so the panel shows
  both; the discovery paper is listed as `Discovery, earlier values`. No rank changed. The position is still the
  owner's sheet's.
- **What was ruled out stays on the candidates tab, unranked and undrawn** (the owner, 17 Dec 2026):
  44 survey candidates whose `Status` is `Contradicted by Gaia DR4` (the orbit DR4 measured leaves no
  room for a black hole) and 8 nuclei marked `Upper limit only` (the paper gives a ceiling on the mass,
  not a mass). `black_holes_loader.NOT_DRAWN` names both and the loader skips them. Until then the
  confirmed tab had 110 rows, those eight and M63 among them (`data/corrections_2026_12/`).
-  A name is on one tab only:
  Gaia BH1 is confirmed, so the candidates tab does not list it.
- **A `BlackHole` is in light years**, the tabs' own unit, with (x, y, z) on galactic axes.
  `tab` is `"confirmed"` or `"candidate"`; `confirmed` is true for a row of the confirmed tab
  whose Status reads Confirmed, and for nothing else.
- **They are the nearest known**, not the nearest there are. A black hole is found by what it
  does to a companion, to infalling gas or to the light of a star behind it. The title and the
  Sun's panel say so.
- **A disputed candidate is a cluster with a published, unconfirmed claim of a central black
  hole** (the owner's rule, 5 Dec 2026): Status `Disputed candidate`, Intermediate mass, listed
  out to the farthest black hole on either tab. G1 in Andromeda and twelve globular clusters of
  the Milky Way qualify. Mass and distance are the most recent published; the rival values and
  the case against are in Mass detail, Distance basis and Checked. A cluster with an upper limit
  only is not listed. `validation.md` has the list and what was read.
- **Every row has a `Links` cell**, read by `bursts_loader.parse_links()` and drawn as the
  panel's Sources list, and a `Checked` cell: what the check found for that row.
- **Eleven active nuclei are confirmed by activity alone**, and eight gas-dynamical masses are
  marked ROUGH. Both are confirmed rows and drawn filled; the panel's Notes and Checked rows carry the
  caveat as the tab words it.

## The scene

- **Units are Mly** (`meta.units = "Mly"`). The rows run from 32 light years to 53.8 million,
  and in kly the half-width (59,200) would put the camera's reach past its fixed depth range
  (`three-renderer.md`, rule 1). The panel writes every distance in light years.
- **The Sun is the origin**, on galactic axes. The backdrop is for looks
  (`themes.OPTIONAL_GALACTIC_SKY`, as in Nearest Galaxies). No Play: nothing
  here has a motion on its tab.
- **One marker per row** (`marker()`):
  - shape by mass class: a disc for stellar mass, a diamond for intermediate mass, a square for
    supermassive;
  - **filled where confirmed, a ring where not**: a candidate is drawn hollow, the way a
    candidate planet is (transparent fill, an edge in its group's colour, never smaller than
    `RING_SIZE`);
  - colour and legend group by standing (`GROUPS`): the three mass classes of the confirmed,
    then the candidates by how they were put forward: the Gaia survey's 48 that DR4 does not contradict, the two single
    studies, the five their own paper calls likely spurious, and the 13 disputed: 12 claims in
    star clusters (hollow diamonds, being intermediate-mass) and M63's nucleus (a hollow square).
- **The map opens at true distances**, as every other view does (the owner, 5 Dec 2026; it
  opened compressed until then). Drawn true, all 141 stellar-mass rows and every candidate are
  under the Sun's marker until the reader zooms in. **Compress distances** (`COMPRESS_SET`,
  `default: False`, `r0` 10 light years) spreads them out, with shells at each power of ten from
  100 light years to 10 million.
- **Andromeda's distance** (`ANDROMEDA_SET`, on to begin with): a sphere round the Sun at the
  distance of the Andromeda Galaxy, as a yardstick. The radius is the distance of the galaxy's
  own black hole on the confirmed tab (`ANDROMEDA_NUCLEUS`, 2.45 million light years), so the
  map agrees with itself. It is a reference of its own, not part of that marker: the line is the
  Sun's, and hiding the black hole or its group leaves it drawn (the owner, 5 Dec 2026).
- **Direction aids**: the three galactic axes, a ring in the plane of the Milky Way and a sphere,
  both at 50 Mly, and the edge of the Milky Way's disc as a ring about its own black hole's
  place (the 100 Nearest Galaxies tab's diameter).
- **Even more features**: Compress distances, Lines from the Sun (one per row, owned by it,
  dotted to a candidate), Andromeda's distance and Size by mass (`mass_size()`: the logarithm of the mass; a row with
  no single figure on its tab keeps its size).

## Viewer: what this view added

- **A kind of its own**, `"black-holes"`, listed under Other (`web-app.md`); `KIND_NAMES` names
  it in a search hit. Nothing else: the JavaScript holds no view id.

## Not done

- The owner has ruled on four calls (5 Dec 2026, `validation.md`): Omega Centauri stays disputed,
  NGC 6397 is refuted and off the tab, M80 and the clusters with an upper limit only stay out.
- A hover distance reads in Mly ("0.0016 Mly from the Sun"); the panel has it in light years.
- The nearest rows are not drawn in the Nearest Galaxies view, as the bursts are.
- A black-hole binary with a full orbit could be drawn as a `StarSystem`; none is.
- No link from a nucleus to its galaxy's row on the 100 Nearest Galaxies tab.
