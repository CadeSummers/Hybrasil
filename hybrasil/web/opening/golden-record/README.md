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

## The picture and its slides

There is one picture, `record.webp`: the whole photograph at its own size (2389 × 2389), its
edge feathered into its own black, which the viewer fills the rest of the window with. A slide
is a way of framing it for a window shape (7 Dec 2026; before that each slide was a picture of
its own):

| Slide | Made for | Zoomed in, the window is this much of the photograph across |
|---|---|---|
| `mobile` | a phone held upright (9 : 16) | 960 px |
| `standard` | most monitors and laptops (16 : 9) | 2100 px |
| `ultrawide` | ultrawide monitors (21 : 9) | 2300 px |

- **The opening starts on the whole record** (`full`: its side as a fraction of the window's
  shorter side), **then zooms in to the pulsar map** (`box`: a part of the picture centred on
  the map's centre, which comes to cover the window). So the map's centre ends in the middle of
  any window, and so does the Sun under it: picture and scene fade about the same point, which
  is also where the camera looks.
- **How much of the map each box holds:** the two wide ones all of it. The upright one holds
  480 px either side of the centre, so the long line to the Galaxy's centre runs off the right
  of the window. The scale and the roll are fixed all the same.
- **`opening.json`:** for each slide, `full`, `box` and two points as fractions of the image. `mark` is the centre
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
