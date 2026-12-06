# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The two neutron star tabs: 100 Nearest Pulsars and Magnetars.

One row is one pulsar or magnetar (`data/nearest_pulsars_and_magnetars/`). The pulsar tab is
ranked by distance from the Sun; a magnetar with an assumed distance has no rank. Neither tab
has a `System / Host` column, so `catalog_loader` takes neither for a star system; this module
is their only reader. Drawn by `viz/pulsars.py` (`docs/architecture/pulsars.md`).
"""
from __future__ import annotations

import sys
from typing import Optional

from ..models.neutron_star import NeutronStar
from .bursts_loader import parse_links
from .catalog_loader import Table, build_tables

PULSAR_TAB, MAGNETAR_TAB = "100 Nearest Pulsars", "Magnetars"
# tab key -> (tab, the name column, the column that says what kind of star, a header that marks the tab)
TABS = {
    "pulsar": (PULSAR_TAB, "pulsar", "class", "distance confidence"),
    "magnetar": (MAGNETAR_TAB, "magnetar", "status", "derivative limit"),
}
VELOCITY = ("sky-plane velocity x (km/s, toward galactic centre)", "sky-plane velocity y (km/s, toward l = 90)",
            "sky-plane velocity z (km/s, toward north galactic pole)")


def neutron_star_table(workbook: dict, tab: str) -> Optional[Table]:
    """A neutron star tab, found by its headers as every tab is, or None when the workbook has none."""
    _, name, kind, mark = TABS[tab]
    return next((t for t in build_tables(workbook) if t.has(name, kind, mark, "period (s)")), None)


def parse_neutron_stars(workbook: dict, tab: str) -> list[NeutronStar]:
    """One neutron star per row of the tab, nearest first, the unranked after; an empty list with no such tab."""
    table = neutron_star_table(workbook, tab)
    if table is None:
        return []
    _, name_col, kind_col, _ = TABS[tab]

    def number(row, header):
        return table.number(row, header) if table.has(header) else None

    def text(row, header):
        return table.text(row, header) if table.has(header) else ""
    out = []
    for row in table.rows:
        name = table.text(row, name_col)
        if not name:
            continue
        rank = number(row, "distance rank")
        v = tuple(number(row, h) for h in VELOCITY)
        out.append(NeutronStar(
            name=name, tab=tab, kind=table.text(row, kind_col), rank=None if rank is None else int(rank),
            other_name=text(row, "other name"), confidence=text(row, "distance confidence"),
            standing=text(row, "distance standing"), distance_ly=number(row, "distance (ly)"),
            distance_kpc=number(row, "distance (kpc)"), distance_low_kpc=number(row, "distance low (kpc)"),
            distance_high_kpc=number(row, "distance high (kpc)"), basis=text(row, "distance basis"),
            parallax_mas=number(row, "parallax (mas)"), dm_ymw16_kpc=number(row, "dm distance, ymw16 (kpc)"),
            dm_ne2001_kpc=number(row, "dm distance, ne2001 (kpc)"),
            l_deg=number(row, "galactic longitude l (deg)"), b_deg=number(row, "galactic latitude b (deg)"),
            ra_deg=number(row, "ra (deg, icrs)"), dec_deg=number(row, "dec (deg, icrs)"),
            x_ly=number(row, "x (ly, toward galactic centre)"), y_ly=number(row, "y (ly, toward l = 90)"),
            z_ly=number(row, "z (ly, toward north galactic pole)"), period_s=number(row, "period (s)"),
            period_derivative=number(row, "period derivative (s/s)"), derivative_limit=text(row, "derivative limit"),
            field_gauss=number(row, "surface dipole field (g)"), age_yr=number(row, "characteristic age (yr)"),
            power_erg_s=number(row, "spin-down power (erg/s)"), binary=text(row, "binary"),
            association=text(row, "associations") or text(row, "association"),
            pm_ra_mas_yr=number(row, "proper motion ra (mas/yr)"), pm_dec_mas_yr=number(row, "proper motion dec (mas/yr)"),
            transverse_kms=number(row, "transverse speed (km/s)"), velocity_kms=None if None in v else v,
            pm_source=text(row, "proper motion source"), checked=text(row, "checked"), notes=text(row, "notes"),
            position_source=text(row, "position source"), distance_source=text(row, "distance source"),
            timing_source=text(row, "timing source"), links=parse_links(text(row, "links"))))
    out.sort(key=lambda s: (s.rank is None, s.rank or 0, s.distance_ly is None, s.distance_ly or 0.0, s.name))
    return out


def load_neutron_stars(workbook: Optional[dict] = None) -> dict[str, list[NeutronStar]]:
    """{"pulsar": [...], "magnetar": [...]} from the given workbook, else the live sheet, else the snapshot."""
    return load_neutron_stars_sourced(workbook)[0]


def load_neutron_stars_sourced(workbook: Optional[dict] = None) -> tuple[dict[str, list[NeutronStar]], str]:
    """(neutron stars by tab, where they came from), the source worded as the star tabs word theirs."""
    from .snapshot import snapshot_only
    source = "sheet"
    if workbook is None and not snapshot_only():
        try:
            from .google_sheets import get_workbook
            workbook = get_workbook()
        except Exception as e:                       # no credential, no network, no cache
            print(f"{PULSAR_TAB}: live sheet unavailable ({e.__class__.__name__}); using the committed snapshot.",
                  file=sys.stderr)
    if workbook is None:
        from .snapshot import load_snapshot_workbook
        workbook = load_snapshot_workbook()
        source = "snapshot"
    title = workbook.get("title", "")
    return {tab: parse_neutron_stars(workbook, tab) for tab in TABS}, f"{source} {title}".strip()
