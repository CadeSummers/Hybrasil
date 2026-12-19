# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""A tab's plan as it was written, with the logged corrections made since replayed over it.

A tab's `plan.json` is what its writer wrote. What changed afterwards is in the corrections' own log, so a test
that the tab is what was written compares with both, and an edit nobody logged still fails.
"""
import json
from pathlib import Path

LOG = Path(__file__).resolve().parents[1] / "data" / "corrections_2026_12" / "write_log.json"


def corrected(plan: dict) -> dict:
    """The plan ({"tab", "headers", "rows"}) with each logged deletion and cell edit on that tab applied."""
    log = json.loads(LOG.read_text(encoding="utf-8"))
    tab, headers = plan["tab"], plan["headers"]
    gone = {k.split(" / ", 1)[1] for k in log["deleted"] if k.split(" / ", 1)[0] == tab}
    assert gone <= {r[0] for r in plan["rows"]}, (tab, gone)
    rows = {r[0]: list(r) + [""] * (len(headers) - len(r)) for r in plan["rows"] if r[0] not in gone}
    for e in log["edits"]:
        if e["tab"] == tab and e["name"] in rows and e["column"] in headers:
            rows[e["name"]][headers.index(e["column"])] = e["new"]
    return {**plan, "rows": list(rows.values())}
