# Nearest Pulsars and Magnetars

The view of two workbook tabs, **100 Nearest Pulsars** and **Magnetars**: the pulsars nearest the
Sun and every magnetar with a distance, on one map. It is listed under the **Other** System Type
(kind `"pulsars"`, 6 Dec 2026).

| Where | What |
|---|---|
| `data/nearest_pulsars_and_magnetars/` | the owner's research files, `atnf.py` (the ATNF database, read without psrcat), `research.py` (makes `list.json`), `build.py` (wrote the tabs; `revise` rewrites them), `validation.md` |
| `hybrasil/data/pulsars_loader.py`, `models/neutron_star.py` | the tabs as `NeutronStar` rows |
| `hybrasil/viz/pulsars.py` | the figure and the info panels |
| `hybrasil/views.py` | `LISTED_VIEWS["nearest-pulsars"]`, kind `"pulsars"` |
| `tests/test_pulsars_view.py`, `tests/test_browser.py` ("Nearest Pulsars and Magnetars") | what is pinned |
| `data/voyager_pulsar_map/`, `hybrasil/web/opening/golden-record/`, `tests/test_voyager_map.py` | the Voyager pulsar map and the opening (below) |

Read `black-holes.md` first: this view is built the same way and this file says what differs.

## The data

- **The pulsar tab is the ATNF Pulsar Catalogue 2.9.0**, every pulsar as near as the hundredth by
  the catalogue's best-estimate distance (100 rows; 102 until 17 Dec 2026, when two
  came off as duplicates). **The magnetar tab is the McGill
  Online Magnetar Catalog** and the owner's files for what McGill lacks (35 rows).
  `validation.md` says what was checked and what changed.
- **Two fields say what a distance is worth**, and the view draws them:
  - `confidence`, pulsars: `measured` (25: a parallax, an association, hydrogen absorption) or
    `model` (75: the dispersion measure through a model of the Galaxy's electrons). The tab holds
    both models' answers (`dm_ymw16_kpc`, `dm_ne2001_kpc`); for rank 1 they are 0.092 and 1.153
    kpc. **Ranks 1 to 13 are all model values**, so the top of the list is a model's output.
  - `standing`, magnetars: `published` (28) or `assumed` (7). An assumed distance is one a paper
    on that source adopted, or, where no paper states any, the median of the Milky Way's
    confirmed magnetars on the tab (the owner's rule, 6 Dec 2026; `research.py`, `ASSUMED`).
    Nothing measures it. **An assumed row has no rank, enters no count and is not in the default
    picture.**
- **Field, age and power are proxies** (`3.2e19 sqrt(P Pdot)`, `P / 2 Pdot`,
  `4 pi^2 I Pdot / P^3`), computed from the spin and its slowing for an ideal dipole. The panel
  labels each one a proxy; none is a measurement.
- **Proper motion is ATNF's** (`PMRA`, `PMDEC`, the RA part times cos Dec), for 38 pulsars and 7
  magnetars; five pulsars ATNF gives in ecliptic coordinates only, turned to RA and Dec
  (`atnf.proper_motion`, orange). `Transverse speed` and `Sky-plane velocity X/Y/Z` are inferred
  from it and the row's distance (`calculations.transverse`).
  **They are not space velocities**: no row has a radial velocity, the Sun's own motion and the
  Galaxy's rotation are not taken out, and each scales with a distance that for most rows is a
  model's.
- **A brown dwarf is a planet and a white dwarf a star** (`docs/hybrasil-instructions.md` §6); a
  neutron star is neither tab's business. These tabs have no `System / Host` column, so
  `catalog_loader` takes neither for a star system.

## The scene

- **Units are kly** (`meta.units = "kly"`). The pulsars are inside 1.3 kly and the farthest
  magnetar, in the Small Magellanic Cloud, is at 203.5; the half-width (224) is well inside the
  camera's fixed depth range (`three-renderer.md`, rule 1). The panel writes every distance in
  light years.
- **The Sun is the origin**, on galactic axes; the backdrop is for looks
  (`themes.OPTIONAL_GALACTIC_SKY`). No Play.
- **One marker per row** (`marker()`), shape and colour by kind (`KINDS`, `kind_of()`): a disc for
  a pulsar, a smaller disc of another colour for a millisecond pulsar, a disc of a third colour
  for a rotating radio transient, a diamond for a magnetar, a square for a pulsar that has burst
  like one. The viewer draws discs, diamonds and squares and nothing else, so the transients are
  told apart by colour, not by a triangle.
- **Hollow means not established** (`NeutronStar.solid`): a pulsar at a model distance, a
  magnetar candidate, or a magnetar at an assumed distance. That is three meanings for one
  marker, so **every legend group that is hollow says so in its title**
  (`group_of()`: "Pulsars: model distance (hollow)", "Magnetar candidates (hollow)", "Magnetars
  at an assumed distance (hollow)"), and the Sun's panel says which is which. A group is all
  hollow or all filled; `tests/test_pulsars_view.py` pins it.
- **The map opens at true distances**, framed on the whole scene, with every switch off: the 100
  pulsars are under the Sun's marker until the reader zooms in (double-click the Sun, or
  Compress distances). The title and the Sun's panel say they are inside 1,300 light years.
- **Direction aids**: the three galactic axes, a ring in the plane of the Milky Way, the edge of
  the Milky Way's disc about the magnetar at the Galactic centre (SGR J1745-2900, 3 arcsec from
  Sgr A*), and spheres round the Sun at 1,000 and 10,000 light years.
- **Even more features**, all off to begin with:
  - **Compress distances** (`r0` 30 light years), with a third sphere at 100,000 light years.
  - **Lines from the Sun**, one per row, owned by it, dotted to a hollow marker.
  - **Distance model range** (`model_range()`): for each model pulsar a line along its direction
    from the YMW16 distance to the NE2001 distance. The marker is at the catalogue's best
    estimate, which is YMW16's for all but PSR J1741-2054 (held to an association's limits).
  - **Assumed distances**: the seven magnetars' markers carry `meta.optional`, so they exist only
    while this is on; their lines are owned by them and go with them.
  - **Size by magnetic field** (`field_size()`): the logarithm of the dipole field; a row with
    no field keeps its size.
  - **Motion across the sky**: an arrow per row with a proper motion, its length the travel in
    `ARROW_YEARS` = 100,000 years (300 km/s is 100 light years), built by
    `star_motion.arrow_points()`. A magnetar's arrow is too short to see at the full scale.

## The Voyager pulsar map (7 Dec 2026)

- **A third tab, Voyager Pulsar Map**: the fourteen pulsars of the map on the Pioneer plaques and the
  Voyager Golden Record cover, one row per line, numbered clockwise from the line to the Galaxy's
  centre (`tab = "map"`, `map_line`). `data/voyager_pulsar_map/research.py` holds the
  identifications (W. R. Johnston's reading of the diagram, 2007; the integers are OEIS A350136 too)
  and builds every other cell with the pulsar tab's own row builder (`pulsar_row`), so a pulsar on
  both tabs has the same numbers on both.
- **They were chosen for timing and direction, not nearness.** Three are on 100 Nearest Pulsars
  (Vela, B0950+08, B1929+10); the other eleven lie 1,400 to 13,000 light years out and are the map
  tab's alone. Three of the fourteen have model distances and are hollow.
- **Each identification is checked twice** (`tests/test_voyager_map.py`): the period written along
  the line against the catalogue's, and the line's direction against the pulsar's longitude, both
  as Johnston read it and as `make_opening.py` measures it in NASA's photograph (within 2 deg).
- **The set** (`MAP_SET`, "Voyager pulsar map", off): the eleven extra pulsars carry
  `meta.optional`, so they exist only while it is on, in two legend groups of their own ("Voyager
  map pulsars: measured distance", "…: model distance (hollow)"); they enter no count, no title
  figure and no other set. Fourteen gold lines from the Sun, each owned by its pulsar, and a
  fifteenth to the Galaxy's centre, owned by the Sun: **the viewer hides a line with its set only
  if it has an owner.** A map pulsar's panel says which line it is and what the map wrote.
- **The drawn lines are not the etched ones' length.** The map's distances are those of 1971 and
  off by factors of several; the directions agree.
- **The opening** (`meta["opening"]`, `OPENING_SET`): the view opens on NASA's photograph of the
  record's cover, whole, zooms in to its pulsar map and fades into the map drawn in the scene,
  where the camera stays until the reader moves it or presses Orient. The view declares it; the viewer
  plays it knowing no view by name (`web-app.md`, "Opening"). Its switch, "Golden Record
  opening", is the one set here that is on by default, and is remembered across visits.
- **The opening's note** (`OPENING_NOTE`, 13 Dec 2026): what the record and its map are, and
  that the etched lengths are 1971's distances, which is why the scene's lines do not lie over
  the etching once the picture fades.

## Viewer: what this view added

- **A kind of its own**, `"pulsars"`, listed under Other (`web-app.md`); `KIND_NAMES` names it in
  a search hit. Nothing else: the JavaScript holds no view id.
- **An opening** (`scene.opening`) and **a set that is remembered** (`persist`), both generic
  (`web-app.md`, "Opening").

## Not done

- **A magnetosphere panel** (`TODO.md`): the owner's `user_magnetosphere.svg` and the
  field-falloff formulas of `CALCULATIONS.md`. The info panel draws no diagrams today.
- **Unverified inputs on the tabs** (`validation.md`): RCW 103's 3.3 kpc, SGR J1830-0645's timing
  and Swift J1555.2-5402's derivative; McGill is frozen at Nov 2020 and no search was made for
  magnetars confirmed since.
- **Left as they are, to revisit** (`TODO.md`, low impact): the two thermal neutron stars
  (J1856-3754, J0720-3125) are off the tab, and eight pulsar distances stand at ATNF's best
  estimate rather than 1/parallax.
- No rotating radio transient has its own marker shape.
- `research/` is git-ignored, so `research.py` runs only where the ATNF database has been
  fetched. The arithmetic it rests on is tested from literal inputs.
