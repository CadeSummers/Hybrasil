# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Galaxy:
    """One row of the 100 Nearest Galaxies tab: where a galaxy is, how it moves and what it is.

    Distances are in thousands of light years (kly) and measured from the Sun unless a field
    says otherwise. (x, y, z) is the heliocentric position on galactic axes: x toward the
    galactic centre, y toward l = 90 deg, z toward the north galactic pole. `velocity_gc_kms`
    is on the same axes but measured in the Milky Way's rest frame, so it is the galaxy's own
    motion with the Sun's taken out. A galaxy with no proper motion on file has none.

    A quantity only bounded ("< 0.3", "> 12") is None here and its bound is in
    `upper_limits` or `lower_limits`, keyed by the field's name.
    """
    name: str
    rank: Optional[int] = None                   # 1 = nearest; the tab runs past 100, to M31
    other_names: list[str] = field(default_factory=list)
    simbad_id: str = ""
    type: str = ""                               # SB, SA, Irr, dIrr, dSph, UFD, dE, cE, dTrans
    confidence: str = ""                         # "confirmed", "candidate: ...", "disputed: ..."
    parent: str = ""
    association: str = ""
    discovery_year: Optional[int] = None
    ra_deg: Optional[float] = None
    dec_deg: Optional[float] = None
    l_deg: Optional[float] = None
    b_deg: Optional[float] = None
    distance_kly: Optional[float] = None
    distance_err_minus_kly: Optional[float] = None
    distance_err_plus_kly: Optional[float] = None
    x_kly: Optional[float] = None
    y_kly: Optional[float] = None
    z_kly: Optional[float] = None
    distance_gc_kly: Optional[float] = None
    distance_parent_kly: Optional[float] = None
    radial_velocity_kms: Optional[float] = None
    redshift: Optional[float] = None
    radial_velocity_gsr_kms: Optional[float] = None
    pm_ra_mas_yr: Optional[float] = None
    pm_dec_mas_yr: Optional[float] = None
    pm_ra_err_mas_yr: Optional[float] = None
    pm_dec_err_mas_yr: Optional[float] = None
    speed_gc_kms: Optional[float] = None
    velocity_gc_kms: Optional[tuple[float, float, float]] = None
    pericentre_kly: Optional[float] = None
    apocentre_kly: Optional[float] = None
    eccentricity: Optional[float] = None
    half_light_radius_arcmin: Optional[float] = None
    half_light_radius_ly: Optional[float] = None
    diameter_ly: Optional[float] = None
    ellipticity: Optional[float] = None
    position_angle_deg: Optional[float] = None
    inclination_deg: Optional[float] = None
    apparent_mag: Optional[float] = None
    abs_mag: Optional[float] = None
    surface_brightness: Optional[float] = None
    stellar_mass_sun: Optional[float] = None
    dynamical_mass_sun: Optional[float] = None
    halo_mass_sun: Optional[float] = None
    velocity_dispersion_kms: Optional[float] = None
    rotation_kms: Optional[float] = None
    metallicity: Optional[float] = None
    hi_mass_sun: Optional[float] = None
    age_gyr: Optional[float] = None
    star_formation_history: str = ""
    black_hole_mass_sun: Optional[float] = None
    globular_clusters: Optional[int] = None
    tidal_features: str = ""
    notes: str = ""
    upper_limits: dict[str, float] = field(default_factory=dict)
    lower_limits: dict[str, float] = field(default_factory=dict)
    sources: dict[str, str] = field(default_factory=dict)   # the tab's own source columns, by header

    @property
    def confirmed(self) -> bool:
        return self.confidence.strip().lower().startswith("confirmed")

    @property
    def has_position(self) -> bool:
        return None not in (self.x_kly, self.y_kly, self.z_kly)

    @property
    def has_velocity(self) -> bool:
        return self.velocity_gc_kms is not None

    @property
    def blueshifted(self) -> Optional[bool]:
        """Approaching the Sun, receding from it, or None with no radial velocity on file."""
        return None if self.radial_velocity_kms is None else self.radial_velocity_kms < 0
