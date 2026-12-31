# The three.js renderer (the default)

The viewer every browser and HTML command opens, drawing the same figures the
Plotly viewer draws. `--renderer plotly` opens the original Plotly viewer, and
`--output png` still goes through Plotly, since three.js does not write
images. The default became three.js once this viewer had the band sliders,
search, info panel, Back button and legend.

## Why it exists

Plotly's gl3d scene puts WebGL's near plane at a fixed fraction of its axis
box. A camera that dollies in has to drag the box in with it, and every re-cut
of the box re-normalises and re-uploads every trace (~50 ms, measured). That
is where the Plotly viewer's zoom machinery comes from: sticky boxes, the lock,
clipping, the near-plane rule (`zoom-and-visibility.md`). It is also the floor
under how smooth that zoom can get.

three.js with `logarithmicDepthBuffer: true` has no box. Depth precision is
spread logarithmically over the whole near–far range, so one camera covers a
moon's orbit and the whole system. A zoom is a camera move: nothing is
re-uploaded, and OrbitControls' damping turns wheel steps into continuous
motion.

Measured in headless Chromium (software WebGL) while zooming out of each
system's outermost body (`pytest -s tests/test_browser.py`):

| System | Plotly p50 / max | three.js p50 / max |
|---|---|---|
| Solar System | 17 / 181 ms | 17 / 18 ms |
| Alpha Centauri | 17 / 169 ms | 17 / 18 ms |
| 55 Cancri | 17 / 102 ms | 17 / 18 ms |

## How it is built

`figure_to_scene()` in `three_viewer.py` converts the **Plotly figure** into a
JSON scene instead of building the scene a second time from the system. So
both renderers draw identical data: the same orbit samples, the same coils, the
same band vertices and faces. A solvent band is a flat disc here for the same
reason it is one in Plotly: it is the same mesh.
`tests/test_three_viewer.py` pins that the conversion loses nothing.

| Plotly trace | three.js object |
|---|---|
| `scatter3d` lines, width > 1.5 | `Line2` (fat line, pixel width) |
| `scatter3d` lines, width ≤ 1.5 | `THREE.Line` (1 px GL line, as Plotly draws it) |
| one-point `scatter3d` marker | `THREE.Points`, fixed pixel size, CSS2D label |
| `mesh3d` band / belt | `THREE.Mesh`, `MeshBasicMaterial`, double-sided, no depth write |
| frames + `layout.meta.kepler` | a body with elements placed by Kepler's equation at the moment shown (rule below); anything else interpolated linearly between frames |
| `cone` (arrow heads) | left out; the arrow's line and label carry it |
| `layout.meta.photosynthesis_rings` (no trace) | `THREE.Line` per ring, an optional-set line; see `photosynthesis.md` |

## Rules, each a bug if dropped

0. **Between frames a body is placed by Kepler's equation, never by the chord.**
   - A frame step can be longer than an orbit: Proxima's is 19 days and Proxima d's orbit 5.2.
   - Sliding a marker along the straight line between two frames cut through the inside of its ring, by up to 35% of
     the orbit. That was the "planet drifts off its orbit" report of 9 Oct 2026.
   - `kepler_meta()` (animation.py) puts each body's elements on the layout meta, keyed by its marker's label.
     `setFrame()` solves for the fractional frame's date with `keplerXYZ()` / `keplerPosition()`, adding parents as
     `system_time_series` does.
   - This is a second copy of `mechanics/kepler.py`. `tests/test_kepler_js.py` runs it under node against
     `elements_to_cartesian()`, and `test_three_between_frames_a_planet_stays_on_its_orbit` checks `setFrame()` uses it.
   - Plotly does not interpolate (its transitions are 0 ms), so its markers jump from frame to frame but always land
     on their rings.

0b. **A view's body can follow a sampled path** (2 Dec 2026, Nearest Galaxies). A scene whose
    `drift` has `paths: true` gives each moving body a flat `path` of `2 * steps + 1` samples
    over `-years..+years`. `driftFrame()` puts it on the straight line between two samples and
    sets `b.at`, so compressed distances, hover and search work as they do for the stars.
    `placeShapes()` then moves each body's own mesh with it. `drift.unit: "Myr"` sets the
    readout. A body with neither `path` nor `drift` stays put. See `galaxies.md`, "Motion
    over time".

0a. **The arrow beside Play chooses how long one run covers** (since 25 Nov 2026).
   - `animation.time_spans()` declares the options on the kepler meta (`kepler.spans`, `spansHeading`): the figure's
     own window (the default), one cycle of the shortest planet orbit, 365 days, one cycle of the longest planet
     orbit and, where a star's orbit is the longer, one cycle of that. Labels and durations are worded in Python.
   - **A planet is anything in orbit round a star or a barycentre that is not itself one; a moon never counts.** The
     menu's heading says so ("Run time, by orbits around a star"). A hypothetical body sets a span only where no
     confirmed one can, so Planet Nine and Proxima's 550,000-year orbit do not. A star orbit shorter than the
     shortest planet's is offered too (Castor's close pairs). A system with no planet is set by its stars alone.
   - **Only the moment changes.** The frame count stays the figure's, so every span plays in the same time and a
     longer one is a faster system. `setFrame()` places each body by Kepler's equation at
     `t0 + fraction × span.days` (`spanNow()`), and followers, bands and the live band re-solve read the bodies as
     they always do.
   - **A longer span plays for longer** (since 12 Dec 2026). Until then every span played in six seconds, and over
     the Solar System's longest orbit Mercury went round 387 times a second. `animation.play_seconds()` gives each
     span but the default `seconds`: 6 for one shortest orbit, then `6 x sqrt(span / shortest orbit)`, capped at 90
     (`PLAY_BASE_S`, `PLAY_MAX_S`); the shortest orbit is the quickest round a star, never a moon's. The menu row
     says so (`plays`, worded in Python: "plays in 1 min 30 s"), and the viewer spreads the same frames over it
     (`frameMs()`). The cap is not a cure: a star orbit of 100,000 years over a one-day planet is still tens of
     thousands of turns a second, and 157 spans reach the cap (`TODO.md`, "Viewer").
   - **The readout** is time elapsed (`+0.76 d`, `+24.0 yr`) on any span but the default, with the date as its
     tooltip. The default shows the date on every frame: Python labels only every sixth (Plotly's slider ticks),
     and `jdDate()` works out the rest.
   - **A coil is re-sampled for the span** (`resampleCoils()`), by `coils.md`'s rule: 16 points a loop, at least
     360. Where that would pass 12,000 points the coil is left out for that span (`coilLeftOut`), since fewer
     points draw a scribble. `_coil_trace()` tags each coil `meta={"coil": <body label>}`; the default span puts
     back the geometry Python built.
   - **Fast bodies alias on a long span.** Over Castor B's 459 years a 0.8-day pair jumps unpredictably from frame
     to frame. Each stays on its drawn orbit (rule 0), but its motion cannot be read.
   - The choice is reset on every system switch, since the options name one system's bodies: to the span the
     system opens on (rule 0c), else the default. Nearby Stellar Motion uses the same menu for its own ranges
     (`star-motion.md`). A static figure has none. The Plotly viewer plays baked frames and has no such menu.
   - `__SA3.timeSpan()`, `setTimeSpan()` and `timeSpans()` are the test handles; `tests/test_time_spans.py` and
     `test_three_play_runs_one_cycle_of_the_shortest_or_longest_orbit` / `test_three_a_coil_is_drawn_for_the_span_that_is_playing` pin it.

0c. **A star system opens playing** (since 19 Dec 2026). Until then every scene opened paused on its default span.
   - **Python names the span**, as it declares the spans: `animation.autoplay_span()` puts its key on the kepler
     meta (`kepler.autoplay`), and the viewer only reads it (`autoplayKey()`). `build()` opens on that span with
     Play running, coils re-sampled for it; the menu marks it, and the arrow beside Play is lit only for a choice
     other than it.
   - **The span is one cycle of the quickest orbit round a star** (`AUTOPLAY_SPANS`): the shortest planet orbit
     (Mercury, TRAPPIST-1b, Proxima d), or the shortest star orbit where there is no planet or where a pair of
     stars is closer than any planet. Castor is the second case: its one planet takes 54 years, and paced by that
     its closest pair would go round 270 times a second. It is the span that plays in `PLAY_BASE_S`, six seconds,
     with every other orbit round a star slower, so none of them reaches rule 0a's cap. A moon can still be too
     fast to follow, since a moon never sets a span.
   - **Which scenes.** Every star system: one star or several, with planets or without, featured or from the
     catalog, in the web app and in the CLI's page. Not the stars round Sgr A* (`at_galactic_center`: listed under
     Stellar Motion), not a view (no kepler meta), not a static figure. Those open paused, as before.
   - **Nothing starts by itself with `?intro=0`** (every browser test's page but this rule's own) **or under
     `prefers-reduced-motion`**: there `autoplayKey()` is null and a system opens on its default span, paused, with
     Play the visitor's to press.
   - **Under the arrival's map Play waits** (`intro.state === 'map'`). `frameOnIsland()` frames the body where it
     stands, so a system already moving would carry it off the island. `closeIntro()` starts Play as the map
     begins to fade (`startAutoplay()`), after `follow()`, so the camera goes with the body; a flight's ends move
     with a followed body (`stepFollow()`).
   - **Pause holds.** Nothing starts Play again until the next system is opened. Choosing another span pauses, as
     it always has.
   - **One run still ends where it began for one body only.** At the wrap every body but the one whose orbit the
     span is jumps back to where it started, every six seconds. This was always so on that span; it is now what a
     visitor sees first.
   - `__SA3.autoplay()` is the test handle. `tests/test_time_spans.py` pins which span and which systems;
     `test_three_a_star_system_opens_playing_one_cycle_of_its_quickest_orbit`,
     `test_three_nothing_plays_by_itself_with_the_intro_off_or_reduced_motion`,
     `test_three_a_coil_is_drawn_for_the_span_a_system_opens_on` and
     `test_the_arrival_holds_play_under_the_map_and_starts_it_as_the_map_lifts` pin the viewer.

0d. **A played frame leaves every control where it is** (since 29 Dec 2026). The render loop calls the toolbar's
   `sync()` on every frame while Play runs, so `sync()` is a per-frame function: it may repaint a control, never
   move, remove or recreate one.
   - **The bug this rule exists for.** `setMenu().sync()` appended every row of a tick-box dropdown to its box on
     each call, which takes the row out of the document and puts it back. A row that leaves the document between
     a press and its release gets no click, so for as long as Play ran no switch in **Even more features** or in a
     view's own dropdown (Systems Modeled) answered: 0 clicks of 6 on every row, 6 of 6 paused. Since rule 0c a
     star system opens playing, so the menu looked dead from the first moment. Nothing withheld the features on
     purpose, and nothing in a feature needs Play to stop.
   - **The fix.** The rows are put in order only when the box's order is not the scene's (`box.prepend(...order)`,
     after a system switch), and a row's text is written only when it has changed (`setText`).
   - **What a new control must do.** Build its rows when its list changes, as the time-range menu does
     (`rangeFor !== ranges`), or compare before it writes. Plain buttons whose text `sync()` rewrites each frame
     (Bands, Sky, Play) take clicks: replacing a button's text does not move the button.
   - **Switching a feature on mid-play is safe as measured.** `setFrame()` places every body each frame, hidden or
     not, so a set of special objects appears where it should; the rings and reference orbits are static lines.
     The 3D heatmap is the one with a cost: in headless Chromium's software WebGL, Alpha Centauri with every band
     on took a median 46 ms a frame playing with flat bands, 76 ms playing with the heatmap and 62 ms paused with
     it. Most of that is drawing the shells, not re-solving them, so the ration in `liveBands()` was left alone.
     Not measured on real graphics hardware.
   - `test_three_every_feature_switches_on_and_off_while_play_runs`,
     `test_three_a_views_dropdown_answers_while_the_view_plays`,
     `test_three_a_played_frame_leaves_the_menus_rows_alone` (the cause: no DOM change in an open menu across twenty
     played frames; a fast enough click passed before the fix, this could not),
     `test_three_the_feature_rows_follow_the_scene_across_a_switch` and
     `test_three_the_heatmap_switched_on_and_off_mid_play_leaves_flat_discs` pin it. Each click is a real press, held
     90 ms, then released.

1. **Near and far stay within 1e14 of each other.** OrbitControls'
   zoom-to-cursor unprojects a point on the far plane. At 1e-11 / 1e10 AU (a
   1e21 ratio, the first try) that point is infinite and the camera went to NaN
   on the first wheel step. The limits are `1e-8` AU (1.5 km) and `1e6` AU.
   The limits are the same for every scene, so a scene's *unit* is chosen to fit them: the
   Nearest Galaxies view is in kly because 2.5 million ly would open with the camera past the
   far plane (`galaxies.md`).
2. **Nothing reads projected depth.** At that ratio `Vector3.project()` puts
   every point in the scene at depth ≈ 1. "Behind the camera" is judged in
   view space (`applyMatrix4(camera.matrixWorldInverse)`, z ≥ 0) in picking
   and in the tests.
3. **Geometry is re-based on its own centre in double precision** before it
   becomes a `Float32Array`. 55 Cnc B's planets sit 1,066 AU out; stored
   absolute, float32 rounds them to ~6e-5 AU and they jitter at deep zoom.
   Each line and mesh carries its centre as `object.position`, which three.js
   keeps in doubles.
4. **Wide lines only.** Fat `Line2` draws each segment as its own quad. Three
   12,000-point coils as `Line2` took Alpha Centauri from 17 to 103 ms a frame
   under software rendering; as 1 px lines they cost nothing measurable.
   - **A fat line is cut ahead of the camera, not at the near plane** (`trimAheadOfCamera()`, since 12 Dec 2026).
     `LineMaterial` shortens a segment that runs behind the camera to the near plane. At `1e-8` that is far below
     what float32 can place on a segment hundreds of AU long, so the cut fell on either side of the camera from
     frame to frame and the segment came and went: the reference arrows (one segment each, the star end behind
     any zoomed-in camera) flickered, drawn on 2 frames of 40 in the test's pose.
   - The patch rewrites one line of three.js's vertex shader through `onBeforeCompile`, cutting
     `TRIM_FRACTION` (a thousandth) of the segment's own length ahead of the camera. `1e-4` still flickered;
     `5e-2` visibly shortened the arrow.
   - It hangs on that shader line's wording, so a three.js upgrade can silently drop it: `__SA3.lineTrim()` says
     whether the rewrite took, and `test_three_a_reference_arrow_does_not_flicker_with_its_star_behind_the_camera`
     fails if it did not.
5. **An orbit round a moving parent rides with it** -- a moon's round its planet, and any other ellipse whose parent
   moves, such as Castor C's round the Castor AB barycentre.
   - The ellipse is sampled round the parent where the parent is at `t_start` (`system_orbit_paths()`).
   - `_orbit_trace()` tags the orbit `meta={"follows": <parent's marker label>}` whenever the parent has elements,
     and `figure_to_scene()` carries that tag across as the line's `follows`.
   - Until 9 Oct 2026 only moons were tagged. Castor C's 13,000-year ellipse then stayed where Castor AB was at
     `t_start`, while AB moved about 38 AU in the span: 2% of C's orbit
     (`TestMoonOrbitsRideTheirPlanet::test_any_ellipse_round_a_moving_parent_rides_it`).
   - Every `setFrame()` sets the line's position to its home centre plus how far the planet has moved since frame 0.
   - Without this, the planet and moon leave the ellipse during playback. CD-35 2722 b moves 0.32 au over a span its moon's 0.2 au ellipse is drawn for.
   - The move is a change of `object.position`, which three.js keeps in doubles, so rule 3's precision is unchanged.
   - The Plotly viewer ignores the tag, and its moon ellipses still stay put (`TODO.md`).
   - `test_three_a_moons_orbit_rides_with_its_planet` pins it with Earth's Moon.
   - **A rotation axis rides with its own body the same way.** `_axis_trace()` tags the axis
     `meta={"follows": <the body's label>}`. Plotly's frames redraw the axis, but the three.js viewer reads only
     the markers from them, so until 9 Oct 2026 every axis stayed where its body was at frame 0
     (`test_three_a_rotation_axis_rides_its_body`). The pole's direction is fixed, as it is in the frames.
   - **A band rides with its star the same way.** Each band is built round its star at `t_start`, and
     `band_meta()` names that star as `body`. `figure_to_scene()` passes it on as the band's `follows`.
     `placeBand()` puts the mesh at its home centre plus how far the star has moved, on every
     `setFrame()` and every slider rebuild (`setRing()`).
     - `body` is the star's **label** (`centre_body_label()`), because that is what its marker is called.
       Proxima's label is "Proxima Centauri (hypothetical orbit)", and matching on the bare name left
       its bands behind.
     - A primary at the origin never moves, so its bands stay put. Castor Ab's circle Aa with Ab.
     - `meta.centre` stays the `t_start` position: `stackOffsetsByCentre()` groups a stack by it.
     - The Plotly viewer leaves its bands where they were built. Moving them there means frames writing
       to band traces by index, which is the hazard behind the torus bug (CLAUDE.md).
     - `test_three_a_band_rides_with_its_star` and `TestBandsRideTheirStar` pin it.
6. **Picking is in screen space.** Bodies are a fixed number of pixels wide at
   every distance, so a world-space pick radius would be right at one zoom
   only.
7. **Rotation is free; OrbitControls only zooms and pans.**
   - **Why OrbitControls' rotation is off.** OrbitControls is a turntable: it
     orbits one pole and clamps at it. It also reads that pole from `camera.up`
     once, in its constructor (`_quat`). That was +Y, before `orient()` levelled
     the view to the band plane, so a drag stopped dead with the Solar System
     edge-on.
   - **Its settings.** `enableRotate` is false. `mouseButtons.LEFT` and
     `touches.ONE` are null: OrbitControls would otherwise turn Shift+left
     into a pan.
   - **What turns the camera.** The "Free rotation" block in `three_viewer.js`.
     - A drag turns the camera about the screen's own axes, at OrbitControls'
       scale.
     - Shift+drag rolls, and so does a two-finger twist. On a twist the pinch
       still belongs to OrbitControls.
   - **`camera.up` is view state now.** `rotateView()` turns it with the camera,
       so it stays square to the view direction and there is no pole. Orient
       and a system switch level it to the band plane again. A flight
       (`flyTo`) turns it over the flight rather than snapping it, so Back
       restores a rolled view.
   - **The damping.** A drag feeds `spin`, and `loop()` spends a
     `dampingFactor` share of it each frame. That is OrbitControls' damping.
     Only a flight discards what is left: the rest is part of the drag, not
     just momentum.
   - **The tests.** `test_three_a_drag_carries_the_camera_over_the_pole` fails
     on the turntable, so it pins the hazard: that camera stalls edge-on, at
     elevation 0.008. Its siblings pin the sideways drag, Shift+drag, the
     twist, and Orient levelling a roll.
   - **Each test calls `__SA3.settle()`**, which applies what is left of
     `spin` at once, then measures the result. Waiting for the coast to end
     timed out in CI, where software WebGL draws few frames a second.

## Shared with the Plotly viewer: `band_kit.js`

The band sliders, the info panel and the search ranking are not reimplemented
here. They come from `viz/band_kit.js`, the same file the Plotly viewer splices
into `_ZOOM_JS`. The page loads it as a classic script exporting
`window.SABandKit` (see `kit_script()`), before the viewer module.

- **Sliders.** `SABandKit.bandPanel()` is the Plotly viewer's panel, with the
  log pressure track, typed readouts, clamping toast and per-frame
  coalescing. Its `onChange(P, A, G)` calls `recomputeBands()`, which rebuilds
  every solvent band with `bandRadiiAU`, `stackOffsetsByCentre`, `ringMesh`
  and `bandName`. On load that rebuild lands on Python's rings to float32,
  which the browser tests check band by band.
- **A band with no liquid phase is a mesh with nothing in it.** Each band
  keeps `on` (asked for, by the Bands button, a legend row or a search) apart
  from `hasRing` (something to draw at this pressure), and is visible only when
  both hold. The Plotly viewer keeps the same split as `bandOn` and a blank
  trace. The legend row stays, dimmed.
- **The sliders carry across a system switch.** `build()` rebuilds the new
  system's bands at the panel's values.
- **More than one star, and the third dimension.** `bandSources`,
  `bandOutline`, `outlineMesh` and `shellMesh` are the kit's too: the
  combined-flux outline of a multi-star band, re-solved as the stars move
  (`liveBands()`), and the closed shells of **Enable 3D Heatmap**. See
  `viewer-bands.md`.
- **Search** ranks with `nameMatches` in the Plotly viewer's order: bodies,
  then bands (switching on only the band found), then orbits and coils.
- **Info panel.** `showInfoPanel` is the Plotly viewer's panel, reading
  `_SA_BODY_INFO`. A camera drag puts it away, but not within 800 ms of
  opening it, or the flight a double-click starts would close it.

## Back and the legend

- **Back** flies to the camera as it was before the last double-click or
  search (`pushView` / `goBack`, 12 deep). Scroll and drag push nothing, so
  the history holds only deliberate jumps, and Orient and a system switch clear
  it: the Plotly viewer's `_sceneStack` rules. With nothing left it says
  "Already at the widest view". A jump made while a flight is still under way
  pushes that flight's destination, not the point the camera had reached, or
  two quick searches leave Back stopping short of the first body. Browser
  tests wait on `__SA3.flying()` rather than a fixed delay: under SwiftShader
  the sky's first composite, about a second after load, stalls a frame for
  ~350 ms, longer than the gap between a 700 ms flight and a 900 ms sleep.
- **The legend** lists what Plotly's does, in the same three groups: every
  body, every band and belt, and the reference arrows (a Python test holds the
  two lists equal for every system). A body row hides the marker and its label
  and leaves the orbit, as a Plotly legend click does. A hidden body can't be
  double-clicked. A search for it shows it again.
- **Solvent bands are listed once per solvent where there is more than one
  star** (since 26 Nov 2026). Round several stars every solvent has a band per
  star, which made Alpha Centauri's legend 24 band rows long. Where a system
  has more band stacks than solvents (`bandsCondense()`), the legend holds one
  row per solvent (`data-kind=bandsolvent`, keyed on `meta.solvent`), named
  without the star, and the row moves that solvent's band round every star
  through `setSolvent()`. It is ticked while any of them is on and half-ticked
  (`indeterminate`) while only some are, as a search or a per-body row leaves
  it. **Enable per-body solvents**, a checkbox under the "Bands and belts"
  heading, brings back a row per star and solvent (`perBodyBands`, off by
  default, kept across a system switch, not across a reload). A belt, and a
  system with one band stack, are listed as before and get no checkbox. The
  Bands button, the sliders and the search are untouched: they never went
  through the legend. The Plotly viewer's legend is Plotly's own and still
  lists every band.
- **The legend is rebuilt with the scene, keyed on the world object.** Keyed
  on the system name, re-opening the same system left rows bound to the
  discarded objects, and a click toggled nothing.
- **Markers are drawn as Plotly draws them:** a filled disc, a star's disc
  with a white edge, or a hypothetical body's hollow ring. The scene carries
  `fill` and `edge` separately. Taking the marker colour alone drew every
  hollow body (fill `rgba(0,0,0,0)`) as a black dot on a black sky.

## On a phone: compact

Below 700 px wide, or 500 px tall (a phone on its side), the viewer folds its
controls away so the system has the screen (`COMPACT`, `setCompact()` in
`three_viewer.js`). Everything starts closed until tapped. Since 13 Oct 2026:

- **The toolbar is one row:** `⦿` Orient, `◁` Back, `◎ Off` Bands and `⋯`
  (playback is in the dock, below). Each icon-only button keeps its full
  name as `aria-label`. A scene's frame button names its frame alone
  (`⇢ Solar Reference`) and is cut short rather than taking a row. The `⋯` menu holds search, Sky, Even more features
  (opening in place), the optional-set buttons, Suggest Changes and About.
  These are the same elements, moved by `MENU_ITEMS`, which leaves a comment
  marker where each one stood so it goes back to that exact place on a wider
  screen.
- **More Modeled Systems** drops from the whole bar, edge to edge.
- **Markers are drawn at 55%** (`PHONE_MARKER`, `markerPx()`; 70% until 12 Dec
  2026): a star at about 13 px instead of 23, so a crowded inner system stays
  readable. A scene of more than `CROWD_AT` (60) bodies draws them smaller
  again, by `sqrt(60 / n)` down to half (`phoneScale()`): Nearby Stellar
  Motion's stars are at 27.5%. No marker goes under 2 px (`MARKER_FLOOR`), or
  under its own size where that is smaller. Arrows and lines are not thinned. A
  rotated phone or narrowed window resizes them live (`resizeMarkers()`).
  The pick radius stays `PICK_PX`, so a smaller marker is no harder to tap.

- **The featured systems** sit under one `★ <open system> ▾` toggle. They are
  the same buttons, moved into a popup, so nothing about what a button does
  changes. On a wide screen the wrapper is `display:contents` and the row lays
  out as it always has.
- **The band panel** folds behind a header that carries its three values
  (`Band inputs: 1 bar · 0.30 · 33 K ▾`). This is `band_kit.js`'s
  `setCompact()` / `setOpen()`, opt-in, so the Plotly viewer, which never calls
  it, is unchanged.
- **The legend** folds behind `☰ Legend ▾`. Its rows go into `legendBody`, and
  the `legend` box keeps the header.

The two folded headers share a row. Opening one closes the other. An open band
panel pushes the legend header below it, and an open legend is drawn opaque over
the panel's header. `test_three_a_phone_folds_featured_bands_and_legend` drives all of
this at iPhone size, and every other browser test runs at 1400 × 850, which is
not compact.

### A double tap frames a body

Since 30 Dec 2026 two taps on a body do what a double-click does: `frameBody()`, the flight a search for it
makes, with the info panel open and the body followed. The browser's own `dblclick` is not enough on a phone:

- **The panel covers the body.** The first tap opens the info panel, which on a phone lies along the bottom. A
  body in the lower part of the screen is then under it, and the second tap lands on the panel and never
  reaches the scene. Before this, a double tap there did nothing.
- **Not every phone browser sends `dblclick`** to an element that takes its own touches (`touch-action: none`,
  which the camera controls need). Chromium's phone emulation does; Safari on a real phone was not tested.

So the viewer counts the taps itself, from the pointer events, on the document in the capture phase: the first
on the scene, the second within `DOUBLE_TAP_MS` (350) and `DOUBLE_TAP_PX` (30) of it, on the scene or on the
panel's own surface. A tap on one of the panel's buttons or links is that button's. The body is the one the
first tap picked. A finger that moved more than `TAP_MOVE_PX`, stayed down longer than `TAP_HELD_MS`, or had
another beside it is a drag, a long press or a pinch, and is not counted. Where the browser sends `dblclick` as
well, the handler stands down for `DOUBLE_TAP_GUARD_MS`, so the body is framed once and Back has one view to
return to. A mouse is untouched: its double-click is still the browser's.

The pick radius is the mouse's (`PICK_PX`, 14 px), for a single tap and a double tap alike.

`test_three_a_double_tap_frames_the_body_as_a_search_does`,
`test_three_a_double_tap_frames_a_body_the_info_panel_has_covered`,
`test_three_a_double_tap_needs_no_dblclick_from_the_browser` and
`test_three_only_two_quick_taps_in_one_place_are_a_double_tap` pin it, on a page with a touch screen (the
`touch` fixture).

## Following a body

A body the view was framed on (`frameBody()`: a double-click, a search, the info
panel's button, the intro's close) is followed since 12 Dec 2026. `stepFollow()`,
a step of the render loop, moves the camera and its target by however far the
body has moved since the last step, so Play and the scrubber leave it where it
was on the screen; a flight under way has its ends moved too. Turning and
zooming keep following. `flyTo()` to anything else, Orient, Back, a system
switch and the intro's own framings let go (`following = null`). Before this a
framed inner planet left the view on the first frame of Play.

## The dock: playback along the bottom

Since 12 Dec 2026 playback is not in the toolbar. `dock` (`#sa3-dock`) is a row
of its own on the bottom edge of every screen, wide or phone: Play, the time
range arrow, the scrubber and the date. The same elements as before, so every
handler and `window.__SA3` hook is unchanged.

- **The scrubber takes the width** Play and the date leave, so a long run can
  be stopped on a moment. The date keeps the widest it has been in the open
  system (`dateCh`), so the scrubber does not change length as Play runs.
- **Nothing covers it.** The dock is z-index 9999, over the info panel (9997),
  the band panel and the legend, and under a dialog. `layout()` measures it and
  stands everything else on it: the credits, the legend's and band panel's
  `max-height`, and, through the `--sa-dock` / `--sa-top` custom properties on
  `<html>`, `band_kit.js`'s info panel. On a phone `--sa-heads` adds the height of the
  folded Band inputs and Legend headers, so a long entry (its sources, once
  opened) scrolls below them and leaves both in reach. The Plotly viewer sets none of the three,
  and its panel is where it always was.
- **The time range menu opens upward** and scrolls if it is taller than the
  window.
- **Hidden where there is nothing to play** (`nFrames() <= 1`), as Play was.
- **On a phone** Play is 44 x 40 px and a long date (Nearest Bursts' "... · 12
  of 30 arrived", any scene with `pulses`) has a line of its own over the
  scrubber.
- **The info panel has a close button** (`setInfoClose`, three.js viewer only),
  and a tap on nothing puts it away. Before this a phone had no way to dismiss
  it but a drag.
- Heights are `dvh` where the browser has it (`VH`), the viewport is
  `viewport-fit=cover`, and the dock and bar pad by the safe-area insets.
- **Every text box is 16 px on a phone** (the page's compact media query in
  `three_viewer.py`). Safari zooms the page in on a focused box set smaller
  (More Modeled Systems' search, which takes focus as it opens) and stays
  zoomed, cutting the scene off. Not reproducible in Chromium.
- **The root is as tall as what shows** (`fitRoot()`, called by `resize()`):
  `#sa3-root` is `position: fixed`, `100dvh`, and then set from
  `window.visualViewport` (its `height` and `offsetTop`), so the dock stands on
  Safari's bottom address bar and not under it. Skipped while the page is
  pinch-zoomed, and while a text box has a keyboard up. Written from the owner's
  report on an iPhone and not reproducible in Chromium, where the two heights
  are always equal.

## Fitting the window

Every framing distance was a fixed multiple of a half-width, right only where
the window's height limits the view. `fitDistance(r, base)` keeps that multiple
(`base`) and stands further back when the window's *width* would not hold a
sphere of radius `r`: `FIT_MARGIN * r / (tan(fov / 2) * aspect)`. On a phone the
height counted is what the bar and the dock leave. A window wider than about
3:2 is framed exactly as before. `orient()`, `frameBody()`, `frameObjects()`,
the intro's fly-out and the bursts' arrivals use it; the intro's island and the
opening picture are pixel-exact already and do not.

`lastFraming` is the opening view or Orient, kept until the user moves the
camera (a drag, a pinch, a wheel, any flight). While it stands, a resize or a
turned phone repeats it (`resized()`), so the system fits the new shape; a view
the user chose is never moved.

Tests: `test_three_play_is_in_a_dock_along_the_bottom_and_nothing_covers_it`
(wide and three phone sizes), `..._a_system_is_framed_inside_a_phones_window`,
`..._a_wide_window_is_framed_as_it_always_was`,
`..._a_turned_phone_is_framed_again_unless_the_view_was_moved`. Not testable
here: a real phone browser's moving toolbars, notch insets and emoji widths.

## What it does not do yet

- PNG export. `--output png` renders the Plotly figure, and an explicit
  `--renderer three --output png` is refused.
- Plotly's legend double-click, which isolates one entry.
- The Zoom: Center / Cursor toggle. three.js always zooms toward the cursor.

## Testing

`tests/test_browser.py` runs the three.js viewer in headless Chromium for every
system. It checks that every band is a planar `THREE.Mesh`, not points or
lines, from the Bands button and from a band's own legend entry, after arriving
from another system. It also checks that zooming out of a body brings every
body back into view with no frame over the stall limit.
