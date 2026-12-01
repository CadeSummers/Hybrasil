# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The 100 Nearest Galaxies tab, as galaxies with a place, a motion and a nature.

One row is one galaxy, ranked by its distance from the Sun (`data/nearest_galaxies/`). The tab
has no `System / Host` column, so `catalog_loader` matches none of its signatures and never
takes a galaxy for a star system; this module is its only reader. Nothing draws it yet
(`TODO.md`, "Galaxies").
"""
from __future__ import annotations

import sys
from typing import Optional

from ..models.galaxy import Galaxy
from .catalog_loader import Table, build_tables, cell_number, cell_text

TAB = "100 Nearest Galaxies"
GALAXIES_SIGNATURE = ("galaxy", "distance rank")

_NUMBERS = {
    "ra_deg": "ra (deg, icrs)", "dec_deg": "dec (deg, icrs)", "l_deg": "galactic longitude l (deg)",
    "b_deg": "galactic latitude b (deg)", "distance_kly": "distance (kly)",
    "distance_err_minus_kly": "distance uncertainty - (kly)", "distance_err_plus_kly": "distance uncertainty + (kly)",
    "x_kly": "x (kly, toward galactic centre)", "y_kly": "y (kly, toward l = 90)",
    "z_kly": "z (kly, toward north galactic pole)", "distance_gc_kly": "distance from galactic centre (kly)",
    "distance_parent_kly": "distance from parent (kly)", "radial_velocity_kms": "radial velocity (km/s)",
    "redshift": "redshift z", "radial_velocity_gsr_kms": "radial velocity, galactic rest frame (km/s)",
    "pm_ra_mas_yr": "proper motion in ra, μα·cos δ (mas/yr)", "pm_dec_mas_yr": "proper motion in dec, μδ (mas/yr)",
    "pm_ra_err_mas_yr": "proper motion in ra uncertainty (mas/yr)",
    "pm_dec_err_mas_yr": "proper motion in dec uncertainty (mas/yr)",
    "speed_gc_kms": "galactocentric speed (km/s)", "pericentre_kly": "orbit pericentre (kly)",
    "apocentre_kly": "orbit apocentre (kly)", "eccentricity": "orbital eccentricity",
    "half_light_radius_arcmin": "half-light radius (arcmin)", "half_light_radius_ly": "half-light radius (ly)",
    "diameter_ly": "diameter (ly)", "ellipticity": "ellipticity", "position_angle_deg": "position angle (deg)",
    "inclination_deg": "inclination (deg)", "apparent_mag": "apparent magnitude (v)",
    "abs_mag": "absolute magnitude (m_v)", "surface_brightness": "surface brightness (mag/arcsec²)",
    "stellar_mass_sun": "stellar mass (m-sun)", "dynamical_mass_sun": "dynamical mass (m-sun)",
    "halo_mass_sun": "halo mass (m-sun)", "velocity_dispersion_kms": "velocity dispersion (km/s)",
    "rotation_kms": "rotation velocity (km/s)", "metallicity": "metallicity [fe/h]",
    "hi_mass_sun": "hi gas mass (m-sun)", "age_gyr": "age (gyr)",
    "black_hole_mass_sun": "central black hole mass (m-sun)",
}
_INTS = {"rank": "distance rank", "discovery_year": "discovery year", "globular_clusters": "globular clusters"}
_TEXT = {
    "simbad_id": "simbad main_id", "type": "type", "confidence": "classification confidence",
    "parent": "parent galaxy", "association": "group / association",
    "star_formation_history": "star formation history", "tidal_features": "tidal features", "notes": "notes",
}
_VELOCITY = ("galactocentric velocity vx (km/s)", "galactocentric velocity vy (km/s)",
             "galactocentric velocity vz (km/s)")
_SOURCES = ("distance source", "distance method", "kinematics source", "diameter definition", "galaxy data source")


def _bound(value, sign: str = "<") -> Optional[float]:
    """The number in a limit cell, "< 0.3" -> 0.3 (or "> 12" -> 12 for `sign` ">"), else None."""
    s = cell_text(value)
    return cell_number(s[1:]) if s.startswith(sign) else None


def galaxies_table(workbook: dict) -> Optional[Table]:
    """The tab, found by its headers as every tab is, or None when the workbook has none."""
    return next((t for t in build_tables(workbook) if t.has(*GALAXIES_SIGNATURE)), None)


def parse_galaxies(workbook: dict) -> list[Galaxy]:
    """One galaxy per row, nearest first (a row with no rank last); an empty list with no such tab."""
    table = galaxies_table(workbook)
    if table is None:
        return []
    out = []
    for row in table.rows:
        name = table.text(row, "galaxy")
        if not name:
            continue
        kw, upper, lower = {}, {}, {}
        for f, h in _NUMBERS.items():
            cell = table.value(row, h)
            hi, lo = _bound(cell), _bound(cell, ">")
            kw[f] = table.number(row, h) if hi is None and lo is None else None
            if hi is not None:
                upper[f] = hi
            if lo is not None:
                lower[f] = lo
        for f, h in _INTS.items():
            n = table.number(row, h)
            kw[f] = int(n) if n is not None else None
        kw.update({f: table.text(row, h) for f, h in _TEXT.items()})
        v = [table.number(row, h) for h in _VELOCITY]
        out.append(Galaxy(
            name=name, velocity_gc_kms=tuple(v) if None not in v else None, upper_limits=upper, lower_limits=lower,
            other_names=[n.strip() for n in table.text(row, "other names").split(";") if n.strip()],
            sources={h: table.text(row, h) for h in _SOURCES if table.text(row, h)}, **kw))
    out.sort(key=lambda g: (g.rank is None, g.rank or 0, g.distance_kly or 0.0))
    return out


def load_galaxies(workbook: Optional[dict] = None) -> list[Galaxy]:
    """The given workbook's tab, else the live sheet's, else the committed snapshot's."""
    return load_galaxies_sourced(workbook)[0]


def load_galaxies_sourced(workbook: Optional[dict] = None) -> tuple[list[Galaxy], str]:
    """(galaxies, where they came from), the source worded as the star tabs word theirs."""
    from .snapshot import snapshot_only
    source = "sheet"
    if workbook is None and not snapshot_only():
        try:
            from .google_sheets import get_workbook
            workbook = get_workbook()
        except Exception as e:                       # no credential, no network, no cache
            print(f"{TAB}: live sheet unavailable ({e.__class__.__name__}); using the committed snapshot.",
                  file=sys.stderr)
    if workbook is None:
        from .snapshot import load_snapshot_workbook
        workbook = load_snapshot_workbook()
        source = "snapshot"
    title = workbook.get("title", "")
    return parse_galaxies(workbook), f"{source} {title}".strip()
