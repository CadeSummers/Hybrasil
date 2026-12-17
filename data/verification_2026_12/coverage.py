# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""List every clickable object whose info panel has no source outside the workbook.

    HYBRASIL_DATA_SOURCE=snapshot python data/verification_2026_12/coverage.py
"""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hybrasil.data.object_sources import DATASET_URL  # noqa: E402
from hybrasil.mechanics.solvent_bands import DEFAULT_CHOICE  # noqa: E402
from hybrasil.views import FEATURED_VIEWS, LISTED_VIEWS  # noqa: E402
from hybrasil.web.app import SystemLibrary  # noqa: E402


def outside(sources) -> list:
    return [s for s in sources or [] if s[1] and s[1] != DATASET_URL and "docs.google.com" not in s[1]]


def main():
    lib = SystemLibrary(DEFAULT_CHOICE)
    total, without, dead = collections.Counter(), collections.defaultdict(list), collections.Counter()
    longest = (0, "")
    for e in lib.index():
        sid = e["id"]
        if sid in FEATURED_VIEWS or sid in LISTED_VIEWS:
            objects = [(n, i.get("sources"), "view") for n, i in lib.scene(sid)["body_info"].items()]
            group = sid
        else:
            objects = [(b.name, b.sources, b.body_type) for b in lib._build_system(sid)[0].bodies]
            group = sid.split(":")[0] if ":" in sid else "featured"
        for name, sources, kind in objects:
            total[group, kind] += 1
            longest = max(longest, (len(sources or []), f"{sid}/{name}"))
            dead[group] += sum(not s[1] for s in sources or [])
            if not outside(sources):
                without[group, kind].append(f"{sid}/{name}")
    for k, n in sorted(total.items()):
        print(f"{k[0]:22} {k[1]:11} {n:5} objects, {len(without[k]):4} without an outside source", without[k][:6] or "")
    print("links with no address:", dict(+dead), " longest list:", longest)


if __name__ == "__main__":
    main()
