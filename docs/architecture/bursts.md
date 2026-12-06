# Nearest Bursts

The view of three workbook tabs, **100 Nearest FRBs**, **100 Nearest GRBs** and **Magnetar
Giant Flares**: where fast radio bursts and gamma-ray bursts come from, seen from the Sun. It
is listed under the **Other** System Type (kind `"bursts"`), and the Nearest Galaxies view borrows its
nearest rows.

| Where | What |
|---|---|
| `data/bursts/` | the research, `build.py` (made the tabs), `revise.py` (rewrites them), `validation.md` |
| `hybrasil/data/bursts_loader.py`, `models/burst.py` | the tabs as `Burst` rows |
| `hybrasil/viz/bursts.py` | the figure, the info panels, the Galaxies overlay, Play's timeline |
| `hybrasil/mechanics/light_travel.py` | the Sun's past light cone, which Play places each burst's light with |
| `hybrasil/views.py` | `LISTED_VIEWS["nearest-bursts"]`, kind `"bursts"` |
| `tests/test_bursts_view.py`, `tests/test_browser.py` ("Nearest Bursts") | what is pinned |

Read `galaxies.md` first: this view is built the same way and this file says what differs.

## The data

- **The lists are the owner's sheet** (`data/Burst_distance_rankings.xlsx`, not committed),
  checked against the catalogues it names. `data/bursts/validation.md` says what passed,
  what changed (two FRB pairs merged, two FRBs added, six GRBs ruled in and six dropped) and
  what is open.
- **A GRB the sheet lacks enters by a ruling** (`research/grb_rulings.json`): an arcsecond
  afterglow position and a redshift of the galaxy or cluster there, and then only as tentative.
- **An FRB source carries its discovery burst** (`research/frb_measures.json`): the telescope,
  fluence, width and frequency of the first burst found. Other bursts of a repeater differ.
- **They are the nearest with a known distance**, not the nearest there are. Most bursts have
  no distance, and both lists follow where telescopes look: the FRBs crowd toward declination
  +70. The view's title says so.
- **A `Burst` is always in Mly.** The FRB and GRB tabs are in Mly; the flares tab is in kly and
  the loader converts (`TABS`).
- **Every distance names what it rests on.** A GRB's `Redshift source` is the circular or paper
  that measured the redshift (`research/grb_redshift_sources.json` for the fifty the owner's sheet
  gave without one) and says "Not secure" where the galaxy's link to the burst is in doubt. An
  FRB's `Distance source` is the paper its redshift is from, or the paper that gives its host's
  distance (`research/frb_distance_sources.json`). GRB 170817A alone among the GRBs has a measured
  distance and no `Redshift z`.
- **Every row has a `Links` cell**: one `label: address` per line, read by
  `bursts_loader.parse_links()` into `Burst.links` and drawn as the info panel's Sources list.
  Only an `http(s)` address is taken, since the viewer makes it a link. `data/bursts/links.py`
  builds them from the row's own source cells and never guesses one: a circular and an arXiv paper
  are addressed by their number, and a journal paper's DOI is taken from Crossref only on an exact
  journal, volume and page match. It fetches every address; one that does not answer is left off.
  Rebuild order: `research.py`, `links.py`, `research.py`, then `revise.py write`.
- **A distance from a redshift is comoving**: where the source is now. The light-travel time is
  beside it. Both use the sheet's cosmology (flat, H0 70, Omega_m 0.3), written in
  `data/bursts/research.py` and again in `mechanics/light_travel.py` for Play;
  `tests/test_light_travel.py` holds the two together.
- **Every row has a light-travel time** (4 Dec 2026). Where the distance is a host's or a
  magnetar's measured distance and there is no redshift (seven FRB sources, all seven flares),
  it is that distance's: the lookback time to the redshift whose comoving distance it is
  (`research.py`, `travel_myr`), which nearer than 100 Mly is the distance in light years to
  under 1%. Those fourteen cells are INFERRED and orange. The flares tab holds it in kyr and the
  loader converts, as it does the distances.
- **Magnetar giant flares are a kind of their own** (`kind == "flare"`), never GRBs.

## The scene

- **Units are Mly** (`meta.units = "Mly"`). The half-width is about 7,300, inside the camera's
  fixed depth range.
- **The Sun is the origin**, on galactic axes. The backdrop is for looks
  (`themes.OPTIONAL_GALACTIC_SKY`, as in Nearest Galaxies). No burst has a
  measured motion, and none moves: Play sends its light (below).
- **One marker per burst** (`marker()`):
  - shape by kind: a disc for an FRB source, a diamond for a GRB, a square for a giant flare;
  - colour and legend group by class (`CLASS_GROUPS`);
  - a ring where the row is not `confirmed` (a doubtful host, redshift or origin);
  - a white edge on a GRB seen with its supernova or kilonova.
- **Direction aids**: the three galactic axes, a ring in the plane of the Milky Way and a sphere,
  both at 5,000 Mly.
- **Even more features**: Compress distances (`r0` 0.01 Mly, so the map is a logarithm all the
  way in to the Milky Way's magnetars; shells at 0.1, 10, 100 and 1,000 Mly) and Lines from the
  Sun (one line per burst, owned by it, so a class switched off takes its lines).

## Play: light on its way (4 Dec 2026)

Each burst's light leaves its source, crosses space and lands on the Sun on the date it was
detected. Emission spans five billion years and the arrivals 48 (5 March 1979 to 10 October
2026), so one timeline cannot show both: a million years before arrival every burst's light is
already nearer than Andromeda. Play is **two acts**, `PULSE_STEPS` frames each, and a last frame
that is today.

- **The journey.** The Sun's past light cone, drawn as a pale sphere, shrinks at a steady rate
  *on the screen* from just past the farthest source to the light years the arrivals cover. A
  source sends its light as the sphere passes it, and the light rides the sphere in.
  - The readout says how long ago ("3.42 billion years ago · 63 on their way").
  - Steady on the screen means the time per frame depends on the map: with **Compress
    distances** on, the sphere crosses each decade of distance in the same time and the Milky
    Way's magnetars get their moment. It is the better way to watch this act.
- **The arrivals.** Calendar time, linear, from 1 January of the year before the first arrival
  to 1 January of the year after the last (`pulse_timeline()`), with the camera brought in to
  that many light years. Each burst's light comes in from its own direction at a light year a
  year, past shells at 10, 20, 30 and 40 light years, and lands on its date. The readout is the
  date and the count ("2020-06-19 · 109 of 207 arrived"); its tooltip names the latest.
- **Today**, the last frame, is the scene as it opens: nothing in flight. Play stops there and
  starts again from the beginning when pressed. The range menu beside Play offers either act
  alone.

What makes it honest:

- **The light cone** (`mechanics/light_travel.py`). Light that arrives today was, a time t ago,
  a comoving distance `chi(t) = c * integral dt / a` from here, whatever sent it. The map draws
  each source at its comoving distance, where it is now, so in the map's own coordinates every
  burst's light is on one sphere of radius chi, and a source sends when chi equals its distance.
  That is the tab's Light-travel time, to the tab's rounding (a test pins it). The sphere
  shrinks faster than light early on because space was smaller then.
- **No cosmology in the JavaScript.** Python integrates the cone into a table
  (`cone_table()`, shipped as `pulses.cone`) and the viewer interpolates it, straight in log-log;
  `light_travel.remaining_mly()` and `travel_years()` are the same two lookups, and the browser
  test compares them.
- **A dotted line is an inferred time** (`travel_inferred()`: the row has no redshift). Fifteen
  rows: the fourteen above and GRB 170817A, whose time has rested on NGC 4993's measured distance
  since the tab was made. The panel's Light-travel time row says so.
- **The dates are detections.** They crowd after 2018 because that is when CHIME began, a
  repeater is its first burst only, and only the GRBs carry a time of day (not used: a frame of
  the arrivals is two months). The Sun's panel says the first two.

In the scene:

- `meta.pulses` (`cone`, `far`, `span`, `epoch`, `half`, `size`, `cone_colour`, `total`) and a
  `drift` with three ranges over the moment s: 0 to 1 the journey, 1 to 2 the arrivals.
- A body's `pulse.arrive` is its arrival in years before `epoch`. Its distance and direction are
  its position.
- A line with `flight` (an act's number) is drawn while its owner's light is in flight in that
  act: the line of sight in the journey, whatever the Lines from the Sun switch says, and in the
  arrivals a second line, the last light years of the same one. The whole line is not drawn in
  the arrivals because it cannot be: built from a source billions of light years out, single
  precision puts its near end a hundred light years off the Sun.
- A line with `act` is drawn only during that act (the light-year shells).


**Andromeda's distance** (`ANDROMEDA_SET`): a sphere round the Sun at 2.532 Mly, the 100 Nearest
Galaxies tab's distance for M31, owned by the Sun's marker and off by default. It is to this view
what the reference orbits are to a star system. The farthest burst is some 2,500 times as far, so
it shows once the distances are compressed or the camera is at the Sun.

## Four switches that draw more than a burst is

A burst is a direction and a distance. Each of these draws something else, is off by default, and
says in its tooltip what it is not. Each trace is owned by its burst (`meta.owner`) and belongs to
its set (`meta.optional`), so a class switched off takes them with it.

- **Expansion arrows** (`EXPANSION_SET`, lines): how far the expansion of space carries the source
  in a billion years at today's rate, `H0 x D`, straight away from the Sun. Every arrow is 7.2%
  of its burst's distance. **It is not a measured motion**: no burst has one. No arrow nearer
  than `FLOW_MIN_MLY` (30 Mly), where a galaxy's own motion is as large as the expansion.
- **Gamma-ray burst jets** (`JETS_SET`, meshes): two cones meeting at the burst, along the line
  of sight, since a burst is seen because one jet points here. **Direction only**: the length
  (`JET_FRACTION` of the distance) and the width are the drawing's.
- **Host galaxies** (`HOSTS_SET`, meshes): a disc where the host is. **A stand-in**: the Milky
  Way's diameter, facing the Sun, because no host's size or tilt is on the tabs. The Milky Way,
  the Large Magellanic Cloud and Andromeda take their diameter from the 100 Nearest Galaxies tab
  (`HOST_DIAMETER_KLY`), and the Milky Way's disc is its own plane about its centre, drawn once.
- **Size by brightness** (`SIZE_SET`, the viewer's `altSize`): the fluence received here, on a
  logarithmic scale per kind (`brightness_size()`): gamma rays for a GRB, the discovery burst's
  radio fluence for an FRB source. **It measures the telescope and the distance as much as the
  burst.** A row with no fluence keeps its size; no flare has one on its tab.

The panel adds two computed rows: Receding at (`recession_kms()`) and a GRB's Energy if isotropic, as if sent
equally all ways (`energy_erg()`: `4 pi D_L^2 S / (1 + z)`, in the detector's band).

## What the map still leaves out

- A measured motion, a host's real outline, a jet's real size.
- In Play: every burst of a repeater but its first, the time of day, and a source's own motion
  through space (the cone assumes it rides the expansion).
- Scattering and rotation measure of an FRB, and every burst of a repeater but its first.
- Distances inferred from dispersion measure alone.

## The Nearest Galaxies overlay

`overlay_traces(bursts, limit_kly)` returns the bursts within the Galaxies view's range
(`galaxies.RANGE_KLY`, 2,600 kly) as markers in kly, each in the optional set `OVERLAY_SET`
(`"bursts"`), with panels in kly. Five rows qualify: FRB 200428, the three giant flares of
known magnetars, and GRB 070201 (a candidate flare in M31). `views._nearest_galaxies` loads
the bursts and hands them to `build_galaxies_figure`.

## Viewer: what this view added

All data-driven; the JavaScript holds no view id.

- **A kind of its own**, `"bursts"`, listed under Other (`web-app.md`); `KIND_NAMES` names it in a search hit.
- **Marker shape** (`body.shape`, from Plotly's `marker.symbol`): `markerTexture()` draws a
  diamond or a square; anything else is the disc every body has been. The legend's swatch
  follows.
- **No Bands button for a scene that is not in AU.**
- **A hover distance under one unit** is written to two significant figures, not as "0.0".
- **A body's own mesh may belong to an optional set** (`band.optional`): `ownerShown()` draws it
  only while its owner is shown and its set is on. It has no legend row.
- **The list's caption says "view"** when every entry listed is one.
- **Light on its way** (`sys.pulses`): `buildPulses()`, `pulseFrame()`, `placePulses()`. All the
  light is one `THREE.Points`, redrawn each frame from the bodies the legend shows; the cone is
  three unit circles scaled to its radius. `refreshOwnedLines()` reads `flight` and `act`.
  Entering the arrivals flies the camera in and leaving flies it back to where it was. A scene
  with `pulses` opens on its last frame and Play does not loop.

## Not done

See `TODO.md`, "Bursts": the recalled classes to re-read, the short-burst host papers, one scale
for the FRB fluences, real hosts, a sky-map projection.
