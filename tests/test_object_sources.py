# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The papers behind each object (data/object_sources.py): the file is sound, and the panels carry it."""

import json
import re

import pytest

from hybrasil.data import object_sources as src
from hybrasil.data.builtin_systems import BUILTIN_NAMES, get_builtin_system
from hybrasil.data.catalog_loader import build_star_system, parse_workbook
from hybrasil.data.snapshot import load_snapshot_workbook


def outside(sources):
    return [s for s in sources or [] if s[1] and s[1] != src.DATASET_URL and "docs.google.com" not in s[1]]


@pytest.fixture(scope="module")
def catalog():
    return parse_workbook(load_snapshot_workbook())


class TestTheFile:
    data = json.loads(src.PATH.read_text(encoding="utf-8"))

    def test_every_entry_is_a_label_and_a_web_address(self):
        for tab, objects in self.data.items():
            for name, rows in objects.items():
                assert rows, f"{tab}: {name} has no source"
                for label, url in rows:
                    assert label.strip() and re.match(r"https?://\S+$", url), (tab, name, label, url)

    def test_the_tabs_the_code_asks_for_are_there(self):
        tabs = {src.SYSTEMS, src.MULTI, src.PLANETS, src.UNCONFIRMED, src.EXOMOONS, src.PLANETLESS, src.BRIGHTEST,
                src.SGR_A, src.GALAXIES, src.SPECIAL, *src.BURSTS, *src.BLACK_HOLES, *src.NEUTRON_STARS}
        assert tabs <= set(self.data)
        assert {f"builtin:{k}" for k in BUILTIN_NAMES} <= set(self.data)


class TestAdd:
    def test_the_workbook_stays_first_and_the_papers_follow(self):
        sheet = ["hybrasil (Google Sheets)", "https://docs.google.com/spreadsheets/d/x/edit"]
        out = src.add([sheet], "AU Mic b", src.PLANETS)
        assert out[0] == sheet
        assert any("Plavchan et al. 2020" in label for label, _ in out[1:])
        assert not any(url == src.DATASET_URL for _, url in out), "the sheet is linked once"

    def test_an_object_with_no_workbook_link_gets_the_published_copy(self):
        assert src.add([], "AU Mic b", src.PLANETS)[-1] == [f"Hybrasil dataset: {src.PLANETS}", src.DATASET_URL]

    def test_a_mirror_is_the_same_record(self):
        a = "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=Vega"
        assert src.same_record(a) == src.same_record("https://simbad.harvard.edu/simbad/sim-id?Ident=Vega")

    def test_an_unknown_object_changes_nothing_but_the_dataset_link(self):
        assert src.add(None, "no such thing", "builtin:solar") == []
        assert outside(src.add(None, "no such thing", src.PLANETS)) == []

    def test_the_input_is_not_changed(self):
        given = [["x", "https://example.org"]]
        src.add(given, "AU Mic b", src.PLANETS)
        assert given == [["x", "https://example.org"]]


class TestThePanels:
    @pytest.mark.parametrize("key", BUILTIN_NAMES)
    def test_every_featured_body_has_an_outside_source(self, key):
        assert [b.name for b in get_builtin_system(key).bodies if not outside(b.sources)] == []

    def test_nearly_every_catalog_body_has_one(self, catalog):
        """Not all: a row added to the sheet after the last verification has none until it is researched."""
        bodies = [b for h in catalog.hosts() for b in build_star_system(catalog, h).bodies]
        missing = [b.name for b in bodies if not outside(b.sources)]
        assert len(missing) <= 0.05 * len(bodies), missing

    def test_no_link_is_blank_when_the_sheet_is_not_reachable(self, catalog):
        for h in catalog.hosts()[:60]:
            for b in build_star_system(catalog, h).bodies:
                assert all(url for _, url in b.sources), b.name


def test_the_hardcoded_dois_are_the_papers_they_name():
    """Five opened another paper, or none, until the December 2026 verification."""
    links = {url for k in BUILTIN_NAMES for b in get_builtin_system(k).bodies for _, url in b.sources}
    for wrong in ("0004-6361:20011605", "201629201", "asna.200510539", "201833620", "S1063773715010041",
                  "titanfact", "tritonfact"):
        assert not any(wrong in u for u in links), wrong
