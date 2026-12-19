# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Put the orange and pink provenance borders back on the cells they belong to (19 Dec 2026).

    python data/border_reconciliation_2026_12/reconcile.py          plan: print every count; touches nothing
    python data/border_reconciliation_2026_12/reconcile.py write    draw them, read them back, Research log, rename
    python data/border_reconciliation_2026_12/reconcile.py audit    plan, and count what is left alone on Known too (slow)

A sort moves a row's values and notes and leaves its borders where they were. Planetless 4+ Stars was sorted on
9 Oct 2026 and its orange boxes in the columns the filter then covered have sat on other stars' rows since
(data/verification_2026_12/REPORT.md, "Marks and citations"). The notes travelled with their cells, so the notes are
the record, and every cell is found by its star's name and its column's header, never by a row or column number.

Planetless 4+ Stars, every cell. Boxed orange, and nothing else is:
  1. a cell whose note says INFERRED before any "Earlier note:" (the reading of references_2026_12/build_marks.py);
  2. 'Drawing status' reading 'hypothetical and model-inferred' (four_plus_stars/infer.py boxes it; its note says
     WEAK and 'model-inferred' in lower case);
  3. 'Separation (AU)' whose note is an ORB6 orbit's and ends 'au = a" / parallax': arithmetic, boxed with the whole
     au column by four_plus_stars/build.py and left boxed by research.py;
  4. a note that opens 'WEAK: ASSUMED' (castor.py) or, on Luminosity, 'FLOOR -- WEAK' (fill_missing_lum.py);
  5. three cells corrections_2026_12/write_planetless.py re-derived on 17 Dec 2026 without taking their box off.
presort_marks.json is the tab as exported at 09:29 on 9 Oct 2026, before the sort: the plan is checked against it,
by name, on every cell whose value and note have not changed since.

Other tabs, only where a record names the cell:
  - Multi-stars: the three pink boxes go to the three values the Wikipedia sources tab lists for that tab.
  - The two black hole tabs: the rows inserted on 18 Dec 2026 were ruled black, which took the top or bottom side
    off the orange boxes above and below them. Those boxes are completed and the black rules made the tabs' grey.
  - Sgr A* S-stars (and 100 Brightest Stars, where there is nothing to do): an orange box missing a side, on a
    cell whose note says INFERRED, is completed. An edge has one colour, so an orange box beside a pink one reads
    back with three sides and is whole as it stands: Brightest Stars has eight, each touching a pink box.
Systems, Known and Multi-stars also carry displaced orange boxes, and some of their notes are another star's; those
are counted (audit) and left alone. README.md has the numbers.

An unmarked cell is given back its tab's own plain rule, the one its unmarked neighbours wear, not no border.
Drawing a box drops the touching side of the cell next door, so strays are re-ruled first, then every box that must
stand is drawn, then everything is read back with get_borders() and get_notes() and drawn again where a side is
missing. write_log.json holds the border each changed cell wore before.
"""
import hashlib
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from hybrasil.data import google_sheets as gs  # noqa: E402
from googleapiclient.errors import HttpError  # noqa: E402
from googleapiclient.http import HttpRequest  # noqa: E402

_execute = HttpRequest.execute


def _execute_with_retry(self, *a, **k):
    """The Sheets API allows 60 requests a minute each way; wait out a 429 (or a passing 5xx) rather than stop."""
    for attempt in range(8):
        try:
            return _execute(self, *a, **k)
        except HttpError as e:
            if e.resp.status not in (429, 500, 503) or attempt == 7:
                raise
            time.sleep(35)


HttpRequest.execute = _execute_with_retry

MODE = (sys.argv[1:] or ["plan"])[0]
WRITE = MODE == "write"
ISO = "2026-12-19"
LOG, PRESORT = HERE / "write_log.json", HERE / "presort_marks.json"
PL, MS, SY, KN = "Planetless 4+ Stars", "Multi-stars within 100 ly", "Systems within 100 ly", "Known within 100ly"
BH, BC = "100 Nearest Black Holes", "Nearest Black Hole Candidates"
BS, SG, GX = "100 Brightest Stars", "Sgr A* S-stars", "100 Nearest Galaxies"
WK, RL = "Wikipedia sources", "Research log"
ORANGE, PINK = gs.INFERRED_BORDER[2:], gs.WIKIPEDIA_BORDER[2:]
COLOUR_NAME = {ORANGE: "orange", PINK: "pink"}
BOX_STYLE = "SOLID_MEDIUM"
SIDES = ("top", "bottom", "left", "right")
FACING = {"top": ("bottom", -1, 0), "bottom": ("top", 1, 0), "left": ("right", 0, -1), "right": ("left", 0, 1)}
HYPO = "hypothetical and model-inferred"
CHUNK = 400
# corrections_2026_12/write_planetless.py re-derived these on 17 Dec 2026 and left their orange box on (it names
# box="plain" where it took one off); the new note opens CORRECTED and keeps the INFERRED one as its earlier note.
KEPT_THROUGH_A_CORRECTION = {("GJ 187.2 AB", "Mass (M-sun)"), ("GJ 187.2 AB", "Barycentre offset (AU)"),
                             ("BD+39 496 Aa", "SIMBAD main_id")}
REPORT_SAID = {"extra": 1460, "missing": 1500}       # data/verification_2026_12/REPORT.md

SID = gs.resolve_spreadsheet_id()
API = gs._sheets_api()


def q(title):
    return "'" + title.replace("'", "''") + "'"


def letter(i):
    s, i = "", i + 1
    while i:
        i, rem = divmod(i - 1, 26)
        s = chr(65 + rem) + s
    return s


def rc(a1):
    m = re.fullmatch(r"([A-Z]+)(\d+)", a1)
    return int(m[2]) - 1, gs._column_index(m[1])             # 0-based (row, column)


def a1(cell):
    return f"{letter(cell[1])}{cell[0] + 1}"


def marks_on(sides):
    """The marking colours any side of a cell wears."""
    return {col for col, _ in sides.values() if col in COLOUR_NAME}


def box(borders, cell):
    """The colour of the box round a cell, or None. Every side it wears is the one marking colour, and a side it
    lacks is one the next cell's box of the OTHER marking colour holds: an edge has one colour, so an orange box
    beside a pink one reads back with three sides and cannot be given the fourth without taking it off the pink."""
    sides = borders.get(cell, {})
    cols = {col for col, _ in sides.values()}
    if len(cols) != 1 or not cols <= set(COLOUR_NAME):
        return None
    colour = next(iter(cols))
    for side, (facing, dr, dc) in FACING.items():
        if side not in sides:
            theirs = borders.get((cell[0] + dr, cell[1] + dc), {}).get(facing, (None,))[0]
            if theirs not in COLOUR_NAME or theirs == colour:
                return None
    return colour


def current(note):
    return note.split("\n\nEarlier note:")[0]


def says_inferred(note):
    return bool(re.search(r"\bINFERRED\b", current(note)))


class Tab:
    """One tab as it is now: values, notes and borders, by 0-based (row, column); a row's name is its key cell."""

    def __init__(self, title, meta):
        p = meta[title]
        self.title, self.sheet_id = title, p["sheetId"]
        self.nrows, self.ncols = p["gridProperties"]["rowCount"], p["gridProperties"]["columnCount"]
        self.range = f"{q(title)}!A1:{letter(self.ncols - 1)}{self.nrows}"
        grid = gs.read_cells(SID, [self.range])[self.range]
        self.head = [str(h).strip() for h in grid[0]]
        self.key = self.head.index("Star (component)") if "Star (component)" in self.head else 0
        self.values = {(r, c): v for r, row in enumerate(grid) for c, v in enumerate(row) if v != ""}
        self.names = {r: str(self.values[(r, self.key)]).strip() for r in range(1, len(grid)) if (r, self.key) in self.values}
        self.notes = {rc(k): v for block in self.blocks(60000) for k, v in gs.get_notes(SID, block).items()}
        self.borders = self.read_borders()
        plain = Counter(s for (r, _), sides in self.borders.items() if r for s in sides.values() if s[0] not in COLOUR_NAME)
        self.plain_rule = plain.most_common(1)[0][0]          # (colour, style); a colour of None is black

    def blocks(self, cells=4000):
        """The tab in runs of rows. A cell's borders are about 1.6 kB of very repetitive JSON, and httplib2 refuses
        a response that unpacks to more than 100 times its size once it passes 10 MB."""
        step = max(1, cells // self.ncols)
        for r in range(1, self.nrows + 1, step):
            yield f"{q(self.title)}!A{r}:{letter(self.ncols - 1)}{min(self.nrows, r + step - 1)}"

    def read_borders(self):
        return {rc(k): v for block in self.blocks() for k, v in gs.get_borders(SID, block).items()}

    def header(self, c):
        return self.head[c] if c < len(self.head) else ""

    def col(self, header):
        assert self.head.count(header) == 1, (self.title, header)
        return self.head.index(header)

    def row(self, name):
        rows = [r for r, n in self.names.items() if n == name]
        assert len(rows) == 1, (self.title, name, rows)
        return rows[0]

    def where(self, cell):
        return self.names.get(cell[0], f"(row {cell[0] + 1})"), self.header(cell[1])


class Plan:
    def __init__(self, redraw_all=False):
        self.plain = {}       # cell -> why its marking comes off (or its black rule goes grey)
        self.boxes = {}       # cell -> (colour, why): a box to draw where there is none, or part of one
        self.keep = {}        # cell -> colour: every box that must stand afterwards, new or old
        self.left = Counter()  # seen and left alone, by kind
        self.why = Counter()
        self.redraw_all = redraw_all                          # draw every box in keep again, not only the new ones

    def changes(self):
        return len(self.plain) + len(self.boxes)


# ── Planetless 4+ Stars: the notes are the record ──────────────────────────────────────────────────────────────
def planetless_reason(name, header, value, note):
    """Why this cell is boxed orange, or None. The rules of the module docstring, in its order."""
    cur = current(note)
    if note and says_inferred(note):
        return "1 its note says INFERRED"
    if header == "Drawing status" and value == HYPO:
        return "2 Drawing status reads 'hypothetical and model-inferred'"
    if header == "Separation (AU)" and cur.startswith("SOURCE: ORB6") and re.search(r'au = [\d.]+" / parallax', cur):
        return "3 an ORB6 semi-major axis turned into au by the parallax"
    if cur.startswith("WEAK: ASSUMED"):
        return "4 its note opens WEAK: ASSUMED"
    if header == "Luminosity (L-sun)" and cur.startswith("FLOOR -- WEAK"):
        return "4 its note opens FLOOR -- WEAK"
    if (name, header) in KEPT_THROUGH_A_CORRECTION and cur.startswith("CORRECTED") and "Earlier note: INFERRED" in note:
        return "5 re-derived on 17 Dec 2026, its box left on"
    return None


def plan_planetless(t):
    p = Plan(redraw_all=True)
    for cell, sides in t.borders.items():
        assert not marks_on(sides) or (cell[0] in t.names and t.header(cell[1])), (PL, a1(cell), "a marking outside the data rows")
    for r, name in t.names.items():
        for c, header in enumerate(t.head):
            cell, note = (r, c), t.notes.get((r, c), "")
            reason = planetless_reason(name, header, t.values.get(cell, ""), note)
            sides = t.borders.get(cell, {})
            if reason:
                p.keep[cell] = ORANGE
                p.why[reason] += 1
                if box(t.borders, cell) != ORANGE:
                    p.boxes[cell] = (ORANGE, reason)
            elif marks_on(sides):
                p.plain[cell] = ("no note" if not note else "a note that does not say inferred") + \
                                (", and no value" if cell not in t.values else "")
    return p


def crosscheck(t, p):
    """The plan against the last export made before the sort, by name, where value and note are unchanged since."""
    def same(a, b):
        if a in ("", None) and b in ("", None):
            return True
        try:
            a, b = float(a), float(b)
            return abs(a - b) <= 1e-9 * max(abs(a), abs(b), 1.0)
        except (TypeError, ValueError):
            return str(a).strip() == str(b).strip()

    pre = json.loads(PRESORT.read_text(encoding="utf-8"))
    row = {n: r for r, n in t.names.items()}
    out, odd = Counter(), []
    for name, header, boxed, digest, value in pre["rows"]:
        if name not in row or header not in t.head:
            out["row or column gone since"] += 1
            continue
        cell = (row[name], t.col(header))
        note = t.notes.get(cell, "")
        if (hashlib.sha1(note.encode("utf-8")).hexdigest()[:10] if note else "") != digest or not same(t.values.get(cell, ""), value):
            out["value or note changed since"] += 1
        elif bool(boxed) == (cell in p.keep):
            out["agree"] += 1
        elif boxed and not note and cell not in t.values:
            out["boxed then, though empty and without a note"] += 1
        else:
            out["DISAGREE"] += 1
            odd.append((name, header, "boxed then" if boxed else "plain then"))
    print(f"  against {pre['snapshot'].split(' ')[0]}, by name: {dict(out)}")
    for x in odd[:20]:
        print("    DISAGREE:", x)
    return out


# ── the other tabs ─────────────────────────────────────────────────────────────────────────────────────────────
def wikipedia_table():
    """{tab: [(name, column header), ...]} from the Wikipedia sources tab's VALUES WRITTEN FROM WIKIPEDIA table."""
    rng = f"{q(WK)}!A1:K2000"
    out, on = {}, False
    for row in gs.read_cells(SID, [rng])[rng]:
        row = [str(x) for x in row] + [""] * 4
        if row[0] == "VALUES WRITTEN FROM WIKIPEDIA":
            on = True
        elif on and row[0] and row[0] != "SHEET":
            if not row[3]:
                break                                          # the next block's heading
            name, _, field = row[3].partition(" -- ")
            out.setdefault(row[0], []).append((name.strip(), field.strip()))
    return out


def plan_pink(t, listed):
    """Pink is what the Wikipedia sources table lists for this tab, by name; a pink box elsewhere comes off."""
    p = Plan()
    want = {(t.row(name), t.col(field)) for name, field in listed}
    assert len(want) == len(listed), (t.title, "two table rows name one cell")
    for cell, sides in t.borders.items():
        if box(t.borders, cell):
            p.keep[cell] = box(t.borders, cell)
    for cell in want:
        sides = t.borders.get(cell, {})
        if box(t.borders, cell) != PINK:
            assert not marks_on(sides), (t.title, t.where(cell), "listed as from Wikipedia and marked another colour")
            p.boxes[cell] = (PINK, "listed on the Wikipedia sources tab")
        p.keep[cell] = PINK
    for cell, sides in t.borders.items():
        if PINK in marks_on(sides) and cell not in want:
            if "WIKIPEDIA" in t.notes.get(cell, "").upper():
                p.left["pink, not in the table, its note says Wikipedia"] += 1
            else:
                p.plain[cell] = "pink, and not a value the Wikipedia sources tab lists"
                p.keep.pop(cell, None)
    return p


def plan_partial_boxes(t):
    """An orange box missing a side, on a cell whose note says INFERRED, is completed."""
    p = Plan()
    for cell, sides in t.borders.items():
        if box(t.borders, cell):
            p.keep[cell] = box(t.borders, cell)
        elif marks_on(sides) == {ORANGE} and says_inferred(t.notes.get(cell, "")):
            p.boxes[cell] = (ORANGE, "an orange box missing a side; its note says INFERRED")
            p.keep[cell] = ORANGE
        elif marks_on(sides):
            p.left["partly marked, no INFERRED note"] += 1
    return p


def plan_black_holes(t):
    """The 18 Dec 2026 rows: their black rules go grey, and the boxes they cut are completed."""
    p = Plan(redraw_all=True)
    status = t.col("Status")

    def inserted(r):
        return t.names.get(r, "").startswith("Gaia BH") if t.title == BH else t.values.get((r, status)) == "Gaia DR4 candidate"

    assert t.plain_rule == ("BFBFBF", "SOLID"), (t.title, t.plain_rule)
    for cell, sides in t.borders.items():
        if cell[0] == 0:
            continue
        if box(t.borders, cell):
            p.keep[cell] = box(t.borders, cell)
        elif marks_on(sides) == {ORANGE}:
            assert says_inferred(t.notes.get(cell, "")), (t.title, t.where(cell), "part of a box, and no INFERRED note")
            p.boxes[cell] = (ORANGE, "an orange box cut by the row inserted beside it on 18 Dec 2026")
            p.keep[cell] = ORANGE
        elif any(s == (None, "SOLID") for s in sides.values()):
            assert inserted(cell[0]), (t.title, t.where(cell), "a black rule outside the rows inserted on 18 Dec 2026")
            p.plain[cell] = "the black rule of a row inserted on 18 Dec 2026"
    return p


def audit(t):
    """What a notes-only reading would change on a tab this script leaves alone. Counts, nothing more."""
    out = Counter()
    for r in t.names:
        for c in range(len(t.head)):
            cell = (r, c)
            note, sides = t.notes.get(cell, ""), t.borders.get(cell, {})
            if c == t.key or not (note or sides):
                continue
            has = "a value" if cell in t.values else "no value"
            if says_inferred(note) and box(t.borders, cell) != ORANGE:
                out[f"note says INFERRED, no orange box, {has}"] += 1
            elif ORANGE in marks_on(sides) and not says_inferred(note):
                out[f"orange, {'a note that does not say INFERRED' if note else 'no note'}, {has}"] += 1
    shared = Counter()
    for (r, c), note in t.notes.items():
        if r in t.names and says_inferred(note) and (r, c) in t.values:
            shared[(t.header(c), note)] += 1
    wrong = {k: n for k, n in shared.items() if n >= 5 and re.search(r"= [\d.]+ (R-sun|arcsec)", k[1])}
    for (header, note), n in wrong.items():
        out[f"'{header}': one note on {n} cells, written for one star ({note[:60]!r}...)"] = n
    return out


# ── writing ────────────────────────────────────────────────────────────────────────────────────────────────────
def side_text(sides):
    """A cell's four sides for the log: top, bottom, left, right; null where it has none."""
    return [None if s not in sides else f"{sides[s][0] or gs.PLAIN_RULE}/{sides[s][1]}" for s in SIDES]


def draw(t, cells, colour, style):
    side = {"style": style, "color": gs._hex_to_color(colour or gs.PLAIN_RULE)}
    reqs = [{"updateBorders": {"range": {"sheetId": t.sheet_id, "startRowIndex": r, "endRowIndex": r + 1,
                                         "startColumnIndex": c, "endColumnIndex": c + 1},
                               **{s: side for s in SIDES}}} for r, c in sorted(cells)]
    for i in range(0, len(reqs), CHUNK):
        API.batchUpdate(spreadsheetId=SID, body={"requests": reqs[i:i + CHUNK]}).execute()
        time.sleep(1.2)


def apply(t, p):
    """Strays to the plain rule, then the boxes, then read back and draw again whatever lost a side."""
    key = f"{q(t.title)}!{letter(t.key)}1:{letter(t.key)}{t.nrows}"
    now = {r: str(row[0]).strip() for r, row in enumerate(gs.read_cells(SID, [key])[key]) if r and row and row[0] != ""}
    assert now == t.names, f"{t.title}: its rows moved since they were read; run again"
    draw(t, p.plain, *t.plain_rule)
    boxes = p.keep if p.redraw_all else {cell: colour for cell, (colour, _) in p.boxes.items()}
    for colour in COLOUR_NAME:
        draw(t, [cell for cell, col in boxes.items() if col == colour], colour, BOX_STYLE)
    for again in range(5):
        after = t.read_borders()
        cut = {cell: col for cell, col in p.keep.items() if box(after, cell) != col}
        stray = [cell for cell in p.plain if marks_on(after.get(cell, {}))]
        if not cut and not stray:
            return again
        draw(t, stray, *t.plain_rule)
        for colour in COLOUR_NAME:
            draw(t, [cell for cell, col in cut.items() if col == colour], colour, BOX_STYLE)
    return again + 1


def verify(before, after, p, planner):
    """Read back: the boxes stand, the strays are gone, no other cell's marking moved, no value or note changed."""
    bad = []
    for cell in set(before.borders) | set(after.borders) | set(p.keep) | set(p.plain):
        b, a = before.borders.get(cell, {}), after.borders.get(cell, {})
        ok = box(after.borders, cell) == p.keep[cell] if cell in p.keep else not marks_on(a) if cell in p.plain else marks_on(a) == marks_on(b)
        if not ok:
            bad.append((*after.where(cell), a1(cell)))
    again = planner(after)
    return {"cells not as planned": len(bad), "examples": bad[:10],
            "changes a second run would make": again.changes(),
            "values changed meanwhile": sum(1 for k in set(before.values) | set(after.values)
                                            if before.values.get(k) != after.values.get(k)),
            "notes changed meanwhile": sum(1 for k in set(before.notes) | set(after.notes)
                                           if before.notes.get(k) != after.notes.get(k))}


def summary(p):
    c = Counter(COLOUR_NAME[col] for col, _ in p.boxes.values())
    return {"unmarked or re-ruled": len(p.plain), "boxed orange": c["orange"], "boxed pink": c["pink"],
            "boxes that stand": len(p.keep), "left alone": dict(p.left)}


def main():
    meta = {s["properties"]["title"]: s["properties"] for s in API.get(
        spreadsheetId=SID, fields="properties.title,sheets.properties").execute()["sheets"]}
    wiki = wikipedia_table()
    planners = {PL: plan_planetless, MS: lambda t: plan_pink(t, wiki[MS]), BH: plan_black_holes, BC: plan_black_holes,
                BS: plan_partial_boxes, SG: plan_partial_boxes}
    tabs, plans = {}, {}
    for title, planner in planners.items():
        t = tabs[title] = Tab(title, meta)
        assert len(set(t.names.values())) == len(t.names), (title, "two rows share a name")
        p = plans[title] = planner(t)
        print(f"\n{title}: {len(t.names)} rows; plain rule {t.plain_rule}")
        print("  ", summary(p))
        for why, n in sorted(Counter(p.plain.values()).items()):
            print(f"     {n:5} plain: {why}")
        for why, n in sorted(Counter(w for _, w in p.boxes.values()).items()):
            print(f"     {n:5} box:   {why}")
        if title == PL:
            print("   boxes that stand, by rule:", dict(sorted(p.why.items())))
            had = sum(1 for s in t.borders.values() if marks_on(s))
            extra, missing = len(p.plain), sum(1 for cell in p.boxes if not marks_on(t.borders.get(cell, {})))
            print(f"   {had} cells marked now, {len(p.keep)} should be: {extra} extra (the report: about "
                  f"{REPORT_SAID['extra']}), {missing} missing (about {REPORT_SAID['missing']}), "
                  f"{len(p.boxes) - missing} boxes missing a side")
            # The write of 19 Dec 2026 was held to the report's counts. A later run finds none, or a few; anything
            # else (another sort) is not written until someone has read the plan and said "anyway".
            near = all(abs(n - REPORT_SAID[kind]) <= REPORT_SAID[kind] / 2 for kind, n in (("extra", extra), ("missing", missing)))
            assert near or p.changes() < 50 or "anyway" in sys.argv or not WRITE, "not the damage the report counted: read the plan"
            assert not crosscheck(t, p)["DISAGREE"], "the plan disagrees with the export made before the sort"
            for cell in sorted(p.boxes)[::max(1, len(p.boxes) // 6)][:6]:
                print("   e.g. box  ", t.where(cell), "|", t.notes.get(cell, "")[:110].replace("\n", " / "))
            for cell in [c for c in sorted(p.plain) if c in t.notes][::40][:4]:
                print("   e.g. plain", t.where(cell), "|", t.notes[cell][:110].replace("\n", " / "))
        else:
            for cell in list(sorted(p.plain))[:3] + list(sorted(p.boxes))[:3]:
                print("   e.g.", "plain" if cell in p.plain else "box  ", t.where(cell))
    for title in (BS, GX, MS):                                  # pink, by the table (Multi-stars is planned above)
        t = tabs.get(title) or Tab(title, meta)
        pp = plan_pink(t, wiki[title])
        print(f"\n{title}: {len(wiki[title])} values listed as from Wikipedia; pink boxes to move: {pp.changes()}")
        assert title == MS or not pp.changes()
    for title in (MS, SY) + ((KN,) if MODE == "audit" else ()):
        t = tabs.get(title) or Tab(title, meta)
        print(f"\n{title}, orange left alone:")
        for kind, n in sorted(audit(t).items()):
            print(f"     {n:5} {kind}")
    if not WRITE:
        print("\nPLAN only.")
        return

    log = {"date": ISO, "before": meta and API.get(spreadsheetId=SID, fields="properties.title").execute()["properties"]["title"],
           "sides": "top, bottom, left, right: 'colour/style' as the cell wore it before, null where it had none",
           "tabs": {}}
    for title, p in plans.items():
        t = tabs[title]
        log["tabs"][title] = {**summary(p), "plain rule": f"{t.plain_rule[0] or gs.PLAIN_RULE}/{t.plain_rule[1]}", "cells": [
            [*t.where(cell), a1(cell), "plain" if cell in p.plain else COLOUR_NAME[p.boxes[cell][0]],
             side_text(t.borders.get(cell, {}))] for cell in sorted(set(p.plain) | set(p.boxes))]}
    save(log)                                                   # the before-state is on disk before anything is drawn

    touched = [title for title, p in plans.items() if p.changes()]
    for title in touched:
        t, p = tabs[title], plans[title]
        passes = apply(t, p)
        result = verify(t, Tab(title, meta), p, planners[title])
        log["tabs"][title]["read back"] = {"extra passes": passes, **result}
        save(log)
        print(f"{title}: written; read back {result}")

    rng = f"{q(RL)}!A1:H100"
    rl = gs.read_cells(SID, [rng])[rng]
    col = letter(rl[0].index("Last changed"))
    rows = {row[0]: i + 1 for i, row in enumerate(rl) if row and row[0] in touched + [RL]}
    assert set(rows) == set(touched + [RL]), set(touched + [RL]) - set(rows)
    gs.update_cells(SID, {f"{q(RL)}!{col}{i}": ISO for i in rows.values()},
                    expect={f"{q(RL)}!A{i}": tab for tab, i in rows.items()})
    log["research log"] = {"Last changed": ISO, "rows": sorted(rows)}
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(SID)
    save(log)
    print("\n" + log["title"])
    print(gs.spreadsheet_url(SID))


def save(log):
    """The log, one changed cell to a line."""
    tabs = []
    for title, t in log["tabs"].items():
        rest = {k: v for k, v in t.items() if k != "cells"}
        cells = ",\n".join("   " + json.dumps(c, ensure_ascii=False) for c in t["cells"])
        tabs.append(f'  {json.dumps(title)}: {json.dumps(rest, ensure_ascii=False)[:-1]}, "cells": [\n{cells}\n  ]}}')
    top = {k: v for k, v in log.items() if k != "tabs"}
    LOG.write_text(json.dumps(top, ensure_ascii=False, indent=1)[:-2] + ',\n "tabs": {\n' + ",\n".join(tabs) + "\n }\n}\n",
                   encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
