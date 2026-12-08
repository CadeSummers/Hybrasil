# The Golden Record opening

The Nearest Pulsars and Magnetars view opens on one of these slides: NASA's photograph of the
cover of the Voyager Golden Record. It then fades into the scene, where the cover's pulsar map
is drawn as lines from the Sun (`docs/architecture/web-app.md`, "Opening";
`docs/architecture/pulsars.md`, "The Voyager pulsar map").

## The photograph

- **Title:** Voyager Record Cover.
- **Credit:** NASA/JPL-Caltech.
- **Page:** https://science.nasa.gov/image-detail/voyager-record-cover-446eb9
- **File:** https://science.nasa.gov/wp-content/uploads/2024/03/voyager-record-cover-446eb9.jpg
  (2389 × 2389 px, fetched 7 Dec 2026; its SHA-256 is in `marks.json`).
- **Use:** JPL's image use policy (https://www.jpl.nasa.gov/jpl-image-use-policy/) allows use for
  any purpose without prior permission, with the credit line "Courtesy NASA/JPL-Caltech". The
  credit is in the About panel (`hybrasil/about.json`).

The photograph itself is not in the repository; the slides made from it are.

## The slides

| Slide | Size | For |
|---|---|---|
| `mobile.webp` | 1080 × 1920 | a phone held upright |
| `standard.webp` | 2560 × 1440 | most monitors and laptops |
| `ultrawide.webp` | 3440 × 1474 | ultrawide monitors |

- **Each slide is a part of the photograph, the centre of the pulsar map at its own centre**
  (7 Dec 2026; before that it was the whole cover, the map low and to the left). A window gets
  the slide whose shape is nearest its own and draws it `cover` and centred, so the map's centre
  is in the middle of any window, and so is the Sun under it: picture and scene fade about the
  same point, which is also where the camera looks. Where a slide reaches past the photograph
  it is filled with the photograph's own black.
- **How much of the map each shows:** the two wide slides hold all of it (1050 and 1150 px of
  the photograph either side of the centre). The upright one holds 480 px either side, so the
  long line to the Galaxy's centre runs off its right edge, and its `ruler` is beyond the slide
  (`x` > 1). The scale and the roll are fixed all the same.
- **`opening.json`:** for each slide, two points as fractions of the image. `mark` is the centre
  of the pulsar map, where its lines meet. `ruler` is the far end of the long line to the
  Galaxy's centre. The viewer puts the Sun under the first and the Galaxy's centre under the
  second, which fixes the scale and the roll (0.46° in this photograph).
- **`lines`:** the direction of every etched line, measured in the photograph, in degrees
  counterclockwise from the line to the Galaxy's centre. There are 13: the Crab's line and
  B0525+21's are 0.7° apart and measure as one. Each is within 2° of its pulsar's galactic
  longitude (`tests/test_voyager_map.py`), which also shows the map is drawn as seen from the
  north galactic pole.
- **The etched lengths are not used.** They are the distances of 1971, off by factors of several,
  so a drawn line is longer or shorter than the etched one it lies along.

## Rebuilding

```bash
python hybrasil/web/opening/golden-record/make_opening.py path/to/voyager-record-cover-446eb9.jpg
```

Needs `pillow` and `numpy`, for the conversion only. `marks.json` holds the two points in the
photograph's pixels, read off by eye; the script refuses a different file (by SHA-256) and
refuses a centre that is not where the lines are sharpest.
