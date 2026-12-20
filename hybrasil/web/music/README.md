# The music

The web app plays "Apoapsis", by Jake Summers, from the moment the arrival's map
has faded (`docs/architecture/web-app.md`, "Music"). There are two tracks of it,
the piece as written and the same with an extra piano part. A visit plays one at
random until the visitor picks one.

**The music is Jake Summers's, under CC BY 4.0.** He licenses it under the
Creative Commons Attribution 4.0 International licence (`LICENSE-MUSIC`, at the
repository's root), not under either of the project's own licences. Anyone may
use it who gives this credit, which names him and Hybrasil (`NOTICE`,
`THIRD_PARTY_NOTICES.md`):

    Music: "Apoapsis" by Jake Summers, from Hybrasil, CC BY 4.0, https://hybrasil.app

The About panel gives the licence and the credit (`hybrasil/about.json`:
`licences.music`, `music_credit`), and each file names him in its tag.

| Track | File | Length | Size |
|---|---|---|---|
| Apoapsis | `apoapsis.mp3` | 7:42 | 11.1 MB |
| Apoapsis (extra piano) | `apoapsis-extra-piano.mp3` | 7:42 | 11.1 MB |

- **The loop is in the file.** The piece starts again at 7:42. Each master runs
  on past that into a few seconds of dying tail and then silence, so each file
  is cut there, and the viewer only sets `loop` on its audio element. The
  browser does the looping, with no timer to run late in a background tab. The
  last half second fades to nothing so the join cannot click; the masters are
  already 20 dB down by then.
- **The level is the master's own.** Nothing is normalised or compressed. The
  masters peak at about -11 dBFS, so the music is quiet beside most other sound.
- **MP3, at a constant 192 kbit/s.** Every browser plays MP3. The rate is
  constant so that a byte offset is a time: a newly picked track carries on
  where the last had got to, and a variable rate's seek table put that most of
  a second out.
- **`music.json`:** the piece's title and composer, the loop point in seconds,
  and each track's key (what the viewer remembers a choice by), label (its row
  in the dropdown) and file. Only the files it names are served.
- **Rebuilding:** `make_music.py` makes the tracks and `music.json` from the two
  WAV masters; its docstring gives the command. The masters are not in the
  repository (85 MB each; the maintainer keeps them in `music/`, which git
  ignores). It needs an ffmpeg for the conversion only, not at runtime.
