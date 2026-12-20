# The web app (`--serve`): Featured and More Modeled Systems

```bash
python -m hybrasil.cli --serve              # http://127.0.0.1:8765/
python -m hybrasil.cli --serve --system "tau Cet" --source catalog
python -m hybrasil.cli --serve --port 0 --no-open
```

This runs the three.js viewer from a small local server instead of a
temporary file. The page arrives with no systems in it and asks the server for
each one the first time it is opened. That is what lets the **More Modeled
Systems** dropdown search every catalog system (304 at the time of writing) without building
roughly 25 MB of scenes up front. It is also the shape a hosted deployment
needs: the page never cares whether it came from `localhost`.

## The API (`hybrasil/web/app.py`)

| Route | Returns |
|---|---|
| `GET /` | the viewer shell: `SA3_SYSTEMS = {}`, `SA3_API = "/api"`, the solvent table |
| `GET /api/systems` | `{systems: [...], catalog: {available, title, error}}`: every searchable system |
| `GET /api/systems/<id>` | `{id, name, scene, body_info}` for one system; 404 if unknown |
| `GET /api/facts/<slug>.json` | one system's facts, or a view's summary (`web/facts.py`, `docs/architecture/mcp.md`) |
| `GET /api/facts/<slug>/<n>.json` | one object of a view |
| `GET /llms.txt` | the canonical home, licences, citations and where to propose changes (`web/discovery.py`) |

Every index entry carries its `slug` (`web/links.py`) and its `facts_url`.

An id is a featured key (`55-cancri`), a featured view's key
(`nearby-star-motion`, listed after the built-ins with `view: true` and built by
`views.build_view()` from the library's catalog, else the committed snapshot;
see `docs/architecture/star-motion.md`), or `catalog:<host>` (`catalog:tau Cet`,
URL-encoded in the path). Standard library only (`ThreadingHTTPServer`), bound
to `127.0.0.1` unless `--host` says otherwise.

`SystemLibrary` holds the index and a scene cache. A scene is built the first
time it is asked for, through `figures.build_figure()`, the same function the
CLI uses, then cached for the life of the process. So a system drawn by the
web app is the system the CLI draws. Building one takes about 0.2 s.

## Featured and catalog, listed once

`FEATURED_CATALOG_HOSTS` in `builtin_systems.py` names the catalog systems
each featured system already covers: `Sun`, `TRAPPIST-1`, `alf Cen A`,
`ups And` and `55 Cnc A`. A catalog system is a whole system (see
`docs/architecture/catalog.md`), so `alf Cen A` there means A, B and Proxima
together, which is what the featured Alpha Centauri draws. Proxima Centauri
covers no catalog system of its own, and keeps its names as aliases. Covered
systems are left out of the catalog half of the index and added to the
featured entry's aliases. So searching "55 Cnc A" opens the literature-built
55 Cancri, not a thinner catalog duplicate. The CLI makes the same fold
(`cli._featured_twin()`): `--source catalog --system "55 Cnc g"` opens the
featured 55 Cancri.

A catalog entry's aliases are every nickname of every star in it (the workbook's `Nicknames` cells, split on `;`) and its other stars, so
"55 Cnc B" or "HD 18143 C" finds the system the star belongs to.
`FEATURED_ALIASES` adds the other names people use (Rigil Kentaurus, Toliman,
Titawin, Copernicus), and a featured entry also takes the workbook's nicknames
for the hosts it covers. **A new featured system needs entries in both**, or its
catalog twin shows up in the search as a second system.

A catalog entry's class and distance are its primary's (`catalog_entry()`); its
`nicknames` are every star's. In the picture a nickname is never a star's label:
a star is drawn under its workbook designation and its nicknames are listed in
its info panel ("Also known as", `aka` in `_SA_BODY_INFO`), where the in-scene
search finds them. The one exception is a star filed under a bare Gaia DR3
number, which is drawn under its first nickname (`_SURVEY_NUMBER`).

## When the catalog is unavailable

No credential or no network: `SystemLibrary.catalog()` falls back to the
committed snapshot (`data/snapshot.py`), as the planetless, Sgr A* and nearby
loaders do, and says so on stderr. `HYBRASIL_DATA_SOURCE=snapshot` skips the
sheet altogether. Only if the snapshot fails too does the app serve the
featured systems alone; `/api/systems` then reports why under
`catalog.error`. The catalog costs the catalog, never the app. `--offline`
and `--sheet-id` pass straight through.

## The search (`hybrasil/viz/system_search.js`)

Pure functions, loaded by the page as `window.SASystemSearch` and by
`tests/test_system_search.py` under node. Names are compared as written and
with the Bayer letter (first word) and constellation abbreviation (any later
word) spelled out. So "tau ceti" is an exact match for "tau Cet", and "tau
Boo" stays the letter tau in Bootes rather than Taurus. The tiers, best first:
exact, prefix, every typed word starts a word of the name, substring, then
within 1–3 typos (optimal string alignment). The typo tier is the autocorrect,
and the page labels it "Did you mean …?". Aliases and planet names match too.
A planet ranks a little below the star's own name.

## The More Modeled Systems list

The dropdown opens on a **System Type:** row with four buttons: **Planetary**
(the default), **High Star Count (Planetless)**, **Stellar Motion** and **Other**. Other
(the owner, 5 Dec 2026) holds the views that each had a type to themselves and one entry in it:
Nearest Galaxies (`galaxies.md`), Nearest Bursts (`bursts.md`), Nearest Black Holes
(`black-holes.md`) and, since 6 Dec 2026, Nearest Pulsars and Magnetars (`pulsars.md`), listed by name. Each
index entry carries a `kind` (`planetary`, `planetless`, `motion`, `galaxies`, `bursts`, `black-holes`, `pulsars`) and the list
holds only entries of the chosen type. A kind with no button of its own is listed under Other
(`kindOf()` in `three_viewer.js`), so the index and `views.system_kind()` did not change, and a
new kind needs no JavaScript to be listed. A typed search looks in every type
(26 Nov 2026: "Capella" is found from Planetary), and a hit of another type
says which it is. The kind comes from
`views.system_kind()`: `motion` for a view, unless a listed view's index fields
name a `kind` of its own (`galaxies`); `FEATURED_KINDS` in
`builtin_systems.py` for a built-in that has an entry there (Proxima Centauri's
`subview`, which has no button and so is listed under Other), `planetary` for
everything else, every catalog system
with a planet included; a catalog system of stars with no planet says
`planetless` in its own entry. A Planetless 4+ Stars system's own entry says `planetless`, or
`planetary` once a brown dwarf of it is a planet-tab row
(`planetless_loader.planetless_entry`).
The file page gets the same kinds as `window.SA3_KINDS`. The chosen type is
kept between opens while the page is open, and is Planetary again on a reload.

A featured system's label on its button and in the list is
`FEATURED_LABELS.get(key, system.name)`. Castor's read "Castor (Planetless)"
until 7 Oct 2026.

**A built-in with no button** (`LISTED_BUILTINS`, the owner, 5 Dec 2026): Proxima
Centauri is still built in and still opened by `--system proxima-centauri`, but its
index entry says `featured: false`, so it has no featured button. Its kind is
`subview` and its label "Proxima Centauri, subview of Alpha Centauri", so the
dropdown lists it under Other by a name that says what it is: a closer look at one
star of the featured Alpha Centauri. The file page does the same from
`SA3_KINDS` (a `subview` gets no button). The Plotly switcher has no dropdown, so
it keeps a button for it, under its plain name.

**Stellar Motion** also holds `brightest-star-motion`, **Brightest Stars in the Night Sky**: a *listed*
view (`views.LISTED_VIEWS`), which is a view with an index entry (`view: true`, `featured: false`,
`n_stars: 100`) and no featured button. It is built by `build_view()` like a featured view, is off with
the catalog, and is not in a file page. See `docs/architecture/star-motion.md`.

A view's info panels stay with its scene. When the viewer fetches an entry marked `view`, it keeps the
payload's `body_info` as `scene.info` instead of merging it into `_SA_BODY_INFO`, and reads there first
(`infoFor()` in `three_viewer.js`). Aldebaran is `alf Tau` in both motion views and in its own catalog
system; one table for all three showed whichever was loaded last.

**Stellar Motion** also holds `galactic:sgr-a`, listed as **Sgr A\* Cluster (Galactic Center)** after Nearby
Stellar Motion (it had a Galactic Center type of its own until 10 Oct 2026): the S-stars round Sgr A*, read from the workbook's
Sgr A* S-stars tab by `sgr_a_loader.py` (`SystemLibrary.galactic()`, cached like `planetless()`, off with the
catalog) and built on demand. See `docs/architecture/galactic-centre.md`.

Under **High Star Count (Planetless)** and **Stellar Motion** the list holds every system of
the type, featured ones included: High Star Count (Planetless) is the hierarchies of the
workbook's Planetless 4+ Stars tab with no planet (69 of its 79 non-featured
systems; the other ten, whose brown dwarfs are planets, are under Planetary),
most stars first (every
star row, candidates included: `n_stars`), then nearest
(`planetless_loader.py`, ids `planetless:<host>`, built on demand like a
catalog system); Stellar Motion is Nearby Stellar Motion, then Brightest Stars in the Night Sky, then the
Sgr A* Cluster.
The same list holds the catalog's systems of stars with no planet
(`Catalog.star_systems()`, `docs/architecture/catalog.md` rule 5): ids
`catalog:<host>`, `kind: "planetless"`, `n_stars` their stars, opened by the
catalog's own builder as stars and bands. Five on the 26 Nov 2026 snapshot:
HIP 55507, GJ 680, GJ 773 B, GJ 4113 and APM 89 (the last three are
Gaia-numbered rows, listed by that number and found by their nickname).
`SystemLibrary.planetless()` reads the tab once, from the live sheet or the
snapshot, and follows `use_catalog`; a failure costs those systems only. Each
opens over a window of 1.2 x its shortest period (5 days to 100 years,
`planetless_span_days`), so the tightest pair turns and the wide orbits are
drawn whole. Under **Planetary** it lists **every
catalog system** in the index, below the featured ones, which keep their own
buttons. Nothing is hand-picked: a system appears as
soon as the workbook gives it a planet, with an orbit or not. One with no orbit
on file opens as its stars and bands (docs/architecture/catalog.md, rule 5).
The page sorts the list itself (`SASystemSearch.shelf()`): most planets first,
then nearest, then by name. A system with no distance sorts after those with one
at the same planet count. The planet count is `n_planets`, every planet on file,
candidates included. It can be more than the viewer draws, when some have no orbit.

The list is **twelve rows tall** (`VISIBLE_ROWS` in `three_viewer.js`) and
scrolls for the rest. The height is measured from the rows once they are drawn,
not assumed, and never exceeds 60% of the window.

## In the page

- **Suggest Changes** and **ⓘ About** sit at the right end of the first row.
  - Suggest Changes is described in `docs/architecture/suggestions.md`.
  - About shows who made the map, how to cite it (APA and BibTeX for the
    software and the dataset, the dataset at the snapshot version the page
    was built from), its licences, its data credits (and the music's) and a
    privacy note.
  - Its content is `hybrasil/about.json`, shipped to every three.js page as
    `window.SA3_ABOUT`. Fill in a DOI or a Ko-fi/Patreon handle there; a
    null hides its line. The "Created by" credit at the bottom right of the
    canvas takes the author's name from the same file. It shares one row with
    the Milky Way credit, so on a phone the sky credit wraps beside it.
  - Both are modals built by `makeDialog()` in `three_viewer.js`. Escape and
    a click outside close them, Tab stays inside, keys never reach the
    camera, and focus returns to the opener.
- **★ Featured systems** labels one button per featured system. The buttons
  are always in the bar.
- **More Modeled Systems ▾** is a dropdown button. A click opens a panel beneath it:
  - the System Type row, the chosen type lit;
  - a search box, focused and empty;
  - a caption giving the number of systems and the order;
  - under it, for Planetary, every catalog system, most planets first, then
    nearest, twelve rows tall and scrolling for the rest; for the other types,
    every system of the type.
- **Typing** in the box replaces the list with the ranked search over every
  system of the chosen type, featured ones included.
- **Keys:** arrow keys move the highlight, and the list scrolls to keep it in
  view. Enter opens it, and Tab completes the name without opening it.
- **Closing the panel:** picking a system, a second click on the button,
  Escape, or a click anywhere else.
- **An open catalog system** has no button of its own. The dropdown button
  names it ("More Modeled Systems · HD 219134 ▾") and is lit, as a featured system's
  button is.
- `openSystem(id)` fetches a scene the page does not have, merges its
  `body_info` into `_SA_BODY_INFO`, then builds it. Picks can overlap, so a
  token makes sure only the latest one is built.
- The slider values carry over to a system fetched later, as they do across
  any switch.
- The in-scene search (bodies, bands, orbits of the open system) is labelled
  "Find in system…", so the two boxes cannot be mistaken for each other.
- **The file-based page** (`--output html`, or the default browser view)
  holds only the featured systems. There the dropdown's search covers the
  systems in the file, and the Planetary list says `--serve` opens the rest.

## Links

`?system=<slug>` opens the map on one system or view (`three_viewer.js`,
"Links"; `web/links.py` makes the slug).

- **What it takes:** the entry's `slug` (`catalog-tau-cet`, `nearest-galaxies`),
  else its id, its name or one of its aliases, case ignored (`linkedSystem()`).
  A value that matches nothing is let go, and the page opens as it would have.
- **No intro, no random pick:** the page's inline script lets the intro go when
  the address has `system=`, and `startingSystem()` asks `linkedSystem()` first.
- **`&body=<name>`** frames one body through `search()`, as typing it in the
  search box would. **`&bands=1`** switches the bands on through `setBands(true)`,
  as the Bands button would: the same flat discs, and
  `test_app_a_link_frames_a_body_and_switches_the_bands_on` checks they are.
- **The address follows the reader** (`linkSystem()`, called by `build()`):
  `history.replaceState` rewrites `system=` to the slug of what is on screen, and
  drops `body` and `bands` once the reader leaves the linked system. So the
  address bar is always a link to what is shown. Not on a file page, which has
  one address, nor in a panel.
- **`&embed=1`** is the embedded layout, the one the MCP panel uses
  (`docs/architecture/mcp.md`, "The panel"). It has no music.

## Intro

When someone arrives, the web app opens on a "Waer is Hy Brasil?" map. The
whole map then fades away at once and leaves a random body where the island
was. This happens in both `--serve` and the static site. The file-based page
and the Plotly viewer have no intro.

**When it plays.** A small inline script in the page (`_INTRO_PICK` in
`viz/three_viewer.py`) decides before the three.js module loads, so the map is
the first thing painted.

- **It plays on an arrival.** That is navigation type `navigate`: a link, or
  a typed or searched URL. Where the Navigation Timing API is missing, it
  falls back to "this tab has no remembered system".
- **It never plays on a reload or on back/forward.** Those reopen the system
  the tab was last on, kept in `sessionStorage['sa3.system']` by `build()`
  through `keepSystem()`.
- **`?intro=0` turns it off and opens `SA3_INITIAL`**, as before. The browser
  tests use this for every page that is not testing the intro. With it nothing
  starts by itself: no map, no opening, no music, and no system playing
  (`three-renderer.md`, rule 0c).
- **Reduced motion** (`prefers-reduced-motion`) skips the map but still opens
  a random body.

**What it shows.** The `// ── Intro ──` block in `three_viewer.js` decides
this.

- **The system** is random, chosen from every index entry except the Stellar
  Motion ones and the views (`kind: "motion"`, or `view`: Nearest Galaxies, Nearest Bursts, Nearest Black Holes and Nearest Pulsars and Magnetars too). It is weighted by the entry's
  `n_bodies`, so each body has about the same chance as any other:
  - the featured systems count every body except a barycentre;
  - catalog and planetless systems count their stars, planets and moons on file.
- **The body** is random within that system: any star, planet or moon,
  candidates and hypotheticals included. That uses the `type` that
  `build_body_info()` now records. Barycentres and optional reference bodies
  are excluded. A hidden body is shown, as a search for it would show it.
- **The slide** is the one whose aspect ratio is nearest the window's
  (`hybrasil/web/intro/README.md`).

**The timeline.**

1. **The map shows.** The page's background is the map's mean colour until
   the image has loaded.
2. **The body is framed straight away, under the map.** `frameOnIsland()`
   sets the distance so the body's `zoom_half` spans the island. It also
   shifts the view so the body sits where the island is on screen, not at the
   screen's centre.
3. **After 1.5 s, once the scene has drawn, the whole map fades over 1.25 s.**
   It fades as one, island included, at the same rate everywhere. The fade
   follows `linear(0, 0.1 20%, 0.5 80%, 1)`: the map is at 90% opacity at
   0.25 s, 50% at 1 s and gone at 1.25 s. A browser without `linear()`
   easing falls back to `cubic-bezier(0.5, 0, 0.75, 0)`, an ease-in close to
   it. At the same time the camera flies out to the body's usual
   double-click framing, and its info panel opens. Back returns to the whole
   system. The system starts playing at the same moment, and not before: under
   the map it is held still, so the body stays where the island is
   (`three-renderer.md`, rule 0c). The camera follows the body as it moves.
4. **The overlay is removed from the DOM.**

A click or a key skips to the fade. A map that fails to load, or a scene that
takes longer than 12 s, lifts the map early. `__SA3.intro()` reports
`{state: off|map|fading|done, slide, body, arrived}` for the tests.

**Files.** The maps and `intro.json` live in `hybrasil/web/intro/`.

- **`--serve`:** served at `/intro/<name>`. Only the files `intro.json` names
  are served; `intro_files()` is the list.
- **`--build-site`:** copied to `site/intro/` and referenced relatively.

## Opening

A view may open on a picture that fades into the scene laid under it. One does: Nearest Pulsars
and Magnetars opens on NASA's photograph of the Voyager Golden Record cover, whose pulsar map
becomes the view's own lines (`pulsars.md`, "The Voyager pulsar map"). It is separate from the
intro: the intro plays on arrival at the site, an opening when a view is picked.

**Who says what.** The viewer knows no view and no picture by name.

- **The scene** (`meta["opening"]`, `scene.opening`): `image`, the picture's folder under
  `hybrasil/web/opening/`; `set`, the optional set that allows it; `show`, a set to switch on;
  `normal`, the direction the camera looks down; and two points of the scene, `anchor` and `ruler`.
  Optionally `note`, a `title` and `paragraphs`: a text box, bottom right, that is up from the
  start, over the picture, and fades 7 s after the picture has gone (`showOpeningNote()`,
  `OPENING_NOTE_MS`; 13 Dec 2026). It has a close button, and leaving the view removes it. A phone
  (`COMPACT`) gets none: there it covered half the picture. The
  words are the view's, never the viewer's.
- **The picture** (`opening.json`, shipped to the page as `window.SA3_OPENINGS`): a slide per
  screen shape, each with the same two points as fractions of the image, `mark` and `ruler`.
- **The viewer** (`// ── Opening ──` in `three_viewer.js`) puts the anchor under the mark and the
  ruler's end under the ruler's (`frameUnderPicture()`). Two points fix the scale and the roll.
  For the record, they are the Sun under the pulsar map's centre and the Galaxy's centre under
  the end of the map's long line.
- **A slide is a framing of the picture for a window shape**: `full`, how large the whole picture
  starts, as its longer side over the window's shorter one, and `box`, the part of it, centred on
  the mark, that it then zooms in to and that comes to cover the window (`slideFrame()`). Slides
  may share one image. The mark ends at the window's centre, and the anchor under it, which is
  where the camera looks: picture and scene fade about one point. The record starts whole and
  ends on its pulsar map.

**When it plays.** When the view is picked: from the dropdown, the search, a button or a link in
an info panel.

- **Never when the page starts on the view** (a reload, back/forward): `booting`.
- **Not with `?intro=0`**, which the browser tests' fixtures use, **nor with reduced motion.**
- **Not with its switch off.** The switch is an optional set declared `persist: true`: the viewer
  keeps such a set in `localStorage` (`sa3.set.<key>`), so off stays off across visits. Every
  other set is a state of the picture and is forgotten on reload.

**The timeline.** The intro's timings and fade curve.

1. The whole picture shows, framed by the slide whose box is nearest the window's shape; `show`
   is switched on; the camera is placed where the picture will lie once zoomed in. A resize
   places both again.
2. Once the image has loaded, 0.5 s later, the picture zooms in to its box over 0.5 s, and is
   held there for the rest of the intro's 1.5 s. Then it fades over 1.25 s. A click or a key
   skips to the box and the fade; an image that fails to load is lifted at once.
3. The overlay is removed and **the camera stays where it is** (7 Dec 2026; it used to ease out
   to the view's usual framing): the reader is left looking at the picture's own framing, drawn
   in the scene. Orient goes to the usual framing. `show` stays on.

`__SA3.opening()` reports `{state: off|picture|fading|done, image, slide}` for the tests.

**The files.** `hybrasil/web/opening/<name>/`: the slides, `opening.json`, and whatever made them
(for the record, `make_opening.py`, `marks.json` and a README with the photograph's source). Only
the slides are served (`/opening/<name>/<slide>.webp`) and copied to the static site.

## Music

The web app plays "Apoapsis", by Jake Summers: one of two tracks of it, looping,
from the moment the intro's map has gone. This happens in both `--serve` and the
static site. The file-based page and the Plotly viewer have no music and no
control for it (`window.SA3_MUSIC` is null there). Nor has an embedded page
(`?embed=1`, the MCP panel): the tracks may be there, and `MUSIC` is null all the same.

**When it starts.** `music.start()`, in the `// ── Music ──` block of
`three_viewer.js`.

- **When the intro's fade-out ends**: the same timer that removes the map
  (`closeIntro()`), whether the map ran its course, was skipped with a click or
  was lifted early.
- **Where no map plays** (a reload, back/forward, reduced motion), once the
  first scene is up.
- **Never from the Golden Record opening**, which neither starts it nor starts
  it again: an opening is a view's, the music is the site's.
- **Not by itself with `?intro=0`.** There it starts off (and nothing is
  remembered), so the browser tests' pages are silent; the icon still plays it.
- **A browser that holds sound gets it at the first click or key.** Most do:
  a page that has not been touched may not make a sound, and `play()` is
  refused. The music then waits (`held`) for the first `pointerdown`,
  `pointerup`, `keydown`, `touchend` or `click` anywhere but on its own control,
  and starts there. A visitor who clicked through the map has already touched
  the page, and hears it as the map goes. Nothing is fetched while it waits.

**It plays on through every system.** Opening a system never reloads the page,
and the music is one `Audio` element the scene code never touches.

**It loops at 7:42.** The loop is in the files, not in the viewer: each track
ends at the loop point (`loop_seconds` in `music.json`, 462), and the element
has `loop` set. No timer watches the clock, so a background tab loops on time.
`hybrasil/web/music/README.md` says how the files are cut.

**The control** is in the `// ── Music ──` part of the `ui` block: an audio icon
right of the search button, and an arrow beside it, as Play has.

- **The icon turns the sound off or on.** Off, it is crossed out: the same
  speaker, dimmed, under a stroke from corner to corner (`.sa3-cross`), with
  `data-state="off"` and `aria-pressed="false"`.
- **Off is remembered** in `localStorage['sa3.music']`, as the sky's switch is:
  a reload or a later visit leaves it off, and fetches no track, until the
  visitor switches it on again.
- **The arrow lists the tracks** under the piece's name and composer. A visit
  with no track picked draws one at random. A pick is remembered
  (`localStorage['sa3.music.track']`), switches the sound on, and carries on
  where the other track had got to: the two are one piece, bar for bar.
- **Paused or started from outside** (a media key, a headset), the icon shows
  what is so, and the remembered setting is left as the visitor set it.
- **On a phone it stays on the bar**, right of ⋯ (where the search is), rather
  than folding into that menu: one touch from silence.

`__SA3.music()` reports `{on, due, held, playing, track, picked, remembered,
time, duration, loop, src}` for the tests, and `__SA3.musicElement()` is the
element. A test that needs the browser's hold puts it on itself
(`_HOLD_SOUND` in `tests/test_browser.py`): Playwright's own `evaluate()` counts
as the visitor's touch, so the test browser never holds anything.

**Files.** The tracks and `music.json` live in `hybrasil/web/music/`, with the
script that makes them from the masters.

- **`--serve`:** served at `/music/<name>`, in whole or by byte range
  (`byte_range()`, `_send_file()` in `web/app.py`): an audio element asks for a
  range to carry on mid-track, and Safari will not play without one. Only the
  files `music.json` names are served; `music_files()` is the list.
- **`--build-site`:** copied to `site/music/` and referenced relatively.
- **The page** gets `music_config()` as `window.SA3_MUSIC`: title, artist, the
  loop point and each track's key, label and URL.

**Whose it is.** The music is Jake Summers's, and he licenses it under CC BY 4.0
(`LICENSE-MUSIC`, since 19 Dec 2026): anyone may use it who credits him and
Hybrasil. Neither of the project's own licences reaches it.

- **The credit is written once**, in `about.json`'s `music_credit`, beside
  `licences.music`. The About panel's Licences and `/llms.txt` read it from
  there. `NOTICE`, `THIRD_PARTY_NOTICES.md`, `README.md` and the music's own
  README carry the same words by hand, and `tests/test_music.py` checks each
  against `about.json`. Change the credit there, then in those four.
- **The About panel also credits him** from `about.json`'s `credits`, where a
  null link leaves a credit as plain text.
- **The licence is the composer's to give**, not the project's. Nothing here
  can widen or narrow it without him.

## The static site (`--build-site`, `hybrasil/web/static_site.py`)

The hosted app is the API written out as files, so no server and no Google
credential is ever online (Cloudflare Pages, with GitHub Pages as the
fallback).

Beside each scene it writes the system's facts file (`api/facts/`), and for
machines `llms-full.txt` (every system and its link), `sitemap.xml`, and the two
files the MCP server reads (`api/mcp.json`, `api/mcp-panel.json`). `/mcp` itself
is `functions/mcp.js`, a Cloudflare function, so the GitHub Pages fallback has
the data and the links but no connector. See `docs/architecture/mcp.md`.

```bash
HYBRASIL_DATA_SOURCE=snapshot python -m hybrasil.cli --build-site site
```

- `site/index.html` is `app_page()`, the server's own shell, with relative
  URLs: `SA3_API = "api"`, `SA3_INDEX_URL = "api/systems.json"`, `SA3_SKY =
  "sky/milky_way_4k.jpg"`. Nothing starts with `/`, so the site works under a
  path prefix (a GitHub Pages project site) as well as at a domain's root.
- `site/api/systems.json` is `/api/systems`, with one addition: every entry
  carries `url`, its scene file. The viewer fetches `entry.url` when there is
  one and `${API}/systems/<id>` otherwise, so **the browser never turns an id
  into a file name** and there is no second copy of `slug()` in JavaScript.
- `site/api/systems/<slug>.json` is `/api/systems/<id>`. `slug()` lower-cases
  and hyphenates (`catalog:tau Cet` -> `catalog-tau-cet`); ids that slug alike,
  case included, get a hash suffix (`scene_files()`), because Windows and
  macOS file systems ignore case.
- `llms.txt`, from `discovery.llms_txt()`.
- `_headers` (Cloudflare's caching and security headers), `robots.txt`,
  `.nojekyll` (GitHub Pages), the 4k sky, and the intro's maps, the openings'
  pictures and the music's tracks in `intro/`, `opening/` and `music/`.

**The build is strict where the server is forgiving.** No catalog, or any one
system failing to build, fails the whole build (`SiteBuildError`, naming every
failure): a partial site is not one to deploy. The index's `catalog.error` is
always null, because the server's error text can name a local path.

**Size.** From the 10 Oct 2026 snapshot: 496 systems, about 416 MB of JSON,
median 0.5 MB a scene and 6.2 MB the largest (the Sgr A* Cluster), in
2 minutes. That fits Cloudflare Pages (25 MiB a file, 20,000 files), and a
scene travels compressed (Solar: 1.4 MB, 0.55 MB gzipped). Most of a scene is
orbit-line coordinates (`lines`). Trimming their precision is the obvious cut
if size ever matters; it must leave band geometry alone (CLAUDE.md, the
flat-disc rule).

### Deploy: hybrasil.app is `main`

`.github/workflows/pages.yml` builds the site from the committed snapshot and
uploads it to the Cloudflare Pages project `hybrasil`. The project is a
**Direct Upload** project, not a Git-integrated one: GitHub Actions is the
link to the repository. Three things follow from that.

- **Tests gate the deploy.** The deploy job `needs` the `tests` job, which is
  `tests.yml` called as a reusable workflow, so a red commit never goes live.
- **There is one deploy source.** The guard is `github.repository ==
  'CadeSummers/Hybrasil' && github.ref == 'refs/heads/main'`. Hybrasil-dev
  carries the same files and runs the tests, but its deploy is skipped. No
  branch gets a preview build.
- **The weekly run rebuilds the same commit.** Scenes start at build time, so a
  Monday cron keeps the planets where they are now. `workflow_dispatch` does
  the same by hand.

The workflow never runs on `pull_request`, because the deploy holds secrets.

**`main` changes only by squash-merging a pull request.** The repository's
`main` ruleset requires all of the following:

- a pull request, with no approving review (there is one maintainer);
- the `tests` check;
- linear history.

Commit signatures are not required (since 12 Oct 2026): local commits are
unsigned, and the rule blocked every merge.

A change goes to the public repo as a short-lived `pr/<name>` branch, which is
deleted on merge. The local pre-push hook allows that branch and refuses a
direct push to `main`. Snapshot pull requests (`catalog.md`) follow the same
route on `snapshot/auto`.

It writes `wrangler.toml` from `wrangler.example.toml` and applies the D1
migrations before deploying (`suggestions.md` § Setup). Its secrets live in the
GitHub environment `production`, which is restricted to `main`.

## Telling crawlers and agents whose it is (`hybrasil/web/discovery.py`)

The defence against copies is being the canonical
upstream, so the site says so to anything that reads it. Every piece comes
from `hybrasil/about.json`, the About panel's file, so a DOI or a licence is
changed in one place:

- **The page head** (`head_html()`, passed by `app_page()` into
  `build_app_html(head=...)`): a description, `<link rel="canonical">`, and
  schema.org JSON-LD, a `SoftwareApplication` for the map and a `Dataset` for
  the data, each with its own licence, the author by ORCID, and an
  `identifier` once its DOI is in `about.json`. The server's page and the
  static site's carry it; a standalone `--output html` file does not.
- **`/llms.txt`** (`llms_txt()`): served by `--serve` and written by
  `--build-site`.
- **`AGENTS.md`**, hand-written, says the same to coding agents and points at
  `CLAUDE.md` for the working rules.

The citations are worded as the About panel words them (`citations()` mirrors
`three_viewer.js`'s). `tests/test_discovery.py` checks all three against
`about.json`, and that every tracked source file carries its SPDX header.

Scenes start at the build time, like the server's, so a weekly rebuild keeps
the animation current. `tests/test_static_site.py` covers the files and a
path-prefixed serve; `tests/test_browser.py -k static_site` opens the site in
Chromium from `/hybrasil/` and runs the band click-through on every featured
system.
