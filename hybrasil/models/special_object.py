# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SpecialObject:
    """One row of the Special Objects tab: a spacecraft, a visitor, a boundary, a signal.

    Not a body of any system: a view draws the ones whose `views` name it, behind a switch in
    Even more features (`viz/special_objects.py`).  `numbers` and `texts` hold the row's cells
    under short keys (`data/special_objects_loader.py`: NUMBERS, TEXTS); a cell that is empty is
    absent.  `track` is the object's rows of the Special Object Trajectories tab, in time order:
    (JD TDB, x, y, z, event), in AU on the ecliptic of J2000, the Sun at the origin.
    """
    name: str
    kind: str
    depicted: str = ""
    views: tuple[str, ...] = ()
    numbers: dict = field(default_factory=dict)
    texts: dict = field(default_factory=dict)
    links: tuple = ()
    track: list = field(default_factory=list)

    def n(self, key: str) -> Optional[float]:
        return self.numbers.get(key)

    def t(self, key: str) -> str:
        return self.texts.get(key, "")
