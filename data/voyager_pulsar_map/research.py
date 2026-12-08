# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The 14 pulsars of the Pioneer and Voyager pulsar map, as rows, and list.json.

    python data/voyager_pulsar_map/research.py

The map is the diagram on the Pioneer plaques (1972) and on the cover of the Voyager Golden
Record (1977): fourteen lines from the Sun, each to a pulsar, its period written along it in
binary in units of the hydrogen hyperfine period, and a fifteenth line to the Galaxy's centre.

Which pulsar each line is: W. R. Johnston, "Reading the Pioneer/Voyager Pulsar Map" (MAP_URL,
updated 30 Oct 2007, read 7 Dec 2026), who read the binary periods, the angles and the lengths
off the diagram on p. 58 of Murmurs of Earth (Sagan et al. 1978) and matched each to a
catalogued pulsar; his table 5 gives the names the map's designers used (Sagan, Salzman Sagan
and Drake 1972, Science 175, 881), which agree for all fourteen. The fourteen integers are
OEIS A350136 too (OEIS_URL). `MAP` is his tables 1 and 3, typed from the page.

Everything else on a row is the ATNF Pulsar Catalogue's, through the row builder the 100
Nearest Pulsars tab uses (`data/nearest_pulsars_and_magnetars/research.py`, `pulsar_row`), so
a pulsar on both tabs has the same numbers on both. Each identification is checked here: the
period the map encodes against ATNF's, and the line's angle against the pulsar's longitude.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NEAREST = HERE.parent / "nearest_pulsars_and_magnetars"
sys.path.insert(0, str(NEAREST))
import atnf  # noqa: E402


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


nearest = _module("nearest_pulsars_research", NEAREST / "research.py")

READ = "7 Dec 2026"
MAP_URL = "https://www.johnstonsarchive.net/astro/pulsarmap.html"
OEIS_URL = "https://oeis.org/A350136"
HYDROGEN_HZ = 1420405751.768            # the hyperfine transition of neutral hydrogen: the map's unit of time
GALACTIC_CENTRE_UNITS = 100             # the fifteenth line's length, in Johnston's units
# Line (clockwise from the line to the Galactic centre), ATNF name, the name in Sagan et al.
# 1972, the period in hydrogen units, the line's angle from the Galactic centre line (deg) and
# its length (the Galactic centre line = 100).  Lines 1 to 8 lie below the Galactic centre
# line (longitude 360 - angle), 9 to 14 above it.
MAP = (
    (1, "J1731-4744", "1727", 1178486506, 17, 27),
    (2, "J1456-6843", "1451", 374101871, 49, 2),
    (3, "J1243-6423", "1240", 551117432, 58, 56),
    (4, "J0835-4510", "0833", 126726823, 95, 15),
    (5, "J0953+0755", "0950", 359455043, 129, 1),
    (6, "J0826+2637", "0823", 753751947, 162, 2),
    (7, "J0534+2200", "0531", 47057538, 174, 18),
    (8, "J0528+2200", "0525", 5320116676, 177, 11),
    (9, "J0332+5434", "0328", 1014906390, 145, 7),
    (10, "J2219+4754", "2217", 764842161, 97, 10),
    (11, "J2018+2839", "2016", 792520205, 68, 3),
    (12, "J1935+1616", "1933", 509549854, 52, 40),
    (13, "J1932+1059", "1929", 321746104, 45, 1),
    (14, "J1645-0317", "1642", 550675372, 16, 4),
)
BELOW = range(1, 9)                     # the lines drawn clockwise of the Galactic centre line
OEIS = (550675372, 321746104, 509549854, 792520205, 764842161, 1014906390, 5320116676, 47057538, 753751947,
        359455043, 126726823, 551117432, 374101871, 1178486506)


def map_longitude(line: int, angle: float) -> float:
    """The galactic longitude a line is drawn at: the map is seen from the north galactic pole."""
    return (360.0 - angle) if line in BELOW else float(angle)


def turn(a: float, b: float) -> float:
    """The angle from longitude b to longitude a, in (-180, 180]."""
    return (a - b + 180.0) % 360.0 - 180.0


def rows():
    version, psrs = atnf.load()
    assert version == "2.9.0", version
    assert tuple(m[3] for m in reversed(MAP)) == OEIS, "the map's integers are not OEIS A350136"
    refs = nearest.references()
    by_name = {n: p for p in psrs for n in atnf.names(p)}
    on_nearest = {r["name"]: r["rank"] for r in nearest.load("list")["pulsars"]}
    out = []
    for line, name, sagan, units, angle, length in MAP:
        p = by_name[name]
        d = atnf.best_distance(p)
        period = units / HYDROGEN_HZ
        atnf_period = atnf.spin(p)[0]
        ppm = (period - atnf_period) / atnf_period * 1e6
        rank = on_nearest.get("PSR " + name)
        where = f"On the 100 Nearest Pulsars tab too, rank {rank}: the same ATNF entry, so the same numbers." \
            if rank else "Not on the 100 Nearest Pulsars tab: farther than its hundredth pulsar."
        checked = (f"Line {line} of the map. Identified by Johnston (2007) from the period written along the line "
                   f"and its direction; Sagan et al. 1972 name it {sagan}. Checked {READ}: the map's period is "
                   f"{ppm:+.3g} parts per million from ATNF 2.9.0's, which is at a later epoch. {where}")
        r = nearest.pulsar_row(refs, p, d, None, checked)
        lon = map_longitude(line, angle)
        r.update(map_line=line, sagan_name=sagan, map_units=units, map_period=nearest.sig(period, 10),
                 map_angle=angle, map_length=length, map_longitude=lon,
                 period_ppm=nearest.sig(ppm, 4), longitude_off=nearest.sig(turn(lon, r["l"]), 4) or 0.0,
                 nearest_rank=rank,
                 links=[["ATNF Pulsar Catalogue", nearest.ATNF_URL],
                        ["Reading the Pioneer/Voyager Pulsar Map (Johnston)", MAP_URL]])
        del r["rank"], r["owner_rank"]
        out.append(r)
    report = dict(atnf_version=version, rows=len(out), on_nearest=[r["name"] for r in out if r["nearest_rank"]],
                  measured=sum(1 for r in out if r["confidence"] == "measured"),
                  model=[r["name"] for r in out if r["confidence"] == "model"],
                  with_pm=sum(1 for r in out if r["pmra"] is not None),
                  pm_ecliptic=sum(1 for r in out if r["pm_ecliptic"]),
                  farthest=max(out, key=lambda r: r["ly"])["name"], farthest_ly=max(r["ly"] for r in out),
                  worst_period_ppm=max(abs(r["period_ppm"]) for r in out),
                  worst_longitude_deg=max(abs(r["longitude_off"]) for r in out))
    return out, report


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    r, report = rows()
    out = dict(read=READ, pulsars=r, report=report)
    (HERE / "list.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    for x in r:
        print(f"{x['map_line']:2d} {x['name']:16s} {x['other']:14s} {x['ly']:8.0f} ly {x['confidence']:8s} "
              f"l {x['l']:7.2f} map {x['map_longitude']:5.0f} ({x['longitude_off']:+6.1f}) period {x['period_ppm']:+9.3g} ppm")
    print(json.dumps(report, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
