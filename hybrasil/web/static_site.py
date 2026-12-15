# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The web app as static files: every scene built ahead of time, no server.

    python -m hybrasil.cli --build-site site

writes

    site/index.html                  the viewer shell (web/app.py's, relative URLs)
    site/api/systems.json            the index /api/systems would serve
    site/api/systems/<slug>.json     one file per system, as /api/systems/<id>
    site/api/facts/<slug>.json       the same system's facts (web/facts.py): what the MCP server answers from
    site/api/facts/<slug>/<n>.json   one object of a view
    site/llms-full.txt, sitemap.xml  every system and its link (web/discovery.py)
    site/sky/milky_way_4k.jpg        the background Milky Way
    site/intro/*                     the intro's maps (web/intro/)
    site/opening/*/*                 the pictures a view opens on (web/opening/)
    site/music/*                     the music's tracks (web/music/)
    site/llms.txt                    the canonical home, licences and citations (web/discovery.py)
    site/_headers, robots.txt, .nojekyll

so any static host can serve it -- Cloudflare Pages, or GitHub Pages as the
fallback -- under any path.  Every URL the page asks for is relative, and each
index entry carries the `url` of its scene file, so the browser never has to
turn a system id (``catalog:tau Cet``) into a file name itself.

The build is strict where the server is forgiving: a site without its catalog,
or with a system that failed to build, is not one to deploy, so either fails
the whole build.  Scenes start at the build time, like the server's; a weekly
rebuild keeps them current.
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import Callable, Optional

from ..viz.three_viewer import (INTRO_DIR, MUSIC_DIR, OPENING_DIR, SKY_DIR, SKY_FILE, intro_files, music_files,
                                opening_files)
from . import discovery
from .app import SystemLibrary, app_page
from .facts import FACTS_DIR as _FACTS, credit
from .links import SlugClash, slug, slugs       # noqa: F401  (slug: re-exported, as it began here)
from .mcp_panel import panel

API_DIR = "api"
SCENE_DIR = f"{API_DIR}/systems"
FACTS_DIR = f"{API_DIR}/{_FACTS}"
# Answered by the Cloudflare function functions/api/suggestions.js, not a file.
SUGGEST_PATH = f"{API_DIR}/suggestions"
# The Turnstile widget's site key (public by design); its secret is a
# Cloudflare secret the function reads.  Without one the form still shows,
# and the function refuses every submission.
SITEKEY_ENV = "HYBRASIL_TURNSTILE_SITEKEY"
INDEX_FILE = f"{API_DIR}/systems.json"
# What the MCP server (functions/mcp.js) says about the site, and the panel it shows a system in.
MCP_FILE = f"{API_DIR}/mcp.json"
MCP_PANEL_FILE = f"{API_DIR}/mcp-panel.json"
SKY_PATH = f"sky/{SKY_FILE}"
INTRO_PATH = "intro/"
OPENING_PATH = "opening/"
MUSIC_PATH = "music/"

# Cloudflare Pages reads this file; GitHub Pages ignores it.  Scenes change
# with each build, the sky never does, the intro's maps and the music seldom.
HEADERS = f"""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()

/{API_DIR}/*
  Cache-Control: public, max-age=3600
  Access-Control-Allow-Origin: *

/sky/*
  Cache-Control: public, max-age=2592000
  Access-Control-Allow-Origin: *

/intro/*
  Cache-Control: public, max-age=86400

/opening/*
  Cache-Control: public, max-age=86400

/music/*
  Cache-Control: public, max-age=604800
"""

ROBOTS = "User-agent: *\nAllow: /\n"
SITEMAP_FILE = "sitemap.xml"


class SiteBuildError(RuntimeError):
    """The site is incomplete and must not be deployed."""


def scene_files(ids: list[str]) -> dict[str, str]:
    """{id: file name}: each system's slug (links.py), unique even where two ids slug alike."""
    try:
        return {i: f"{s}.json" for i, s in slugs(ids).items()}
    except SlugClash:
        raise SiteBuildError("two systems map to the same scene file") from None


def _write_json(path: Path, value) -> int:
    data = json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    path.write_bytes(data)
    return len(data)


def write_mcp_files(library: SystemLibrary, out: Path, initial: str) -> int:
    """api/mcp.json: the site's name, home and credit, as the MCP server gives them; and
    api/mcp-panel.json, the page it shows a system in (mcp_panel.py)."""
    a = discovery.about()
    p = panel(library.bands, initial, a["site"])
    return _write_json(out / MCP_FILE, {
        "title": a["title"], "tagline": a["tagline"], "site": a["site"],
        "credit": credit(a), "panel_uri": p["uri"],
    }) + _write_json(out / MCP_PANEL_FILE, p)


def build_site(library: SystemLibrary, out_dir, initial: str = "solar", *,
               require_catalog: bool = True,
               progress: Optional[Callable[[int, int, str], None]] = None) -> dict:
    """Write the whole site into `out_dir`, replacing what is there.

    Returns a summary: system count, bytes written, the catalog's title.
    Raises SiteBuildError if the catalog did not load (unless
    `require_catalog` is false) or any system failed to build.
    """
    out = Path(out_dir)
    status = library.catalog_status()
    if require_catalog and not status["available"]:
        raise SiteBuildError(f"the catalog did not load: {status['error']}")
    index = library.index()
    if not any(e["id"] == initial for e in index):
        raise SiteBuildError(f"the initial system {initial!r} is not in the index")

    files = scene_files([e["id"] for e in index])
    if out.exists():
        shutil.rmtree(out)
    (out / SCENE_DIR).mkdir(parents=True)
    (out / FACTS_DIR).mkdir(parents=True)

    total = 0
    failed: list[str] = []
    for n, entry in enumerate(index, 1):
        if progress:
            progress(n, len(index), entry["id"])
        try:
            payload = library.scene(entry["id"])
        except Exception as e:                   # collect them all, then fail
            failed.append(f"{entry['id']}: {e.__class__.__name__}: {e}")
            continue
        total += _write_json(out / SCENE_DIR / files[entry["id"]], payload)
        try:
            summary, objects = library.facts(entry["id"])
        except Exception as e:
            failed.append(f"{entry['id']} (facts): {e.__class__.__name__}: {e}")
            continue
        total += _write_json(out / FACTS_DIR / files[entry["id"]], summary)
        if objects:
            (out / FACTS_DIR / entry["slug"]).mkdir()
            for n, obj in enumerate(objects):
                total += _write_json(out / FACTS_DIR / entry["slug"] / f"{n}.json", obj)
    if failed:
        raise SiteBuildError(f"{len(failed)} system(s) failed to build:\n  " + "\n  ".join(failed))

    # The index the server would send, each entry pointing at its file.  Only
    # the catalog's title goes out: the server's error text can name a path.
    systems = [dict(e, url=f"{SCENE_DIR}/{files[e['id']]}", facts_url=f"{FACTS_DIR}/{files[e['id']]}")
               for e in index]
    total += _write_json(out / INDEX_FILE, {
        "systems": systems,
        "catalog": {"available": status["available"], "title": status["title"], "error": None},
    })

    total += write_mcp_files(library, out, initial)

    page = app_page(library, initial, api_base=API_DIR, index_url=INDEX_FILE, sky=SKY_PATH,
                    suggest_url=SUGGEST_PATH,
                    turnstile_sitekey=os.environ.get(SITEKEY_ENV) or None,
                    intro_base=INTRO_PATH, opening_base=OPENING_PATH, music_base=MUSIC_PATH)
    (out / "index.html").write_text(page, encoding="utf-8")
    total += len(page.encode("utf-8"))
    sky = SKY_DIR / SKY_FILE
    if sky.exists():
        (out / "sky").mkdir()
        shutil.copyfile(sky, out / SKY_PATH)
        total += sky.stat().st_size
    names = intro_files()
    if names:
        (out / INTRO_PATH).mkdir()
        for name in names:
            shutil.copyfile(INTRO_DIR / name, out / INTRO_PATH / name)
            total += (INTRO_DIR / name).stat().st_size
    for name in opening_files():
        (out / OPENING_PATH / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(OPENING_DIR / name, out / OPENING_PATH / name)
        total += (OPENING_DIR / name).stat().st_size
    names = music_files()
    if names:
        (out / MUSIC_PATH).mkdir()
        for name in names:
            shutil.copyfile(MUSIC_DIR / name, out / MUSIC_PATH / name)
            total += (MUSIC_DIR / name).stat().st_size
    (out / "_headers").write_text(HEADERS, encoding="utf-8")
    site = discovery.about()["site"]
    (out / "robots.txt").write_text(f"{ROBOTS}\nSitemap: {site}/{SITEMAP_FILE}\n", encoding="utf-8")
    (out / discovery.LLMS_FILE).write_text(discovery.llms_txt(), encoding="utf-8")
    (out / discovery.LLMS_FULL_FILE).write_text(discovery.llms_full_txt(index), encoding="utf-8")
    (out / SITEMAP_FILE).write_text(discovery.sitemap_xml(index), encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")   # GitHub Pages: serve as-is

    return {"systems": len(index), "bytes": total, "catalog": status["title"]}
