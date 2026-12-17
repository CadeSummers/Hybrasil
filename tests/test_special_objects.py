# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Special Objects tabs: what the snapshot holds against what the writer wrote.

The tabs are data for a viewer feature that does not exist yet (TODO.md, "Special objects"), so
there is no loader: the snapshot's cells are read as they are and compared with
data/special_objects/plan.json, and the rules a later loader will lean on are pinned here.
"""

import json
import math
from pathlib import Path

import pytest

from tests.corrections import corrected
from hybrasil.data import snapshot

PLAN = Path(__file__).resolve().parents[1] / "data" / "special_objects" / "plan.json"
OBJECTS, TRACKS = "Special Objects", "Special Object Trajectories"
VIEWS = {"Solar System", "Nearby Stellar Motion", "Brightest Stars in the Night Sky", "Alpha Centauri",
         "Proxima Centauri", "Nearest Pulsars and Magnetars", "Nearest Galaxies", "Nearest Bursts", "none"}


@pytest.fixture(scope="module")
def plans():
    return {p["tab"]: p for p in json.loads(PLAN.read_text(encoding="utf-8"))}


@pytest.fixture(scope="module")
def tabs():
    return snapshot.load_snapshot_workbook()["tabs"]


def _same(got, want):
    if got is None:
        got = ""
    if isinstance(got, (int, float)) and isinstance(want, (int, float)):
        return got == pytest.approx(want, rel=1e-9, abs=1e-12)
    return got == want


@pytest.mark.parametrize("tab", [OBJECTS, TRACKS])
def test_the_tabs_are_what_the_writer_wrote(tab, plans, tabs):
    plan, rows = corrected(plans[tab]), tabs[tab]
    assert list(rows[0]) == plan["headers"]
    assert len(rows) == len(plan["rows"]) + 1
    for got, want in zip(rows[1:], plan["rows"]):
        for h, x, y in zip(plan["headers"], got, want):
            assert _same(x, y), (want[0], h)


def test_every_object_says_where_it_belongs_and_what_it_rests_on(plans):
    plan = plans[OBJECTS]
    col = {h: i for i, h in enumerate(plan["headers"])}
    names = [r[0] for r in plan["rows"]]
    assert len(names) == 45 and len(set(names)) == 45
    for r in plan["rows"]:
        assert set(r[col["Views"]].split("; ")) <= VIEWS, r[0]
        assert r[col["Checked"]] and r[col["Links"]] and r[col["Kind"]] and r[col["Depicted as"]], r[0]
        assert all(": http" in line for line in r[col["Links"]].split("\n")), r[0]


def test_a_trajectory_row_belongs_to_an_object_and_runs_forward_in_time(plans):
    objects, tracks = plans[OBJECTS], plans[TRACKS]
    col = {h: i for i, h in enumerate(objects["headers"])}
    counts = {r[0]: r[col["Trajectory rows"]] for r in objects["rows"] if r[col["Trajectory rows"]] != ""}
    seen, last = {}, {}
    for sample, name, _date, jd, *_ in tracks["rows"]:
        seen[name] = seen.get(name, 0) + 1
        assert sample == f"{name} {seen[name]:04d}"
        assert jd > last.get(name, 0.0), sample
        last[name] = jd
    assert seen == counts
    assert len(seen) == 25 and "Mariner 10" not in seen
    drawn = {r[0] for r in objects["rows"] if r[col["Depicted as"]] == "trajectory"}
    assert drawn == set(seen)


def test_the_thinned_path_keeps_the_encounters(plans):
    """Voyager 2's four planets, and Parker's closest pass, are rows of their own."""
    tracks = plans[TRACKS]
    col = {h: i for i, h in enumerate(tracks["headers"])}
    events = {}
    for r in tracks["rows"]:
        if r[col["Event"]]:
            events.setdefault(r[1], []).append((r[col["Event"]], r))
    assert [e for e, _ in events["Voyager 2"]] == ["ephemeris begins", "Jupiter flyby", "Saturn flyby",
                                                  "Uranus flyby", "Neptune flyby", "ephemeris ends"]
    assert [r[col["Date (TDB)"]][:10] for e, r in events["Voyager 2"][1:5]] == [
        "1979-07-09", "1981-08-26", "1986-01-24", "1989-08-25"]
    closest = next(r for e, r in events["Parker Solar Probe"] if e == "closest to the Sun")
    x, y, z = (closest[col[f"{a} (AU, ecliptic J2000, Sun-centred)"]] for a in "XYZ")
    assert closest[col["Date (TDB)"]].startswith("2024-12-24")
    assert math.sqrt(x * x + y * y + z * z) == pytest.approx(0.0459, abs=2e-4)


def test_an_inferred_cell_holds_a_value(plans):
    for plan in plans.values():
        col = {h: i for i, h in enumerate(plan["headers"])}
        rows = {r[0]: r for r in plan["rows"]}
        for key, note in plan["inferred"].items():
            name, header = key.split("|", 1)
            assert rows[name][col[header]] != "", key
            assert note.startswith("INFERRED"), key


def test_the_wow_signal_has_no_measured_distance(plans):
    """Two rows, one a horn; the bounds are a proposal and say so."""
    plan = plans[OBJECTS]
    col = {h: i for i, h in enumerate(plan["headers"])}
    wow = [r for r in plan["rows"] if r[0].startswith("Wow! signal")]
    assert len(wow) == 2
    for r in wow:
        assert r[col["Distance (ly)"]] == ""
        assert 0 < r[col["Distance min (ly)"]] < r[col["Distance max (ly)"]]
        assert r[col["Distance basis"]].startswith("NOTHING MEASURES THIS DISTANCE")
        for h in ("Distance min (ly)", "Distance max (ly)"):
            assert plan["inferred"][f"{r[0]}|{h}"].startswith("INFERRED, WEAK")
