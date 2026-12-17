# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The two black hole tabs: 100 Nearest Black Holes and Nearest Black Hole Candidates.

One row is one black hole or candidate, ranked by distance from the Sun within its tab
(`data/nearest_black_holes/`). Neither tab has a `System / Host` column, so `catalog_loader`
takes neither for a star system; this module is their only reader. Both tabs are in light
years. Drawn by `viz/black_holes.py` (`docs/architecture/black-holes.md`).
"""
from __future__ import annotations

import sys
from typing import Optional

from ..models.black_hole import BlackHole
from .bursts_loader import parse_links
from .catalog_loader import Table, build_tables

CONFIRMED_TAB, CANDIDATE_TAB = "100 Nearest Black Holes", "Nearest Black Hole Candidates"
# tab key -> (tab, the name column, a second header that marks the tab)
TABS = {
    "confirmed": (CONFIRMED_TAB, "black hole", "owner's sheet rank"),
    "candidate": (CANDIDATE_TAB, "candidate", "owner's sheet rank"),
}

# Rows kept on the candidates tab as a record of a claim, with no rank and not drawn (17 Dec 2026):
# the orbit Gaia DR4 measured leaves no room for the object, or the paper gives only a ceiling on a mass.
NOT_DRAWN = ("Contradicted by Gaia DR4", "Upper limit only")


def black_hole_table(workbook: dict, tab: str) -> Optional[Table]:
    """A black hole tab, found by its headers as every tab is, or None when the workbook has none."""
    _, name, mark = TABS[tab]
    return next((t for t in build_tables(workbook) if t.has(name, mark, "mass class")), None)


def parse_black_holes(workbook: dict, tab: str) -> list[BlackHole]:
    """One black hole per row of the tab still claimed (not `NOT_DRAWN`), nearest first; empty with no such tab."""
    table = black_hole_table(workbook, tab)
    if table is None:
        return []
    name_col = TABS[tab][1]

    def whole(row, header):
        v = table.number(row, header)
        return None if v is None else int(v)
    out = []
    for row in table.rows:
        name = table.text(row, name_col)
        if not name or (table.text(row, "status") or "") in NOT_DRAWN:
            continue
        out.append(BlackHole(
            name=name, tab=tab, rank=whole(row, "distance rank"), status=table.text(row, "status"),
            mass_class=table.text(row, "mass class"), distance_ly=table.number(row, "distance (ly)"),
            distance_pc=table.number(row, "distance (pc)"), mass_msun=table.number(row, "mass (msun)"),
            mass_detail=table.text(row, "mass detail or limit"), system=table.text(row, "system type"),
            method=table.text(row, "identification method"), companion=table.text(row, "companion"),
            period_days=table.number(row, "orbital period (days)"),
            l_deg=table.number(row, "galactic longitude l (deg)"), b_deg=table.number(row, "galactic latitude b (deg)"),
            ra_deg=table.number(row, "ra (deg, icrs)"), dec_deg=table.number(row, "dec (deg, icrs)"),
            x_ly=table.number(row, "x (ly, toward galactic centre)"), y_ly=table.number(row, "y (ly, toward l = 90)"),
            z_ly=table.number(row, "z (ly, toward north galactic pole)"), basis=table.text(row, "distance basis"),
            notes=table.text(row, "notes"), position_source=table.text(row, "position source"),
            source=table.text(row, "source"), checked=table.text(row, "checked"),
            sheet_rank=whole(row, "owner's sheet rank"), links=parse_links(table.text(row, "links"))))
    out.sort(key=lambda h: (h.rank is None, h.rank or 0, h.distance_ly or 0.0))
    return out


def load_black_holes(workbook: Optional[dict] = None) -> dict[str, list[BlackHole]]:
    """{"confirmed": [...], "candidate": [...]} from the given workbook, else the live sheet, else the snapshot."""
    return load_black_holes_sourced(workbook)[0]


def load_black_holes_sourced(workbook: Optional[dict] = None) -> tuple[dict[str, list[BlackHole]], str]:
    """(black holes by tab, where they came from), the source worded as the star tabs word theirs."""
    from .snapshot import snapshot_only
    source = "sheet"
    if workbook is None and not snapshot_only():
        try:
            from .google_sheets import get_workbook
            workbook = get_workbook()
        except Exception as e:                       # no credential, no network, no cache
            print(f"{CONFIRMED_TAB}: live sheet unavailable ({e.__class__.__name__}); using the committed snapshot.",
                  file=sys.stderr)
    if workbook is None:
        from .snapshot import load_snapshot_workbook
        workbook = load_snapshot_workbook()
        source = "snapshot"
    title = workbook.get("title", "")
    return {tab: parse_black_holes(workbook, tab) for tab in TABS}, f"{source} {title}".strip()
