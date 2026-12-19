# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Rebuild the web app's music and music.json from the composer's masters.

    pip install imageio-ffmpeg              # conversion only, not a runtime need
    python hybrasil/web/music/make_music.py <folder holding the two WAV masters>

The inputs are the two masters of "Apoapsis" by Jake Summers, one per track of
``TRACKS`` (the maintainer keeps them in ``music/``, which git ignores: 85 MB
each).  For each it writes

* ``<key>.mp3``, the track cut at the loop point, ``LOOP_SECONDS`` (7:42), and
  named in its ID3 tag;
* ``music.json``, the piece's title and composer, the loop point, and each
  track's key, label and file.

**The loop is in the file.**  Each master runs on past 7:42 into a few seconds
of dying tail and then silence; the piece is written to start again there.  So
the file ends there, and the viewer only sets ``loop`` on its audio element
(three_viewer.js, "Music"): the browser does the looping, with no timer to be
late in a background tab.  The last ``FADE_SECONDS`` fade to nothing, so the
join cannot click; the masters are already 20 dB down by then.  Nothing else is
changed: the level is the master's own.

An ffmpeg on the PATH is used if there is one, else imageio-ffmpeg's.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent

TITLE = "Apoapsis"
ARTIST = "Jake Summers"
LOOP_SECONDS = 462          # 7:42, where the piece starts again
FADE_SECONDS = 0.5          # the last of it, faded to nothing
# Constant bit rate, so a byte offset is a time: a browser asked to carry on at 3:10 of the other
# track lands on 3:10, where a variable rate's seek table put it most of a second out (and Chrome
# then reported a 7:42.7 track).  192 kbit/s is 11 MB a track.
BITRATE = "192k"

# key (the file's name, and what the viewer remembers a choice by), label (the
# dropdown's row), master (the file in the folder given).
TRACKS = [
    ("apoapsis", TITLE, "Apoapsis - Jake Summers.wav"),
    ("apoapsis-extra-piano", f"{TITLE} (extra piano)", "Apoapsis (extra piano) - Jake Summers.wav"),
]


def _ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
    except ImportError:
        sys.exit("no ffmpeg on the PATH: pip install imageio-ffmpeg")
    return imageio_ffmpeg.get_ffmpeg_exe()


def encode(master: Path, out: Path, label: str) -> None:
    cut = (f"atrim=end={LOOP_SECONDS},"
           f"afade=t=out:st={LOOP_SECONDS - FADE_SECONDS}:d={FADE_SECONDS}")
    subprocess.run([
        _ffmpeg(), "-y", "-v", "error", "-i", str(master), "-af", cut,
        "-c:a", "libmp3lame", "-b:a", BITRATE,
        # The tag says what it is and whose; nothing of the master's own, and
        # no encoder version, so the same master always makes the same file.
        "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact",
        "-metadata", f"title={label}", "-metadata", f"artist={ARTIST}",
        "-id3v2_version", "3", str(out)], check=True)


def main(folder: str) -> None:
    tracks = []
    for key, label, master in TRACKS:
        src = Path(folder) / master
        if not src.exists():
            sys.exit(f"missing master: {src}")
        out = HERE / f"{key}.mp3"
        encode(src, out, label)
        tracks.append({"key": key, "label": label, "file": out.name})
        print(f"{out.name}: {out.stat().st_size / 1e6:.2f} MB")
    (HERE / "music.json").write_text(json.dumps(
        {"title": TITLE, "artist": ARTIST, "loop_seconds": LOOP_SECONDS, "tracks": tracks},
        indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
