# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the pulsar and magnetar tabs from list.json (`research.py` makes it).

    python data/nearest_pulsars_and_magnetars/build.py          what it would do (writes plan.json)
    python data/nearest_pulsars_and_magnetars/build.py write    add the tabs, mark them, record them, rename

The pattern, and the helpers, are `data/bursts/build.py`'s: the tabs are new, so every cell is
expected blank before it is written and a tab of either name already there aborts the run;
orange boxes and notes are keyed by the row's name, re-read from column A.
"""
from __future__ import annotations

import datetime
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bursts = _module("bursts_build", ROOT / "data" / "bursts" / "build.py")
gal, kin = bursts.gal, bursts.kin
letter, q, sheets, now = kin.letter, kin.q, kin.sheets, kin.now
b, links_cell, sig = bursts.b, bursts.links_cell, bursts.sig

LIST, PLAN, LOG = HERE / "list.json", HERE / "plan.json", HERE / "write_log.json"
PULSAR_TAB, MAGNETAR_TAB = "100 Nearest Pulsars", "Magnetars"
SP, LG, SYS, AFTER = "Sources & Provenance", "Legend & Notes", "Systems within 100 ly", "Nearest Black Hole Candidates"
GREY_RULE = "FFBFBFBF"
DATE = datetime.date.today().strftime("%d %b %Y").lstrip("0").upper()
POSITION = ["Galactic longitude l (deg)", "Galactic latitude b (deg)", "RA (deg, ICRS)", "Dec (deg, ICRS)"]
XYZ = ["X (ly, toward galactic centre)", "Y (ly, toward l = 90)", "Z (ly, toward north galactic pole)"]
SPIN = ["Surface dipole field (G)", "Characteristic age (yr)", "Spin-down power (erg/s)"]
TAIL = ["Checked", "Notes", "Position source", "Distance source", "Timing source", "Links"]
PULSAR_HEADERS = ["Pulsar", "Distance rank", "Other name", "Class", "Distance confidence", "Distance (ly)",
                  "Distance (kpc)", "Distance basis", "Parallax (mas)", "Parallax error (mas)",
                  "DM distance, YMW16 (kpc)", "DM distance, NE2001 (kpc)", "Dispersion measure (pc/cm3)", *POSITION,
                  *XYZ, "Period (s)", "Period derivative (s/s)", *SPIN, "Binary", "Associations",
                  "Owner's file rank", *TAIL]
MAGNETAR_HEADERS = ["Magnetar", "Distance rank", "Status", "Distance (ly)", "Distance (kpc)", "Distance low (kpc)",
                    "Distance high (kpc)", "Distance basis", *POSITION, *XYZ, "Period (s)", "Period derivative (s/s)",
                    "Derivative limit", *SPIN, "Association", "Owner's file order", *TAIL]
WIDE = {"Pulsar": 140, "Magnetar": 190, "Other name": 120, "Class": 160, "Status": 150, "Distance basis": 240,
        "Binary": 240, "Associations": 260, "Association": 180, "Checked": 420, "Notes": 420, "Position source": 300,
        "Distance source": 380, "Timing source": 300, "Links": 420}
N_RANK = "INFERRED: this row's place by Distance among the rows of this tab that have one; equal distances by name."
N_LY = "INFERRED: Distance (kpc) x 3261.563777 light years per kiloparsec."
N_LB = "INFERRED: RA and Dec through the ICRS-to-galactic rotation."
N_XYZ = "INFERRED: Distance (ly) x the unit vector toward (l, b). X points at the galactic centre, Y at l = 90 deg, " \
        "Z at the north galactic pole; the Sun is the origin."
N_PX = "INFERRED: 1 / Parallax (mas), in kpc, as the ATNF catalogue does for a parallax over 3 sigma. No prior and " \
       "no Lutz-Kelker correction."
N_ECL = "INFERRED: the ATNF catalogue gives this pulsar in ecliptic coordinates only; turned to RA and Dec by the " \
        "J2000 obliquity, 84381.406 arcsec."
N_MSP = "INFERRED: 'millisecond pulsar' is this tab's label for a period under 0.03 s. The catalogue has no such type."
N_B = "INFERRED: 3.2e19 x sqrt(P x Pdot) gauss, the equatorial dipole field of a 10 km, 1e45 g cm2 star. A proxy, " \
      "not a measured field."
N_AGE = "INFERRED: P / (2 Pdot), in years of 365.25 days. Assumes dipole braking and a fast birth spin; not a true age."
N_EDOT = "INFERRED: 4 pi^2 x 1e45 g cm2 x Pdot / P^3."
N_OBSERVED = " From the observed derivative: the star's motion across the sky (the Shklovskii effect) is not taken " \
             "out, which matters for a nearby millisecond pulsar."
N_LIMIT = " The derivative is an upper limit, so the field and power are upper limits and the age a lower limit."
N_RANGE = "INFERRED: Distance (kpc) less, or plus, the published error."


def spin_notes(inferred, k, r, extra):
    for h, key, note in zip(SPIN, ("b_dipole", "age", "edot"), (N_B, N_AGE, N_EDOT)):
        if r[key] is not None:
            inferred[k + h] = note + extra


def tabs(lst):
    out = []
    rows, inferred = [], {}
    for r in lst["pulsars"]:
        g = gal_xyz(r)
        rows.append([r["name"], r["rank"], r["other"], r["cls"], r["confidence"], r["ly"], r["kpc"], r["basis"],
                     b(r["px"]), b(r["px_err"]), b(r["dm_kpc"]), b(r["ne2001_kpc"]), b(r["dm"]), r["l"], r["b"],
                     r["ra"], r["dec"], *g, b(r["period"]), b(r["pdot"]), b(r["b_dipole"]), b(r["age"]), b(r["edot"]),
                     r["binary"], r["assoc"], b(r["owner_rank"]), r["checked"], r["notes"], r["position_source"],
                     r["distance_source"], r["timing_source"], links_cell(r["links"])])
        k = r["name"] + "|"
        inferred[k + "Distance rank"] = N_RANK
        inferred[k + "Distance (ly)"] = N_LY
        for h in POSITION[:2]:
            inferred[k + h] = N_LB
        for h in XYZ:
            inferred[k + h] = N_XYZ
        if r["basis"] == "parallax":
            inferred[k + "Distance (kpc)"] = N_PX
        if "ecliptic" in r["notes"]:
            for h in POSITION[2:]:
                inferred[k + h] = N_ECL
        if r["cls"] == "millisecond pulsar":
            inferred[k + "Class"] = N_MSP
        spin_notes(inferred, k, r, N_OBSERVED)
    out.append(dict(tab=PULSAR_TAB, headers=PULSAR_HEADERS, rows=rows, inferred=inferred))
    rows, inferred = [], {}
    for r in lst["magnetars"]:
        g = gal_xyz(r) if r["ly"] is not None else ["", "", ""]
        rows.append([r["name"], b(r["rank"]), r["status"], b(r["ly"]), b(r["kpc"]), b(r["kpc_low"]), b(r["kpc_high"]),
                     r["basis"], r["l"], r["b"], r["ra"], r["dec"], *g, b(r["period"]), b(r["pdot"]),
                     r["pdot_is_limit"], b(r["b_dipole"]), b(r["age"]), b(r["edot"]), r["assoc"], b(r["owner_order"]),
                     r["checked"], r["notes"], r["position_source"], r["distance_source"], r["timing_source"],
                     links_cell(r["links"])])
        k = r["name"] + "|"
        for h in POSITION[:2]:
            inferred[k + h] = N_LB
        if r["ly"] is not None:
            inferred[k + "Distance rank"] = N_RANK
            inferred[k + "Distance (ly)"] = N_LY
            for h in XYZ:
                inferred[k + h] = N_XYZ
        for h, key in (("Distance low (kpc)", "kpc_low"), ("Distance high (kpc)", "kpc_high")):
            if r[key] is not None:
                inferred[k + h] = N_RANGE
        spin_notes(inferred, k, r, N_LIMIT if r["pdot_is_limit"] else "")
    out.append(dict(tab=MAGNETAR_TAB, headers=MAGNETAR_HEADERS, rows=rows, inferred=inferred))
    for t in out:
        assert all(len(r) == len(t["headers"]) for r in t["rows"]), t["tab"]
        assert len({r[0] for r in t["rows"]}) == len(t["rows"]), t["tab"]
    return out


def gal_xyz(r):
    return bursts.xyz(r["l"], r["b"], r["ly"])


def sp_column_rows(lst):
    p, m, read = lst["report"]["pulsars"], lst["report"]["magnetars"], lst["read"].upper()
    return [
        [f"{PULSAR_TAB}: the list, Distance (kpc), Distance basis, Parallax, the two DM distances, Dispersion "
         "measure, RA, Dec, Period, Period derivative, Binary, Associations, the source columns",
         f"The ATNF Pulsar Catalogue, version {p['atnf_version']} (Manchester et al. 2005, AJ 129, 1993; "
         "www.atnf.csiro.au/research/pulsar/psrcat), its own database file psrcat.db, read " + read + ": "
         f"{p['atnf_pulsars']} pulsars. The tab is every pulsar as near as the hundredth by the catalogue's "
         "best-estimate distance, which is its association or HI distance (DIST_A) where it has one, else 1/parallax "
         "where the parallax is over 3 sigma, else the YMW16 dispersion-measure distance (held inside association "
         f"limits where the catalogue has them). Left out: the catalogue's {p['provisional_excluded']} provisional "
         "entries (names ending _P) and the thermal X-ray neutron stars J1856-3754 and J0720-3125, as the owner's "
         f"file does. The owner's file (data/nearest_pulsars_and_magnetars/pulsars_catalogued_partial.json, "
         f"{p['owner_rows']} rows transcribed from spacecatalog.org) was checked against it: {p['kept']} rows kept, "
         f"{len(p['changed'])} with the distance changed, 1 dropped (PSR J1930+2441, which the secondary catalogue "
         f"puts at 203.8 ly and ATNF at 3.265 kpc), {len(p['added'])} added. Each row's Checked cell says which.",
         f"High for the {p['measured']} rows whose Distance confidence is 'measured'. LOW for the "
         f"{p['rows'] - p['measured']} 'model' rows: a dispersion-measure distance depends on a model of the "
         "Galaxy's electrons that is poor nearby, and the two models on the tab (YMW16, NE2001) differ by a factor "
         "of two to ten for these rows. The ranking among 'model' rows is the model's, not a measurement. A period "
         "derivative is the observed one",
         "data/nearest_pulsars_and_magnetars/research.py rebuilds list.json from research/psrcat_tar/psrcat.db; "
         "atnf.py reproduces the catalogue's distance rule"],
        [f"{PULSAR_TAB}, {MAGNETAR_TAB}: Distance rank, Distance (ly), Galactic l and b, X Y Z, Surface dipole "
         f"field, Characteristic age, Spin-down power. {PULSAR_TAB}: Distance (kpc) where the basis is 'parallax', "
         f"RA and Dec of a pulsar given in ecliptic coordinates, Class where 'millisecond pulsar'. {MAGNETAR_TAB}: "
         "Distance low and high",
         "INFERRED (orange). Light years: kpc x 3261.563777. l, b: RA and Dec through the ICRS-to-galactic rotation. "
         "X, Y, Z: distance x the unit vector toward (l, b), Sun at the origin. Field: 3.2e19 x sqrt(P x Pdot) G. "
         "Age: P / (2 Pdot). Power: 4 pi^2 x 1e45 g cm2 x Pdot / P^3. Parallax distance: 1 / parallax. 'millisecond "
         "pulsar': a period under 0.03 s. The functions are data/nearest_pulsars_and_magnetars/calculations.py, "
         "which reproduce all 1,634 derived values in the owner's files to a part in a million.",
         "The arithmetic is exact; the spin quantities are conventional dipole proxies (a 10 km star of 1e45 g cm2, "
         "braking by a dipole alone), not measurements, and a magnetar's derivative changes with its outbursts. "
         "Valid for a positive derivative only; an upper limit on the derivative makes the field and power upper "
         "limits and the age a lower limit (Derivative limit). 1E 161348-5055's 6.67 h modulation has none",
         "Recompute from the row's Distance (kpc), RA, Dec, Period and Period derivative"],
        [f"{MAGNETAR_TAB}: the list, Status, Distance (kpc), Distance basis, RA, Dec, Period, Period derivative, "
         "Association, the source columns",
         "The McGill Online Magnetar Catalog (Olausen & Kaspi 2014, ApJS 212, 6; "
         "www.physics.mcgill.ca/~pulsar/magnetar/main.html, its table TabO1.csv, last modified 17 Nov 2020), read "
         + read + ": all " + str(m["mcgill_rows"]) + " of its rows, through the owner's files "
         "(data/nearest_pulsars_and_magnetars/magnetars_confirmed.json, magnetar_like_pulsars.json, "
         "magnetars_candidates.json), which agree with it in every distance, period and derivative but the three "
         "distances the owner updated: XTE J1810-197 (Ding et al. 2020, arXiv:2008.06438), Swift J1818.0-1607 (Ding "
         "et al. 2024, arXiv:2406.04674) and SGR 1935+2154 (Zhou et al. 2020, arXiv:2005.03517), each abstract read "
         "that day. Four rows are not McGill's: 1E 161348-5055, SGR J1830-0645 and Swift J1555.2-5402 (the owner's "
         "file and the source it names; positions from SIMBAD) and PSR J1119-6127 (ATNF). Status is the owner's "
         "file's: Confirmed, Magnetar-like pulsar (a rotation-powered pulsar that has burst like a magnetar), "
         "Candidate, Disputed candidate.",
         "High for positions and timing. Medium for distances: most rest on an association with a supernova remnant "
         "or cluster and McGill's own are as of 2020; 'Approximate' marks a distance McGill flags with a tilde. LOW "
         "for 1E 161348-5055's distance and the timing of SGR J1830-0645 and Swift J1555.2-5402's derivative: the "
         "owner's file's values, their sources not opened or not showing them (Checked, Timing source). Seven rows "
         "have no distance and no rank",
         "data/nearest_pulsars_and_magnetars/research.py; research/mcgill_TabO1.csv; the row's Links"],
    ]


def sp_lines(plans, lst, n_orange):
    p, m = lst["report"]["pulsars"], lst["report"]["magnetars"]
    return [
        "",
        f"PULSAR AND MAGNETAR TABS ADDED, {DATE} (data/nearest_pulsars_and_magnetars/, log write_log.json).",
        "Why: a model of the nearest pulsars and of the magnetars, relative to the Solar System. "
        + "; ".join(f"{t['tab']}: {len(t['rows'])} rows in {len(t['headers'])} columns" for t in plans) + ".",
        "The lists are the owner's research files of 5 Dec 2026, checked against the ATNF Pulsar Catalogue 2.9.0 and "
        "the McGill Online Magnetar Catalog (validation.md). Distances are from the Sun, in light years and kpc.",
        f"Pulsars: {p['kept']} of the owner's {p['owner_rows']} rows kept, {len(p['changed'])} distances changed to "
        f"the catalogue's best estimate, 1 dropped, {len(p['added'])} added from the catalogue; {p['measured']} of "
        f"{p['rows']} distances are measured and the rest are dispersion-measure model values.",
        f"Magnetars: {m['rows']} rows, " + ", ".join(f"{n} {s}" for s, n in m["by_status"].items()) + f"; "
        f"{m['with_distance']} have a distance. Not on the tab: the seven proposed sources of arXiv:2609.26897 "
        "(no distance and no identified star), the owner's 72 pulsar candidates (no distance) and the six "
        "extragalactic flare events (events, four of them already on Magnetar Giant Flares).",
        f"Orange (inferred) cells: {n_orange}. Each cell's note gives the method. No Wikipedia-derived cell.",
    ]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    write = "write" in sys.argv[1:]
    lst = json.loads(LIST.read_text(encoding="utf-8"))
    plans = tabs(lst)
    PLAN.write_text(json.dumps(plans, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in plans:
        print(f"{p['tab']}: {len(p['rows'])} rows x {len(p['headers'])} columns; {len(p['inferred'])} orange cells")
    if not write:
        return
    gs, sid, api = sheets()
    meta = {s["properties"]["title"]: s["properties"] for s in
            api.get(spreadsheetId=sid, fields="sheets.properties").execute()["sheets"]}
    for p in plans:
        assert p["tab"] not in meta, f"{p['tab']} already exists"
    index, source, log = meta[AFTER]["index"], meta[SYS], {"at": now(), "tabs": {}}
    grey = {"style": "SOLID", "color": gs._hex_to_color(GREY_RULE)}
    n_orange = 0
    for n, p in enumerate(plans, 1):
        tab, headers, rows = p["tab"], p["headers"], p["rows"]
        nrows, ncols = len(rows) + 1, len(headers)
        last = f"{letter(ncols - 1)}{nrows}"
        res = api.batchUpdate(spreadsheetId=sid, body={"requests": [{"addSheet": {"properties": {
            "title": tab, "index": index + n,
            "gridProperties": {"rowCount": nrows, "columnCount": ncols, "frozenRowCount": 1,
                               "frozenColumnCount": 1}}}}]}).execute()
        tid = res["replies"][0]["addSheet"]["properties"]["sheetId"]
        gs.invalidate_cache(sid)
        api.batchUpdate(spreadsheetId=sid, body={"requests": [
            {"copyPaste": {"source": gal.rng(source["sheetId"], 0, 1, 0, 1),
                           "destination": gal.rng(tid, 0, 1, 0, ncols), "pasteType": "PASTE_FORMAT"}}]}).execute()
        gs.update_cells(sid, {f"{q(tab)}!A1:{last}": [headers] + rows},
                        expect={f"{q(tab)}!A1": "", f"{q(tab)}!A2": "", f"{q(tab)}!{last}": ""})
        widths = [{"updateDimensionProperties": {
            "range": {"sheetId": tid, "dimension": "COLUMNS", "startIndex": i, "endIndex": i + 1},
            "properties": {"pixelSize": WIDE.get(h, 115)}, "fields": "pixelSize"}} for i, h in enumerate(headers)]
        api.batchUpdate(spreadsheetId=sid, body={"requests": widths + [
            {"updateBorders": {"range": gal.rng(tid, 1, nrows, 0, ncols), "top": grey, "bottom": grey, "left": grey,
                               "right": grey, "innerHorizontal": grey, "innerVertical": grey}},
            {"repeatCell": {"range": gal.rng(tid, 1, nrows, 0, ncols), "cell": {"userEnteredFormat": {
                "verticalAlignment": "TOP", "wrapStrategy": "CLIP"}},
                "fields": "userEnteredFormat.verticalAlignment,userEnteredFormat.wrapStrategy"}},
            {"setBasicFilter": {"filter": {"range": gal.rng(tid, 0, nrows, 0, ncols)}}},
        ]}).execute()
        orange, notes = bursts.mark_and_check(gs, api, sid, p)
        n_orange += orange
        log["tabs"][tab] = {"sheet_id": tid, "rows": len(rows), "cols": ncols, "orange": orange, "notes": notes}
        LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    log["sp_column_rows"] = gal.column_table_rows(gs, api, sid, meta, sp_column_rows(lst))
    log["sp_block"] = gal.append_rows(gs, api, sid, SP, sp_lines(plans, lst, n_orange))
    lv = api.values().get(spreadsheetId=sid, range=f"{q(LG)}!A1:A3000").execute().get("values", [])
    row = len(lv) + 2
    gs.update_cells(sid, {f"{q(LG)}!A{row}": [[
        f"PULSARS AND MAGNETARS ({DATE}): the tab '{PULSAR_TAB}' lists the pulsars nearest the Sun in the ATNF "
        f"Pulsar Catalogue, and '{MAGNETAR_TAB}' every confirmed magnetar with the catalogued candidates, in light "
        "years and kpc from the Sun. Distance confidence: 'measured' (a parallax, or a distance from an association "
        "or HI absorption) or 'model' (from the dispersion measure through a model of the Galaxy's electrons, which "
        "can be wrong by a factor of several nearby). Magnetar Status: Confirmed, Magnetar-like pulsar, Candidate, "
        "Disputed candidate; a row with no distance has no rank. Surface dipole field, Characteristic age and "
        "Spin-down power are conventional proxies computed from the period and its derivative. Orange cells are "
        f"computed. Sources on Sources & Provenance under 'PULSAR AND MAGNETAR TABS ADDED, {DATE}'."]]},
        expect={f"{q(LG)}!A{row}": ""})
    log["legend_row"] = row
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(sid)
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done:", json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    main()
