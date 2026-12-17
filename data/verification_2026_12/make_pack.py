# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Split a workbook export into what the verification agents read: one CSV per tab, and its notes and marks.

    python data/verification_2026_12/make_pack.py [workbook.xlsx]

pack/<tab>.csv holds the cached values, with the sheet's row number first.  pack/<tab>.marks.jsonl has a line for
every cell with a hover note, an orange border (inferred) or a pink one (from Wikipedia).  pack/inferred.json counts
the orange and pink cells by tab and column.
"""
import collections
import csv
import json
import re
import sys
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
COLOURS = {"FFFF9900": "inferred", "FFFF3399": "wikipedia"}


def mark(cell):
    sides = (cell.border.left, cell.border.right, cell.border.top, cell.border.bottom)
    # A neighbour's box shares an edge with this cell: only all four sides mean this cell is the one marked.
    found = {COLOURS.get(str(getattr(s.color, "rgb", ""))) if s and s.color else None for s in sides}
    return found.pop() if len(found) == 1 else None


def main():
    book = Path(sys.argv[1]) if len(sys.argv) > 1 else sorted((HERE.parent).glob("hybrasil-*.xlsx"))[-1]
    values, full = openpyxl.load_workbook(book, data_only=True), openpyxl.load_workbook(book)
    out = HERE / "pack"
    out.mkdir(exist_ok=True)
    totals = {}
    for ws in full:
        slug = re.sub(r"[^a-z0-9]+", "_", ws.title.lower()).strip("_")
        rows = [(i, r) for i, r in enumerate(values[ws.title].iter_rows(values_only=True), 1)
                if any(v is not None and v != "" for v in r)]
        with open(out / f"{slug}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            for i, r in rows:
                w.writerow([i, *("" if v is None else v for v in r)])
        head = next((r for _, r in rows if sum(v is not None for v in r) > 3), ())
        counts = collections.Counter()
        with open(out / f"{slug}.marks.jsonl", "w", encoding="utf-8") as f:
            for row in ws.iter_rows():
                for c in row:
                    m, note = mark(c), c.comment.text if c.comment else None
                    if not (m or note):
                        continue
                    col = str(head[c.column - 1]) if c.column <= len(head) else c.column_letter
                    if m:
                        counts[f"{m}|{col}"] += 1
                    f.write(json.dumps({"cell": c.coordinate, "row_name": str(row[0].value), "column": col,
                                        "mark": m, "value": values[ws.title][c.coordinate].value, "note": note},
                                       ensure_ascii=False, default=str) + "\n")
        totals[ws.title] = dict(counts)
    (out / "inferred.json").write_text(json.dumps(totals, indent=1, ensure_ascii=False), encoding="utf-8")
    print(book.name, {t: sum(c.values()) for t, c in totals.items() if c})


if __name__ == "__main__":
    main()
