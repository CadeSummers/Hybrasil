# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Read-only: every difference between the sheet before the corrections and now, less the logged ones.

    python audit.py <workbook before.xlsx> <workbook after.xlsx>

Rows are matched by name. What is left over must be a formula that follows an edit.
"""
import collections
import sys

import openpyxl

from common import load_log


def rows(path):
    wb, out = openpyxl.load_workbook(path, data_only=True, read_only=True), {}
    for ws in wb.worksheets:
        it = [list(r) for r in ws.iter_rows(values_only=True)]
        key = next((i for i, h in enumerate(it[0]) if h in ("Star (component)",)), 0)
        seen = collections.Counter()
        d = {}
        for r in it[1:]:
            n = str(r[key]) if len(r) > key and r[key] is not None else None
            if n:
                seen[n] += 1
                d[(n, seen[n])] = dict(zip([str(h) if h is not None else f"c{i}" for i, h in enumerate(it[0])], r))
        out[ws.title] = d
    return out


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 1e-6 * max(abs(a), abs(b), 1e-9)
    return (a in (None, "")) and (b in (None, "")) or str(a).strip() == str(b).strip()


if __name__ == "__main__":
    a, b, log = rows(sys.argv[1]), rows(sys.argv[2]), load_log()
    logged = {(e["tab"], e["name"], e["column"]) for e in log["edits"]}
    for t in b:
        gone, new = set(a[t]) - set(b[t]), set(b[t]) - set(a[t])
        left = collections.defaultdict(list)
        for k in set(a[t]) & set(b[t]):
            for h, v in b[t][k].items():
                if not same(a[t][k].get(h), v) and (t, k[0], h) not in logged:
                    left[h].append((k[0], a[t][k].get(h), v))
        err = [(k[0], h, v) for k, r in b[t].items() for h, v in r.items() if isinstance(v, str) and v.startswith("#") and v.endswith(("!", "?", "A"))]
        err0 = sum(isinstance(v, str) and v.startswith("#") and v.endswith(("!", "?", "A")) for r in a[t].values() for v in r.values())
        if gone or new or left or err:
            print(f"\n## {t}: {len(gone)} rows gone, {len(new)} new, errors {len(err)} (were {err0}) {err[:3]}")
            if t not in ("Legend & Notes", "Sources & Provenance"):
                print("   gone", sorted(k[0] for k in gone)[:14], "\n   new", sorted(k[0] for k in new)[:14])
            for h, v in left.items():
                print(f"   {h}: {len(v)}", [tuple(str(x)[:40] for x in y) for y in v[:4]])
