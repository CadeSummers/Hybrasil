# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BlackHole:
    """One row of a black hole tab: 100 Nearest Black Holes or Nearest Black Hole Candidates.

    `tab` says which: "confirmed" or "candidate". Distance is from the Sun in light years, the
    tabs' own unit, and (x, y, z) is the heliocentric position on galactic axes, as a galaxy's
    is. `status` is the tab's Status cell ("Confirmed", "Survey candidate", "Likely spurious",
    ...) and `mass_class` its Mass class ("Stellar mass", "Intermediate mass", "Supermassive").
    `mass_msun` is None where the tab gives no single figure; `mass_detail` is the cell that
    says what it does give. `checked` is what the check of the owner's sheet found for the row
    (`data/nearest_black_holes/validation.md`); `links` is its Links cell, (label, address)
    pairs a reader can open.
    """
    name: str
    tab: str
    rank: Optional[int] = None
    status: str = ""
    mass_class: str = ""
    distance_ly: Optional[float] = None
    distance_pc: Optional[float] = None
    mass_msun: Optional[float] = None
    mass_detail: str = ""
    system: str = ""
    method: str = ""
    companion: str = ""
    period_days: Optional[float] = None
    l_deg: Optional[float] = None
    b_deg: Optional[float] = None
    ra_deg: Optional[float] = None
    dec_deg: Optional[float] = None
    x_ly: Optional[float] = None
    y_ly: Optional[float] = None
    z_ly: Optional[float] = None
    basis: str = ""
    notes: str = ""
    position_source: str = ""
    source: str = ""
    checked: str = ""
    sheet_rank: Optional[int] = None
    links: list[tuple[str, str]] = field(default_factory=list)

    @property
    def confirmed(self) -> bool:
        """On the confirmed tab and called confirmed there: drawn filled. Anything else is hollow."""
        return self.tab == "confirmed" and self.status.strip().lower().startswith("confirmed")
