# Nearest Galaxies

The view of the workbook's **100 Nearest Galaxies** tab: every row as a galaxy in the Local
Group, where it is, how big it is and where it is going. It is the first thing the viewer draws
that is not a star or a star system, and listed under the **Other** System Type (kind `"galaxies"`; it had a Galaxies type to itself until 5 Dec 2026).

| Where | What |
|---|---|
| `hybrasil/data/galaxies_loader.py`, `models/galaxy.py` | the tab as `Galaxy` rows (data layer; `catalog.md` rule 11) |
| `hybrasil/viz/galaxies.py` | the figure and the info panels |
| `hybrasil/views.py` | `LISTED_VIEWS["nearest-galaxies"]`, kind `"galaxies"` |
| `hybrasil/viz/three_viewer.py` / `.js` | what the scene carries and how the viewer draws it |
| `tests/test_galaxies_view.py`, `tests/test_browser.py` ("Nearest Galaxies") | what is pinned |

Read `star-motion.md` first: this view reuses that machinery (a listed view, grouped legend
rows, owned lines, motion frames, optional sets, compressed distances) and this file only says
what is different.

## The scene

- **Units are kly** (`layout.meta.units = "kly"`), thousands of light years, the tab's own unit.
  The camera's depth range is fixed at 1e-8..1e6 scene units for every scene
  (`three-renderer.md`, rule 1); the tab reaches 2.5 million ly, so a scene in plain light years
  would open with the camera beyond the far plane. In kly the half-width is 2,600 (`RANGE_KLY`, the owner's figure; M31, the farthest row, is at 2,532).
- **The Sun is the origin**, on galactic axes, exactly as the tab's X, Y, Z columns are. A small
  green Solar System marker sits there and opens the Solar System.
- **The Milky Way is drawn at its centre**, not at the Sun. The tab gives it distance 0 (the Sun
  is inside it); `position_kly()` puts its marker at `distance_gc_kly` along +x.
- **The Milky Way backdrop is for looks** (the owner, 5 Dec 2026;
  `meta.sky = themes.OPTIONAL_GALACTIC_SKY`). The panorama is the Milky Way seen from inside, so it
  is not what is seen from where this map looks. It is on by default, as in every scene, and the
  Sky button's tooltip says what it is (`frames.md`).
- **Play runs 500 million years either side of today** (2 Dec 2026, the owner's span), along
  modelled orbits. See "Motion over time" below.

## One galaxy

- **Marker**: sized by absolute magnitude (`marker_size`), coloured by parent group. A row whose
  confidence is not `confirmed` (candidate or disputed) is a ring, never smaller than
  `RING_SIZE`: a smaller ring closes up into a dot.
- **Outline** (`outline_axes`, `outline_mesh`): a translucent mesh at the galaxy's true size,
  semi-major axis half the tab's Diameter. Too small to see until a double-click frames it
  (`zoom_half` is 2.5 radii).
  - a row with an inclination and a position angle is a **disc**: a circle tilted by the
    inclination about the position-angle axis. The tab holds no near side, so the edge a quarter
    turn anticlockwise on the sky from the position angle is drawn nearer. That is right for
    M31 (its north-west edge is the near one) and unchecked for the others; the panel says so.
  - the Milky Way is a disc in z = 0 about its centre;
  - any other row with an ellipticity and a position angle is an **ellipse** flat on the plane
    of the sky as seen from the Sun; a row missing either is a **circle**.
  - Position angles are from north through east; `sky_axes()` builds north and east at a
    direction from the north celestial pole's galactic coordinates (`NORTH_POLE_LB`).
- **Arrow**: 100 Myr of travel (`KLY_PER_KMS`), blue if the galaxy is approaching and red if
  receding in the frame shown.
  - With a proper motion: the whole galactocentric velocity (`velocity_gc_kms`), legend group
    "Space velocity". Dashed where the proper motion's uncertainty is over half its size
    (`weak_motion`).
  - With a radial velocity only: the line-of-sight part, thinner, legend group "Radial velocity
    only".
  - **Two frames** (the Velocity Frame button): the Milky Way's rest frame, which is what the
    tab's velocity columns are in, and the Sun's, which subtracts `SUN_GC_KMS`. That constant is
    the solar motion the tab's velocities were computed with (`data/nearest_galaxies/research.py`,
    `FRAME_NOTE`); a test checks that the solar-frame velocity gives back every row's measured
    radial velocity. Change one, change the other.

## Even more features

Five optional sets, all off to begin with.

- **Group by galaxy type** (`alt_group`): the legend and the colours switch from parent to
  type. See "Viewer" below.
- **Compress distances** (`compress`, `r0` 50 kly): as Brightest Stars, with shells at 100 and
  1,000 kly.
- **Milky Way satellite plane (VPOS)** and **M31 satellite plane**: rings and diameters in the
  published plane through the host (`PLANES`). The normals are Pawlowski, Kroupa & Jerjen 2013
  (the VPOS-3 fit, and the 19-galaxy Great Plane of Andromeda fit); the radii are the
  structures' reach. They are constants in the code with their citations, not workbook values.
- **Bursts and magnetar flares** (`bursts.OVERLAY_SET`): the fast radio burst sources and magnetar
  giant flares within `RANGE_KLY`, five of them, drawn as the Bursts view draws them
  (`viz/bursts.py`, `overlay_traces()`; `bursts.md`). Absent when the workbook has no burst tabs.

## Viewer: what this view added

All of it is data-driven; the JavaScript holds no view id.

- **A kind of its own**: `views.system_kind()` returns a listed view's own `kind` field, else
  `"motion"`. The dropdown lists a kind with no button under Other (`web-app.md`).
- **Any unit but AU reads "N <units> from the Sun"** in the hover tooltip.
- **Alternate grouping** (`scene.altGroup = {set, heading}`, bodies' `altGroup` / `altColor`):
  `bodyLook()` is the one place that says which group and colour a body has now; the legend,
  the markers (`recolour()`) and owned meshes all read it. Switching shows every body again,
  since the rows that hid them are gone.
- **A mesh with an owner** (`meta.owner` on a `Mesh3d` that is not a solvent band): hidden with
  its owner (`ownerShown`, `applyBand`), coloured with it, and mapped vertex by vertex through
  the distance compression from the points it was built with (`applyCompress`). All of them
  share one legend row, under the scene's `bandHeading`. **A solvent band never has an owner**:
  `figure_to_scene` drops the field for one, and every branch tests it, so the band rule in
  `CLAUDE.md` is untouched. `test_app_a_star_system_after_the_galaxies_still_draws_flat_bands`
  pins that.
- **Compression without Play**: `placeStill()` places the bodies of a scene that declares
  `compress` and no `drift`. (This view has had Play since 2 Dec 2026; the path is kept for a
  view built without the Milky Way's masses, which has none.)
- **A line of an optional set** carries `meta.optional` through `figure_to_scene` (the planes).

## Motion over time (2 Dec 2026)

An arrow is a straight line, and a satellite's path over the same time is an orbit, so Play
does not run the arrows on. It carries each galaxy along an orbit integrated under gravity.

- **The model** (`mechanics/galactic_orbits.py`, pure numpy):
  - **Three hosts**: the Milky Way, the Large Magellanic Cloud and Andromeda (`HOST_NAMES`).
    Each is a rigid mass that moves under the pull of the other two. Every other galaxy with a
    space velocity, and the Sun, is a massless tracer in their summed field.
  - **Masses are the tab's cells, taken as they are.** A host is an NFW halo of the tab's halo
    mass out to r200 and a point mass beyond. The Milky Way also has a Miyamoto-Nagai disc and
    a Hernquist bulge sharing the tab's stellar mass.
  - **One fitted number**: the Milky Way halo's concentration (14) is the value at which that
    model turns at the tab's own rotation speed, 229 km/s at the Sun. A test holds it there
    (`tests/test_galactic_orbits.py`). The other shape constants are assumed and named in the
    module.
  - **Leapfrog**, 0.5 Myr steps, run forward and backward from today, sampled every 2.5 Myr:
    401 points a path.
- **What it leaves out.** Dynamical friction, tides and mass loss, the growth of haloes, M33
  (not on the tab), every galaxy's own gravity but the hosts', and the errors on the measured
  velocities. A path is one orbit in one assumed field, not a measurement. The panel says so
  on every moving galaxy (`ORBIT_NOTE`), and a path from a WEAK proper motion is dashed.
- **How far to trust it.** For the six near satellites whose orbit is short enough to reach
  its closest point inside the window, the model's pericentre is within a quarter of the tab's
  published one, each of which came from a potential of its own (a test pins this). Further
  out, and further from today, a path depends more on the assumed masses than on the data.
- **Who moves** (`has_orbit`): the 73 galaxies with a whole velocity on the tab, the Milky Way
  (pulled by the other hosts), and the Sun (about two laps of the Galaxy each way).
- **Who has no orbit** (32 rows, `motion_row` says why in the panel): no proper motion.
  22 are Andromeda's satellites. A literature search for their motions (2 Dec 2026) is in
  `data/nearest_galaxies/motion_search.md`; it gave Andromeda XVI a published velocity vector,
  drawn dashed because the proper motion behind it is unpublished (`weak_motion`).
- **Who is carried** (`rides_with`, `carried_paths`; 4 Dec 2026): those 22. Andromeda moves
  about 120 kly nearer in 500 Myr and would leave them behind, Messier 32 from 21 kly away. Each
  is held at today's offset from Andromeda instead: its `path` is Andromeda's, shifted.
  - **It is an assumption, not an orbit.** The panel reads "carried with Andromeda Galaxy (M31)"
    and "ASSUMED", never `ORBIT_NOTE`, and **no orbit line is drawn**: a line would be
    Andromeda's own path moved sideways, and would read as a measurement.
  - `has_orbit` still means a measured velocity, and `orbit_paths` holds those only. The rule is
    "a satellite, with no orbit, of a host in `HOST_NAMES`", so it names no galaxy.
  - A carried galaxy gets its own orbit the day the tab holds its velocity, with no code change.
- **Who stays** (10 rows): the Milky Way's eight satellites with no velocity, which is the
  frame's rest and barely moves, and the isolated Leo K and Leo M.
- **The frame.** Paths are in the Milky Way's rest frame of today, with today's Sun at the
  origin, whichever Velocity Frame the arrows are drawn in. The reference axes, the satellite
  planes and the bursts overlay stay at today's positions.
- **In the scene**: a moving body carries `path`, its samples flat (`orbit_paths`), and the
  layout's `drift` is `{years, steps, unit: "Myr", paths: true, ranges}`, the stars' shape
  (`star-motion.md`). The viewer's `driftFrame()` places a body with a `path` on the straight
  line between its two nearest samples, which is the line drawn (`ORBIT_GROUP`, one owned line
  per moving galaxy), so a marker never leaves its orbit.
  - **Outlines travel with their galaxy** (`placeShapes()`): moved as they are when drawn
    true, redrawn through the map when distances are compressed.
  - **A velocity arrow is drawn only at "Now"** (`sys.awayFromNow`): it is today's velocity
    from today's place.
  - **Hover distances** are to where the Sun then is.
- **No orbit maths in the JavaScript.** Python integrates; the viewer only interpolates.

## Not done

- Which edge of a tilted disc is nearer, and the line of nodes where it differs from the
  photometric position angle (the LMC), are not on the tab.
- M33 and the far M31 satellites are beyond the tab, so their satellites' parent is not drawn.
- Membership of the two planes is not marked on the galaxies; the tab's Association column
  names it and the panel shows it beside Parent.
