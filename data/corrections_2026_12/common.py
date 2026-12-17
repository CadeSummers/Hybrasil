# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Shared by the December 2026 corrections: one guarded cell edit, with its reason on the cell and in the log.

Each edit names its row by the object, never by row number, states the value it expects to find, and leaves a hover
note saying what was there and why it changed. `write_log.json` keeps every old value and every deleted row.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "data" / "four_plus_stars"), str(ROOT / "data" / "star_counts")]
from hybrasil.data import google_sheets as gs  # noqa: E402
import migrate_bds as mb  # noqa: E402
from fill import letter, q  # noqa: E402

SID, API = mb.SID, mb.API
SY, PN, UN, EX, SP, PL = mb.SY, mb.PN, mb.UN, mb.EX, mb.SP, mb.PL
RJ, MS, RL = "Rejected candidates", "Multi-stars within 100 ly", "Research log"
KN, BH, BC = "Known within 100ly", "100 Nearest Black Holes", "Nearest Black Hole Candidates"
PU, VM, SO = "100 Nearest Pulsars", "Voyager Pulsar Map", "Special Objects"
GX, FR, PH = "100 Nearest Galaxies", "100 Nearest FRBs", "Photosynthesis limits"
DATE, ISO = "17 Dec 2026", "2026-12-17"
LOGF = HERE / "write_log.json"
WRITE = "write" in sys.argv[1:]
KEYS = {MS: "Star (component)", PL: "Star (component)", EX: "Exomoon", PN: "Planet", UN: "Planet", RJ: "Planet"}


def load_log():
    return json.loads(LOGF.read_text(encoding="utf-8")) if LOGF.exists() else {"edits": [], "deleted": {}, "steps": []}


def save_log(log):
    LOGF.write_text(json.dumps(log, indent=1, ensure_ascii=False, default=str), encoding="utf-8")


class Wide(mb.Tab):
    """mb.Tab stops at 3000 rows; Known within 100ly has 10,711."""
    def __init__(self, title, key=None):
        self.title = title
        rng = f"{q(title)}!A1:DZ20000"
        get = lambda how: API.values().get(spreadsheetId=SID, range=rng, valueRenderOption=how  # noqa: E731
                                           ).execute().get("values", [])
        self.v, self.f = get("UNFORMATTED_VALUE"), get("FORMULA")
        self.h = self.v[0]
        self.key = key or KEYS.get(title, self.h[0])
        self.col = {h: i for i, h in enumerate(self.h)}


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 1e-6 * max(abs(a), abs(b), 1e-12)
    return str(a).strip() == str(b).strip()


class Batch:
    """Collects edits over several tabs, checks every one against the live sheet, then writes them together."""
    def __init__(self, step):
        self.step, self.tabs, self.upd, self.notes, self.rows = step, {}, {}, {}, []
        self.orange, self.plain = [], []

    def tab(self, title):
        if title not in self.tabs:
            self.tabs[title] = Wide(title)
        return self.tabs[title]

    def edit(self, title, name, column, old, new, why, box=None, note=True, row=None):
        """box: 'orange' marks the new value inferred, 'plain' takes an orange box off.  old=... skips the check."""
        t = self.tab(title)
        r = row or t.find(name)
        assert str(t.row(r)[t.h[0] if row else t.key]).strip(), (title, name, r)
        have, formula = t.row(r)[column], t.formula(r, column)
        is_formula = str(formula).startswith("=")
        assert old is ... or same(have, old), f"{title} / {name} / {column}: {have!r}, expected {old!r}"
        a1 = t.a1(column, r)
        assert a1 not in self.upd, (a1, "edited twice")
        self.upd[a1] = new
        if note:
            shown = have if len(str(have)) < 60 else "another text (data/corrections_2026_12/write_log.json)"
            self.notes[a1] = f"CORRECTED {DATE}: was {shown!r}. {why}" if have != "" else f"ADDED {DATE}. {why}"
        {"orange": self.orange, "plain": self.plain}.get(box, []).append(a1)
        self.rows.append(dict(step=self.step, tab=title, name=str(name), column=column, cell=a1.split("!")[1], old=have,
                              old_formula=formula if is_formula else None, new=new, why=why))

    def commit(self, verbose=True):
        for e in self.rows if verbose else []:
            print(f"  {e['tab'][:22]:22} {e['name'][:30]:30} {e['column'][:28]:28} {str(e['old'])[:38]!r} -> {str(e['new'])[:60]!r}"
                  + ("  [formula]" if e["old_formula"] else ""))
        print(f"{self.step}: {len(self.rows)} cells, {len(self.orange)} boxed orange, {len(self.plain)} unboxed")
        log = load_log()
        assert self.step not in log["steps"], f"{self.step} is already written"
        if not WRITE:
            print("PLAN only.")
            return
        # the guard: the formula or value each cell held when it was planned
        a1s, live = list(self.upd), []
        for i in range(0, len(a1s), 100):
            live += API.values().batchGet(spreadsheetId=SID, ranges=a1s[i:i + 100],
                                          valueRenderOption="UNFORMATTED_VALUE").execute()["valueRanges"]
        for e, (a1, block) in zip(self.rows, zip(self.upd, live)):
            got = (block.get("values") or [[""]])[0]
            got = got[0] if got else ""
            assert same(got, e["old"]), (a1, got, e["old"])
        gs.update_cells(SID, self.upd, value_input="RAW") if not any(str(v).startswith("=") for v in self.upd.values()) \
            else self._mixed()
        if self.notes:
            by_tab = {}
            for a1 in self.notes:
                by_tab.setdefault(a1.split("!")[0], []).append(a1)
            old = {}
            for a1s in by_tab.values():
                old.update(_notes(a1s))
            gs.set_note(SID, {a1: n + (f"\n\nEarlier note: {old[a1]}" if old.get(a1) else "")
                              for a1, n in self.notes.items()})
        gs.set_border(SID, self.orange, gs.INFERRED_BORDER)
        gs.set_border(SID, self.plain, gs.PLAIN_RULE, style="SOLID")
        log["edits"] += self.rows
        log["steps"].append(self.step)
        log["title"] = gs.rename_workbook(None, gs.versioned_title())
        save_log(log)
        print("written:", log["title"])

    def _mixed(self):
        f = {k: v for k, v in self.upd.items() if str(v).startswith("=")}
        gs.update_cells(SID, f, value_input="USER_ENTERED")
        rest = {k: v for k, v in self.upd.items() if k not in f}
        if rest:
            gs.update_cells(SID, rest, value_input="RAW")


def _notes(a1s):
    out = {}
    for i in range(0, len(a1s), 100):
        part = a1s[i:i + 100]
        res = API.get(spreadsheetId=SID, ranges=part, includeGridData=True,
                      fields="sheets(properties.title,data(startRow,startColumn,rowData.values.note))").execute()
        for s in res["sheets"]:
            for d in s.get("data", []):
                n = (((d.get("rowData") or [{}])[0].get("values") or [{}])[0]).get("note")
                if n:
                    out[f"{q(s['properties']['title'])}!{letter(d.get('startColumn', 0))}{d.get('startRow', 0) + 1}"] = n
    return out


def delete_rows(title, names, log, step, key=None):
    """Delete rows found by name, keeping values, formulas and notes of each in the log first."""
    t = Wide(title, key)
    found = sorted(((t.find(n), n) for n in names), reverse=True)
    for r, n in found:
        log["deleted"][f"{title} / {n}"] = {
            "step": step, "row": r, "values": {k: v for k, v in t.row(r).items() if v != ""},
            "formulas": {h: t.formula(r, h) for h in t.h if str(t.formula(r, h)).startswith("=")},
            "notes": gs.get_notes(SID, f"{q(title)}!A{r}:{letter(len(t.h) - 1)}{r}")}
    save_log(log)
    sid = gs._sheet_ids(SID)[title]
    API.batchUpdate(spreadsheetId=SID, body={"requests": [{"deleteDimension": {"range": {
        "sheetId": sid, "dimension": "ROWS", "startIndex": r - 1, "endIndex": r}}} for r, _ in found]}).execute()
    gs.invalidate_cache(SID)
    k = t.col[t.key]
    left = {str(x[k]) for x in Wide(title, key).v[1:] if len(x) > k}
    assert not left & set(names), (title, "a row survived")
