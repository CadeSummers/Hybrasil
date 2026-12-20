# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The web app's music (docs/architecture/web-app.md, "Music"; hybrasil/web/music/).

"Apoapsis" by Jake Summers, a track or two of it: what is shipped, where it
loops, how the server and the static site hand it over, who is credited and
what licence it is under.  What the page does with it is in
tests/test_browser.py, "Music".
"""

import json
import re
import threading
from pathlib import Path
import urllib.error
import urllib.request

import pytest

from hybrasil.viz.three_viewer import MUSIC_DIR, _page, about, build_app_html, music_config, music_files
from hybrasil.web.app import byte_range, make_server
from hybrasil.web.static_site import HEADERS, build_site
from tests.test_web_app import _library

CONFIG = json.loads((MUSIC_DIR / "music.json").read_text(encoding="utf-8"))
LOOP = 7 * 60 + 42
ROOT = Path(__file__).parent.parent


def _words(path) -> str:
    """A text file as one run of words: no line breaks, no quote or list markers at a line's start."""
    text = (ROOT / path).read_text(encoding="utf-8")
    return " ".join(re.sub(r"(?m)^\s*>\s?", "", text).split())


def mp3_seconds(data: bytes) -> float:
    """How long an MPEG-1 Layer III file plays, counted frame by frame."""
    i = 0
    if data[:3] == b"ID3":                 # the tag's size is four 7-bit bytes
        i = 10 + ((data[6] << 21) | (data[7] << 14) | (data[8] << 7) | data[9])
    frames, rate, rates = 0, 44100, set()
    while i + 4 <= len(data):
        h = int.from_bytes(data[i:i + 4], "big")
        if h >> 21 != 0x7FF:
            break
        assert (h >> 19) & 3 == 3 and (h >> 17) & 3 == 1, "not MPEG-1 Layer III"
        kbps = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320][(h >> 12) & 15]
        rate = [44100, 48000, 32000][(h >> 10) & 3]
        rates.add(kbps)
        i += 144000 * kbps // rate + ((h >> 9) & 1)
        frames += 1
    assert i == len(data), "the file does not end on a frame"
    assert len(rates) == 1, f"not a constant bit rate: {sorted(rates)}"
    return (frames - 1) * 1152 / rate      # the first frame is the encoder's own, not sound


class TestTheTracks:
    def test_the_piece_is_apoapsis_by_jake_summers(self):
        assert CONFIG["title"] == "Apoapsis" and CONFIG["artist"] == "Jake Summers"
        assert [t["label"] for t in CONFIG["tracks"]] == ["Apoapsis", "Apoapsis (extra piano)"]
        keys = [t["key"] for t in CONFIG["tracks"]]
        assert len(set(keys)) == len(keys) == 2

    def test_it_loops_at_7_42(self):
        assert CONFIG["loop_seconds"] == LOOP == 462

    @pytest.mark.parametrize("track", CONFIG["tracks"], ids=lambda t: t["key"])
    def test_each_file_ends_at_the_loop_point(self, track):
        # The loop is in the file: the viewer only sets `loop` on its audio element.  An MP3
        # carries a twentieth of a second of encoder padding, which a browser trims.
        seconds = mp3_seconds((MUSIC_DIR / track["file"]).read_bytes())
        assert LOOP <= seconds < LOOP + 0.1, seconds

    @pytest.mark.parametrize("track", CONFIG["tracks"], ids=lambda t: t["key"])
    def test_each_file_is_named_for_the_track_and_its_composer(self, track):
        tag = (MUSIC_DIR / track["file"]).read_bytes()[:256]
        assert tag[:3] == b"ID3"
        assert b"TIT2" in tag and track["label"].encode("ascii") + b"\x00" in tag
        assert b"TPE1" in tag and b"Jake Summers\x00" in tag

    @pytest.mark.parametrize("track", CONFIG["tracks"], ids=lambda t: t["key"])
    def test_each_file_is_one_the_host_will_take(self, track):
        # Cloudflare Pages refuses a file over 25 MiB.
        assert 1_000_000 < (MUSIC_DIR / track["file"]).stat().st_size < 25 * 2 ** 20

    def test_the_files_served_are_the_tracks_and_nothing_else(self):
        assert music_files() == [t["file"] for t in CONFIG["tracks"]]
        assert all(name.endswith(".mp3") for name in music_files())


class TestThePage:
    def test_the_config_gives_each_track_its_address(self):
        cfg = music_config()
        assert cfg["title"] == "Apoapsis" and cfg["artist"] == "Jake Summers" and cfg["loop_seconds"] == LOOP
        assert cfg["tracks"] == [
            {"key": "apoapsis", "label": "Apoapsis", "url": "/music/apoapsis.mp3"},
            {"key": "apoapsis-extra-piano", "label": "Apoapsis (extra piano)",
             "url": "/music/apoapsis-extra-piano.mp3"}]
        assert music_config("music/")["tracks"][0]["url"] == "music/apoapsis.mp3"     # the static site's

    def test_the_web_app_ships_it_and_a_file_page_does_not(self):
        page = build_app_html("solar", music=music_config())
        assert '"url":"/music/apoapsis.mp3"' in page
        assert "window.SA3_MUSIC   = null;" in build_app_html("solar")
        assert "window.SA3_MUSIC   = null;" in _page({}, {}, {}, "solar", "", None, "t", None)


class TestCredit:
    def test_about_credits_the_music_to_jake_summers(self):
        music = [c for c in about()["credits"] if c[0] == "Music"]
        assert music == [["Music", "Apoapsis, by Jake Summers", None]]

    def test_it_is_his(self):
        notices = _words("THIRD_PARTY_NOTICES.md")
        assert "Apoapsis" in notices and "Jake Summers" in notices and "hybrasil/web/music/" in notices
        assert "his work and his copyright" in notices


class TestLicence:
    """The music is its composer's, under CC BY 4.0, to be credited to him and to Hybrasil (19 Dec 2026)."""

    def test_the_licence_file_is_cc_by_4_0_and_not_the_datas(self):
        text = (ROOT / "LICENSE-MUSIC").read_text(encoding="utf-8")
        assert text.startswith("Attribution 4.0 International\n")
        assert "Creative Commons Attribution 4.0 International Public License" in text
        assert "Section 3 -- License Conditions." in text and "ShareAlike" not in text
        # The data's is the other licence, with the clause this one lacks.
        assert "ShareAlike" in (ROOT / "LICENSE-DATA").read_text(encoding="utf-8")

    def test_about_names_the_licence_beside_the_codes_and_the_datas(self):
        music = about()["licences"]["music"]
        assert music == {"name": "CC BY 4.0", "url": "https://creativecommons.org/licenses/by/4.0/"}
        assert set(about()["licences"]) == {"code", "data", "music"}

    def test_the_credit_names_the_piece_its_composer_hybrasil_and_the_licence(self):
        a = about()
        credit = a["music_credit"]
        for must in (f'"{CONFIG["title"]}"', f'by {CONFIG["artist"]}', "from Hybrasil", a["site"],
                     a["licences"]["music"]["name"]):
            assert must in credit, must
        assert credit == 'Music: "Apoapsis" by Jake Summers, from Hybrasil, CC BY 4.0, https://hybrasil.app'

    @pytest.mark.parametrize("path", ["NOTICE", "THIRD_PARTY_NOTICES.md", "README.md", "CITATION.cff",
                                      "hybrasil/web/music/README.md"])
    def test_every_notice_gives_that_credit_word_for_word(self, path):
        assert about()["music_credit"] in _words(path), path

    @pytest.mark.parametrize("path", ["NOTICE", "THIRD_PARTY_NOTICES.md", "README.md", "AGENTS.md",
                                      "hybrasil/web/music/README.md"])
    def test_every_notice_points_at_the_licence_and_none_says_it_has_none(self, path):
        text = _words(path)
        assert "LICENSE-MUSIC" in text, path
        assert "CC BY 4.0" in text or "Attribution 4.0" in text, path
        # What these said before the licence: his, here with his permission, to be asked for.
        for gone in ("with his permission", "ask him", "under neither licence."):
            assert gone not in text, (path, gone)

    def test_the_citation_file_lists_it_under_its_own_licence(self):
        text = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        entry = text[text.index("type: sound-recording"):]
        assert "title: Apoapsis" in entry and "given-names: Jake" in entry and "license: CC-BY-4.0" in entry

    def test_llms_txt_states_the_licence_and_the_credit(self):
        from hybrasil.web import discovery
        text, a = discovery.llms_txt(), about()
        assert f"[Music: CC BY 4.0]({a['licences']['music']['url']})" in text
        assert a["music_credit"] in text
        assert "images and music that keep their own terms" not in text

    def test_the_package_ships_the_licence_with_the_tracks(self):
        project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        assert 'license-files = ["LICENSE", "LICENSE-DATA", "LICENSE-MUSIC"]' in project
        assert '"web/music/*.mp3"' in project


class TestByteRanges:
    @pytest.mark.parametrize("header,span", [
        (None, None), ("", None),
        ("bytes=0-", (0, 999)), ("bytes=0-1", (0, 1)), ("bytes=100-", (100, 999)),
        ("bytes=-10", (990, 999)), ("bytes=3-99999", (3, 999)), ("bytes=999-", (999, 999)),
        ("bytes=1000-", (1000, 1000)), ("bytes=-0", (1000, 1000)),         # past the end: 416
        ("bytes=5-2", None), ("bytes=0-5,7-9", None), ("items=0-1", None), ("bytes=a-b", None),
        ("bytes=-", None),
    ])
    def test_a_range_header_is_read_or_ignored(self, header, span):
        assert byte_range(header, 1000) == span


@pytest.fixture(scope="module")
def server():
    srv = make_server(_library(), "solar", port=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
    srv.server_close()


def _fetch(url, **headers):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


class TestTheServer:
    def test_a_track_is_served_whole(self, server):
        for name in music_files():
            status, headers, body = _fetch(f"{server}/music/{name}")
            assert status == 200 and headers["Content-Type"] == "audio/mpeg"
            assert headers["Accept-Ranges"] == "bytes"
            assert body == (MUSIC_DIR / name).read_bytes()

    def test_and_in_part_which_an_audio_element_asks_for(self, server):
        whole = (MUSIC_DIR / "apoapsis.mp3").read_bytes()
        status, headers, body = _fetch(f"{server}/music/apoapsis.mp3", Range="bytes=1000-1999")
        assert status == 206 and headers["Content-Range"] == f"bytes 1000-1999/{len(whole)}"
        assert body == whole[1000:2000]
        status, headers, body = _fetch(f"{server}/music/apoapsis.mp3", Range=f"bytes={len(whole) - 500}-")
        assert status == 206 and body == whole[-500:]
        status, headers, body = _fetch(f"{server}/music/apoapsis.mp3", Range="bytes=-300")
        assert status == 206 and body == whole[-300:]

    def test_a_range_past_the_end_is_refused(self, server):
        size = (MUSIC_DIR / "apoapsis.mp3").stat().st_size
        status, headers, _ = _fetch(f"{server}/music/apoapsis.mp3", Range=f"bytes={size}-")
        assert status == 416 and headers["Content-Range"] == f"bytes */{size}"

    def test_nothing_else_of_the_folder_is_served(self, server):
        for name in ("music.json", "make_music.py", "README.md", "../intro/intro.json"):
            assert _fetch(f"{server}/music/{name}")[0] == 404, name

    def test_the_page_carries_the_tracks(self, server):
        page = _fetch(server + "/")[2].decode("utf-8")
        assert '"url":"/music/apoapsis.mp3"' in page and '"artist":"Jake Summers"' in page


class TestTheStaticSite:
    @pytest.fixture(scope="class")
    def site(self, tmp_path_factory):
        out = tmp_path_factory.mktemp("music-site") / "site"
        build_site(_library(), out, "solar")
        return out

    def test_the_tracks_are_there_and_nothing_else_of_the_folder(self, site):
        assert sorted(p.name for p in (site / "music").iterdir()) == sorted(music_files())
        for name in music_files():
            assert (site / "music" / name).read_bytes() == (MUSIC_DIR / name).read_bytes()

    def test_the_page_finds_them_under_any_path(self, site):
        page = (site / "index.html").read_text(encoding="utf-8")
        assert '"url":"music/apoapsis.mp3"' in page           # relative, as every URL is

    def test_the_host_is_told_how_long_to_keep_them(self, site):
        assert "/music/*\n  Cache-Control: public, max-age=604800\n" in HEADERS
        assert "/music/*" in (site / "_headers").read_text(encoding="utf-8")
