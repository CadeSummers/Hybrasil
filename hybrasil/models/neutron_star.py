# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class NeutronStar:
    """One row of a neutron star tab: 100 Nearest Pulsars, Magnetars or Voyager Pulsar Map.

    `tab` says which: "pulsar", "magnetar" or "map" (a pulsar tab row with a line of the map for a rank). `kind` is the pulsar tab's Class ("pulsar",
    "millisecond pulsar", "rotating radio transient") or the magnetar tab's Status ("Confirmed",
    "Magnetar-like pulsar", "Candidate", "Disputed candidate"). Distance is from the Sun in light
    years, and (x, y, z) the heliocentric position on galactic axes, as a black hole's is.

    What the distance is worth is two fields. `confidence` is the pulsar tab's: "measured" (a
    parallax, an association or HI absorption) or "model" (the dispersion measure through a model
    of the Galaxy's electrons; `dm_ymw16_kpc` and `dm_ne2001_kpc` are the two models' answers).
    `standing` is the magnetar tab's: "published", or "assumed" for a distance nothing measures,
    which has no rank and is drawn only behind a switch.

    The field, age and power are dipole proxies computed from the period and its derivative, not
    measurements. The proper motion is in the RA and Dec directions (mas/yr, the RA part times
    cos Dec); `velocity_kms` is the same motion at the row's distance on galactic axes, across the
    line of sight only and relative to the Sun. `links` is the Links cell, (label, address) pairs.
    """
    name: str
    tab: str
    kind: str = ""
    rank: Optional[int] = None
    other_name: str = ""
    confidence: str = ""
    standing: str = ""
    distance_ly: Optional[float] = None
    distance_kpc: Optional[float] = None
    distance_low_kpc: Optional[float] = None
    distance_high_kpc: Optional[float] = None
    basis: str = ""
    parallax_mas: Optional[float] = None
    dm_ymw16_kpc: Optional[float] = None
    dm_ne2001_kpc: Optional[float] = None
    l_deg: Optional[float] = None
    b_deg: Optional[float] = None
    ra_deg: Optional[float] = None
    dec_deg: Optional[float] = None
    x_ly: Optional[float] = None
    y_ly: Optional[float] = None
    z_ly: Optional[float] = None
    period_s: Optional[float] = None
    period_derivative: Optional[float] = None
    derivative_limit: str = ""
    field_gauss: Optional[float] = None
    age_yr: Optional[float] = None
    power_erg_s: Optional[float] = None
    binary: str = ""
    association: str = ""
    pm_ra_mas_yr: Optional[float] = None
    pm_dec_mas_yr: Optional[float] = None
    transverse_kms: Optional[float] = None
    velocity_kms: Optional[tuple[float, float, float]] = None
    pm_source: str = ""
    checked: str = ""
    notes: str = ""
    position_source: str = ""
    distance_source: str = ""
    timing_source: str = ""
    links: list[tuple[str, str]] = field(default_factory=list)
    # The Voyager Pulsar Map tab only: the line of the map, clockwise from the line to the Galactic
    # centre, and what the diagram shows for it (the period in hydrogen hyperfine periods, the
    # line's angle from the Galactic centre line and its length where that line is 100).
    map_line: Optional[int] = None
    map_name: str = ""
    map_units: Optional[int] = None
    map_period_s: Optional[float] = None
    map_angle_deg: Optional[float] = None
    map_longitude_deg: Optional[float] = None
    map_length: Optional[float] = None

    @property
    def assumed(self) -> bool:
        """A distance nothing measures: never ranked, never counted, drawn only behind its switch."""
        return self.standing.strip().lower() == "assumed"

    @property
    def model_distance(self) -> bool:
        return self.confidence.strip().lower() == "model"

    @property
    def candidate(self) -> bool:
        return self.tab == "magnetar" and "candidate" in self.kind.lower()

    @property
    def solid(self) -> bool:
        """Drawn filled: a measured or published distance to a star that is what its tab calls it."""
        return not (self.assumed or self.model_distance or self.candidate)
