# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The three burst tabs: 100 Nearest FRBs, 100 Nearest GRBs and Magnetar Giant Flares.

One row is one source or event, ranked by distance from the Sun (`data/bursts/`). None of the
tabs has a `System / Host` column, so `catalog_loader` takes none of them for a star system;
this module is their only reader. The FRB and GRB tabs are in million light years, the flares
tab in thousands; a `Burst` is always in Mly. Drawn by `viz/bursts.py`
(`docs/architecture/bursts.md`).
"""
from __future__ import annotations

import re
import sys
from typing import Optional

from ..models.burst import Burst
from .catalog_loader import Table, build_tables

FRB_TAB, GRB_TAB, FLARE_TAB = "100 Nearest FRBs", "100 Nearest GRBs", "Magnetar Giant Flares"
# kind -> (tab, the name column, a second header that marks the tab, Mly per tab unit)
TABS = {
    "frb": (FRB_TAB, "frb source", "dispersion measure (pc/cm3)", 1.0),
    "grb": (GRB_TAB, "grb event", "duration t90 (s)", 1.0),
    "flare": (FLARE_TAB, "flare event", "magnetar", 0.001),
}
_UNIT = {1.0: "mly", 0.001: "kly"}
_MEASURES = {
    "frb": ("dispersion measure (pc/cm3)", "first detected", "found by", "discovery burst fluence (jy ms)",
            "fluence note", "discovery burst width (ms)", "width kind", "observing frequency (mhz)"),
    "grb": ("time (utc)", "duration t90 (s)", "fluence (erg/cm2)", "found by", "supernova / kilonova",
            "redshift implied by distance"),
    "flare": ("magnetar",),
}
_NUMERIC = {"dispersion measure (pc/cm3)", "duration t90 (s)", "fluence (erg/cm2)", "redshift implied by distance",
            "discovery burst fluence (jy ms)", "discovery burst width (ms)", "observing frequency (mhz)"}
_SOURCES = ("position source", "class source", "dispersion measure source", "t90 source", "found-by source",
            "supernova / kilonova source", "distance source", "event source", "discovery burst source",
            "redshift source")
# One line of a Links cell: "label: address". Only a web address is taken, since the viewer
# makes it a link.
_LINK = re.compile(r"^(.*?): (https?://\S+)$")


def parse_links(cell: str) -> list[tuple[str, str]]:
    """A Links cell as (label, address) pairs, a line that is not one of them left out."""
    out = []
    for line in (cell or "").splitlines():
        m = _LINK.match(line.strip())
        if m:
            out.append((m.group(1).strip(), m.group(2)))
    return out


def burst_table(workbook: dict, kind: str) -> Optional[Table]:
    """A burst tab, found by its headers as every tab is, or None when the workbook has none."""
    _, name, mark, _ = TABS[kind]
    return next((t for t in build_tables(workbook) if t.has(name, mark)), None)


def parse_bursts(workbook: dict, kind: str) -> list[Burst]:
    """One burst per row of the kind's tab, nearest first; an empty list with no such tab."""
    table = burst_table(workbook, kind)
    if table is None:
        return []
    _, name_col, _, scale = TABS[kind]
    u = _UNIT[scale]

    def length(row, header):
        v = table.number(row, header) if table.has(header) else None
        return None if v is None else v * scale

    def text(row, header):
        return table.text(row, header) if table.has(header) else ""

    def number(row, header):
        return table.number(row, header) if table.has(header) else None
    out = []
    for row in table.rows:
        name = table.text(row, name_col)
        if not name:
            continue
        rank = number(row, "distance rank")
        measures = {}
        for h in _MEASURES[kind]:
            v = number(row, h) if h in _NUMERIC else text(row, h)
            if v not in ("", None):
                measures[h] = v
        out.append(Burst(
            name=name, kind=kind, rank=int(rank) if rank is not None else None, cls=text(row, "class"),
            confidence=text(row, "distance confidence") or text(row, "confidence"),
            distance_mly=length(row, f"distance ({u})"), distance_low_mly=length(row, f"distance low ({u})"),
            distance_high_mly=length(row, f"distance high ({u})"), redshift=number(row, "redshift z"),
            # In Myr on the FRB and GRB tabs, in kyr on the flares tab: a Burst's is always Myr.
            lookback_myr=(number(row, "light-travel time (myr)") if table.has("light-travel time (myr)")
                          else None if number(row, "light-travel time (kyr)") is None
                          else number(row, "light-travel time (kyr)") / 1000.0),
            l_deg=number(row, "galactic longitude l (deg)"), b_deg=number(row, "galactic latitude b (deg)"),
            ra_deg=number(row, "ra (deg, icrs)"), dec_deg=number(row, "dec (deg, icrs)"),
            x_mly=length(row, f"x ({u}, toward galactic centre)"), y_mly=length(row, f"y ({u}, toward l = 90)"),
            z_mly=length(row, f"z ({u}, toward north galactic pole)"), basis=text(row, "distance basis"),
            host=text(row, "host galaxy"), date=text(row, "date") or text(row, "first detected"),
            notes=text(row, "notes"), measures=measures,
            sources={h: text(row, h) for h in _SOURCES if text(row, h)},
            links=parse_links(text(row, "links"))))
    out.sort(key=lambda b: (b.rank is None, b.rank or 0, b.distance_mly or 0.0))
    return out


def load_bursts(workbook: Optional[dict] = None) -> dict[str, list[Burst]]:
    """{"frb": [...], "grb": [...], "flare": [...]} from the given workbook, else the live sheet, else the snapshot."""
    return load_bursts_sourced(workbook)[0]


def load_bursts_sourced(workbook: Optional[dict] = None) -> tuple[dict[str, list[Burst]], str]:
    """(bursts by kind, where they came from), the source worded as the star tabs word theirs."""
    from .snapshot import snapshot_only
    source = "sheet"
    if workbook is None and not snapshot_only():
        try:
            from .google_sheets import get_workbook
            workbook = get_workbook()
        except Exception as e:                       # no credential, no network, no cache
            print(f"{FRB_TAB}: live sheet unavailable ({e.__class__.__name__}); using the committed snapshot.",
                  file=sys.stderr)
    if workbook is None:
        from .snapshot import load_snapshot_workbook
        workbook = load_snapshot_workbook()
        source = "snapshot"
    title = workbook.get("title", "")
    return {kind: parse_bursts(workbook, kind) for kind in TABS}, f"{source} {title}".strip()
