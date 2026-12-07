# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Special Objects tab and its trajectories (`data/special_objects/`).

One row is one notable object; the Special Object Trajectories tab holds a row per object per
date for the 25 that have a path.  Neither tab has a `System / Host` column, so `catalog_loader`
takes neither for a star system; this module is their only reader.  Drawn by
`viz/special_objects.py` in the views each row's `Views` cell names.
"""
from __future__ import annotations

import sys
from typing import Optional

from ..models.special_object import SpecialObject
from .bursts_loader import parse_links
from .catalog_loader import Table, build_tables

OBJECT_TAB, TRACK_TAB = "Special Objects", "Special Object Trajectories"

# short key -> header, as `SpecialObject.numbers` and `.texts` are keyed
NUMBERS = {
    "e": "eccentricity", "q": "perihelion distance (au)", "inc": "inclination (deg)",
    "node": "ascending node (deg)", "argp": "argument of perihelion (deg)", "tp": "perihelion time (jd tdb)",
    "a": "semi-major axis (au)", "ad": "aphelion distance (au)", "period_yr": "period (yr)",
    "vinf": "speed at infinity (km/s)",
    "in_ra": "arrival ra (deg, icrs)", "in_dec": "arrival dec (deg, icrs)",
    "in_l": "arrival galactic longitude l (deg)", "in_b": "arrival galactic latitude b (deg)",
    "out_ra": "departure ra (deg, icrs)", "out_dec": "departure dec (deg, icrs)",
    "out_l": "departure galactic longitude l (deg)", "out_b": "departure galactic latitude b (deg)",
    "l": "galactic longitude l (deg)", "b": "galactic latitude b (deg)",
    "ra": "ra (deg, icrs)", "dec": "dec (deg, icrs)", "dir_unc": "direction uncertainty (arcmin)",
    "dmin_ly": "distance min (ly)", "dmax_ly": "distance max (ly)", "dist_ly": "distance (ly)",
    "front_ly": "light front distance (ly)", "radius_au": "radius (au)", "radius_low_au": "radius low (au)",
    "radius_high_au": "radius high (au)", "radius_ly": "radius (ly)", "now_au": "distance from sun (au)",
    "now_kms": "speed (km/s)", "peri_au": "closest to the sun (au)", "peri_kms": "speed at closest (km/s)",
    "enc_ly": "encounter distance (ly)", "enc_kyr": "encounter time (kyr from now)",
}
TEXTS = {
    "other": "other name", "status": "status", "start": "start date", "start_event": "start event",
    "end": "end date", "end_event": "end event", "dist_basis": "distance basis", "as_of": "as of",
    "peri_date": "closest to the sun date", "enc_star": "nearest stellar encounter",
    "events": "flybys and events", "checked": "checked", "notes": "notes",
}


def _table(workbook: dict, *marks: str) -> Optional[Table]:
    return next((t for t in build_tables(workbook) if t.has(*marks)), None)


def parse_special_objects(workbook: dict) -> list[SpecialObject]:
    """Every row of the Special Objects tab, in the tab's order, each with its trajectory; [] with no tab."""
    table = _table(workbook, "object", "depicted as", "views")
    if table is None:
        return []
    out = []
    for row in table.rows:
        name = table.text(row, "object")
        if not name:
            continue
        numbers = {k: v for k, h in NUMBERS.items() if table.has(h) and (v := table.number(row, h)) is not None}
        texts = {k: v for k, h in TEXTS.items() if table.has(h) and (v := table.text(row, h))}
        views = tuple(v.strip() for v in table.text(row, "views").split(";") if v.strip() and v.strip() != "none")
        out.append(SpecialObject(
            name=name, kind=table.text(row, "kind"), depicted=table.text(row, "depicted as"), views=views,
            numbers=numbers, texts=texts, links=tuple(parse_links(table.text(row, "links")))))
    tracks = _table(workbook, "sample", "object", "jd (tdb)")
    if tracks is not None:
        by_name = {o.name: o for o in out}
        xyz = [h for h in tracks.headers if h[:2] in ("x ", "y ", "z ")]
        for row in tracks.rows:
            o = by_name.get(tracks.text(row, "object"))
            jd = tracks.number(row, "jd (tdb)")
            if o is None or jd is None or len(xyz) != 3:
                continue
            o.track.append((jd, *(tracks.number(row, h) for h in xyz), tracks.text(row, "event")))
        for o in out:
            o.track.sort(key=lambda s: s[0])
    return out


_CACHE: dict = {}


def load_special_objects(workbook: Optional[dict] = None) -> list[SpecialObject]:
    """The special objects from the given workbook, else the live sheet, else the snapshot.

    Read once a process when no workbook is given: every figure asks, and the tabs are 8,000 rows.
    """
    if workbook is not None:
        return parse_special_objects(workbook)
    if "rows" in _CACHE:
        return _CACHE["rows"]
    from .snapshot import load_snapshot_workbook, snapshot_only
    if not snapshot_only():
        try:
            from .google_sheets import get_workbook
            workbook = get_workbook()
        except Exception as e:                       # no credential, no network, no cache
            print(f"{OBJECT_TAB}: live sheet unavailable ({e.__class__.__name__}); using the committed snapshot.",
                  file=sys.stderr)
    rows = parse_special_objects(workbook) if workbook is not None else []
    if not rows:                                     # a cached workbook from before the tabs existed
        rows = parse_special_objects(load_snapshot_workbook())
    _CACHE["rows"] = rows
    return rows
