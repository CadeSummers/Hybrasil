# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The papers and catalogues behind each object: what an info panel lists after the workbook itself.

The December 2026 verification (data/verification_2026_12/) compared the workbook with outside sources object by object.
`object_sources.json` is its list of sources, built by build_object_sources.py there and never edited by hand:
{tab: {object: [[label, url], ...]}}, with 'builtin:<system>' for a featured system's hardcoded bodies.  A label
beginning 'See also:' lists the object without its values having been compared, and one beginning 'Gives a different
value' was compared and disagrees.  See docs/architecture/sources.md.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Optional
from urllib.parse import unquote

# The published copy of the workbook: the sheet itself is private, so a reader without it is sent here.
DATASET_URL = "https://github.com/CadeSummers/Hybrasil/tree/main/data"

PATH = Path(__file__).with_name("object_sources.json")

SYSTEMS, MULTI = "Systems within 100 ly", "Multi-stars within 100 ly"
PLANETS, UNCONFIRMED, EXOMOONS = "Planets within 100 ly", "Unconfirmed within 100 ly", "Exomoons"
PLANETLESS, BRIGHTEST, SGR_A = "Planetless 4+ Stars", "100 Brightest Stars", "Sgr A S-stars"
GALAXIES, SPECIAL = "100 Nearest Galaxies", "Special Objects"
BURSTS = ("100 Nearest FRBs", "100 Nearest GRBs", "Magnetar Giant Flares")
BLACK_HOLES = ("100 Nearest Black Holes", "Nearest Black Hole Candidates")
NEUTRON_STARS = ("100 Nearest Pulsars", "Magnetars", "Voyager Pulsar Map")


@lru_cache(maxsize=1)
def _all() -> dict:
    return json.loads(PATH.read_text(encoding="utf-8"))


MARKS = Path(__file__).with_name("object_marks.json")
ESTIMATE = "estimate"       # the third item of a source that is how a value was estimated, not where it was found


@lru_cache(maxsize=1)
def _marks() -> dict:
    """What the workbook marks pink and orange, per object (data/references_2026_12/build_marks.py)."""
    return json.loads(MARKS.read_text(encoding="utf-8"))


def marks(name: str, *tabs: str) -> tuple[list, list]:
    """(Wikipedia rows, estimate rows) for `name` on `tabs`: [label, url] and [label, url, ESTIMATE]."""
    held, wiki, est = _marks(), [], []
    for tab in tabs:
        mark = held["tabs"].get(tab, {}).get(name, {})
        wiki += [list(w) for w in mark.get("wiki", ()) if list(w) not in wiki]
        for fields, i in mark.get("est", ()):
            text, url = held["methods"][i]
            row = [f"{fields}: {text}", url, ESTIMATE]
            if row not in est:
                est.append(row)
    return wiki, est


def found(sources) -> list:
    """The sources proper: where a value was found."""
    return [s for s in sources or [] if len(s) < 3]


def estimated(sources) -> list:
    """The footnote rows: how a value was estimated."""
    return [s for s in sources or [] if len(s) > 2 and s[2] == ESTIMATE]


def same_record(url: str) -> str:
    """A URL reduced to the record it opens, so a mirror or a second spelling is not listed twice."""
    u = unquote(url or "").strip().lower()
    u = re.sub(r"^https?://(www\.)?", "", u)
    u = re.sub(r"^(simbad|vizier)\.[a-z.-]+/", r"\1/", u)
    return re.sub(r"(/abstract|/)$", "", u)


def add(existing: Optional[list], name: str, *tabs: str, own: Optional[str] = None) -> list:
    """`existing` [label, url] pairs, then the verified sources of `name` on `tabs`.

    Where both open the same record the verified label is kept, in the existing one's place: it says what the source
    was found to support.  An existing label that already says what its link is for ("Exists: SIMBAD ...") stays.  An object from the workbook whose panel does not link it yet gets the published copy last.

    `own` is the tab the row is on, and the published copy is named for it.  A caller that holds rows of more than
    one tab passes it: without it the tab is the first of `tabs` whose verified sources hold `name`, else the first
    of them, which is wrong for a row of another tab added since the verification.

    Then what the workbook marks: a value copied from Wikipedia (pink) lists the article and the source it cites, as
    sources like any other; a value that was inferred (orange) adds a row with a third item, ESTIMATE, which the panel
    draws under the sources as a footnote: which values, how each was estimated, and a link to what it rests on.
    """
    out = [list(s) for s in existing or []]
    at = {same_record(s[1]): i for i, s in enumerate(out) if s[1]}
    for tab in tabs:
        for label, url in _all().get(tab, {}).get(name, ()):
            key = same_record(url)
            if key not in at:
                at[key] = len(out)
                out.append([label, url])
            elif ": " in out[at[key]][0]:
                continue
            elif out[at[key]][0] in label or label.split(": ", 1)[-1].split(",")[0] in out[at[key]][0]:
                out[at[key]][0] = label
    wiki, estimates = marks(name, *tabs)
    out += [w for w in wiki if w not in out]
    from_workbook = [t for t in tabs if not t.startswith("builtin:")]
    if from_workbook and not any(s[1] == DATASET_URL or "docs.google.com" in (s[1] or "") for s in out):
        tab = own or next((t for t in from_workbook if name in _all().get(t, {})), from_workbook[0])
        out.append([f"Hybrasil dataset: {tab}", DATASET_URL])
    return [s for s in out if len(s) < 3] + [s for s in out if len(s) > 2] + [e for e in estimates if e not in out]
