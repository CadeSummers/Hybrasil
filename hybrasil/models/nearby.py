# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class NearbyStar:
    """One system of the Systems tab, as the Nearby Stellar Motion view draws it.

    Where it is and how it moves, both relative to the Sun and in galactic
    coordinates: (l, b) is its direction from the Sun, (motion_l, motion_b) the
    direction of its heliocentric velocity, `speed_kms` that velocity's size.
    A star with no radial velocity or proper motion on file has no motion.
    """
    name: str
    stellar_class: str = ""
    luminosity_class: str = ""
    distance_ly: Optional[float] = None
    l_deg: Optional[float] = None
    b_deg: Optional[float] = None
    speed_kms: Optional[float] = None
    motion_l_deg: Optional[float] = None
    motion_b_deg: Optional[float] = None
    radial_velocity_kms: Optional[float] = None
    total_pm_arcsec_yr: Optional[float] = None
    age_gyr: Optional[float] = None
    mass_sun: Optional[float] = None
    metallicity: Optional[float] = None
    luminosity_sun: Optional[float] = None
    nickname: str = ""
    partners: list[str] = field(default_factory=list)   # the system's other stars
    planets: list[str] = field(default_factory=list)
    n_planets: Optional[int] = None
    # The system's candidates on the Rejected candidates tab, as (name, the sheet's 'Rejected because').
    # `refuted` is a system left with nothing else: every planet it had on file was rejected, so there is
    # no system to open.  The view draws it ringed in red, behind the Known button's last step.
    rejected: list[tuple[str, str]] = field(default_factory=list)
    refuted: bool = False
    # Its candidates tiered `unlikely` on a planet tab, by name: kept as candidates, never drawn, and never
    # what makes a system refuted (the owner, 15 Dec 2026).  `undrawn` is a system with nothing else to
    # show: an ordinary star in the view, with no system to open.
    unlikely: list[str] = field(default_factory=list)
    undrawn: bool = False
    kinematics_source: str = ""
    is_sun: bool = False
    # A system of the Planetless 4+ Stars tab rather than the Systems tab: offered behind the view's
    # Planetless Systems button, off by default.  `system_id` is the id that opens it ("planetless:<host>").
    planetless: bool = False
    system_id: str = ""
    # An object of the Known within 100ly tab that no tab plots: unclassified, drawn in the view's purple
    # optional layer rather than as a star of its own.
    known: bool = False
    # Where it is on record, for the info panel's Sources (data/star_sources.py): its catalog identifiers, the
    # workbook's Existence verdict ('confirmed: SIMBAD, Gaia DR3' / 'unconfirmed: only cited in Gaia DR3 ...'),
    # its Kinematics refs, and the [label, url] links built from them.
    gaia_id: str = ""
    simbad_id: str = ""
    cns5_id: str = ""
    wds: str = ""
    existence: str = ""
    kinematics_refs: str = ""
    sources: list = field(default_factory=list)
    # A row of the 100 Brightest Stars tab (data/brightest_loader.py): how bright the point of light is
    # from Earth, how bright it truly is, and its place among the hundred on each count.
    apparent_mag: Optional[float] = None
    abs_mag: Optional[float] = None
    visual_luminosity_sun: Optional[float] = None
    point_luminosity_sun: Optional[float] = None    # every star of the point together; what rank_bolometric orders
    radius_sun: Optional[float] = None
    rank_apparent: Optional[int] = None
    rank_bolometric: Optional[int] = None
    rank_visual: Optional[int] = None
    constellation: str = ""
    designation: str = ""                # Bayer / Flamsteed
    distance_err_ly: Optional[float] = None
    distance_source: str = ""
    variable_type: str = ""
    v_range: str = ""
    extinction_av: Optional[float] = None
    n_stars: Optional[int] = None
    on_tabs: str = ""                    # "Systems: alf Tau; Known: alf Tau"

    @property
    def has_position(self) -> bool:
        return self.is_sun or None not in (self.distance_ly, self.l_deg, self.b_deg)

    @property
    def existence_unconfirmed(self) -> bool:
        """Only Gaia DR3 lists it: no SIMBAD entry, not in CNS5 (the Existence column says so)."""
        return self.existence.lower().startswith("unconfirmed")

    @property
    def has_motion(self) -> bool:
        return None not in (self.speed_kms, self.motion_l_deg, self.motion_b_deg)
