# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Research log tab names every tab of the workbook.

The tab is kept by hand (docs/hybrasil-instructions.md, checklist step 3a),
so the one thing that can be checked is that no tab was added without a row.
"""
import re

import openpyxl
import pytest

from hybrasil.data.snapshot import latest_snapshot

TAB = "Research log"
DATE = re.compile(r"^(\d{4}-\d{2}-\d{2}|on or before \d{4}-\d{2}-\d{2}|n/a)$")


def _plain(title: str) -> str:
    # Google's xlsx export drops characters a sheet title may not hold in
    # Excel: the live tab "Sgr A* S-stars" is "Sgr A S-stars" in the file.
    return re.sub(r"[*?:/\\\[\]]", "", title)


@pytest.fixture(scope="module")
def workbook():
    wb = openpyxl.load_workbook(latest_snapshot(), data_only=True, read_only=True)
    yield wb
    wb.close()


@pytest.fixture(scope="module")
def rows(workbook):
    grid = [r for r in workbook[TAB].iter_rows(values_only=True) if r and r[0]]
    return grid[0], grid[1:]


def test_every_tab_has_a_row(workbook, rows):
    logged = {_plain(r[0]) for r in rows[1]}
    assert set(workbook.sheetnames) - logged == set()


def test_no_row_names_a_tab_that_is_gone(workbook, rows):
    logged = [_plain(r[0]) for r in rows[1]]
    assert set(logged) - set(workbook.sheetnames) == set()
    assert len(logged) == len(set(logged))


def test_the_two_dates_are_dates(rows):
    header, body = rows
    changed, researched = header.index("Last changed"), header.index("Last researched")
    for r in body:
        assert DATE.match(str(r[changed])), r[0]
        assert DATE.match(str(r[researched])), r[0]
