# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""December 2026 refresh, step 7: a Systems row for every host that is new to the workbook.

    python write_hosts.py          plan
    python write_hosts.py write

The hosts are the stars of the Gaia DR4 candidates and of the planets found since September, as agent S gathered
them from catalogues (agent_output/S.json: every field with its source). Rows go in before the tab's last row,
so every `$2:$N` lookup on the other tabs grows with them. Template: GJ 9404, a candidate-only host whose
luminosity and HZ text are typed. Galactic l/b and the direction of motion are computed (astropy) and orange,
as on every other row; a luminosity from R^2 T^4 is orange with its inputs.

Writes hosts_map.json: for each host key, the system and star a planet row should name, and the star's
luminosity and HZ bounds.
"""
import json
import math
import re
import sys

from common import DATE, ISO, OUT, SID, SY, gs, load_log, mb, props, save_log, tab
from fill import letter, q

PLAN = "write" not in sys.argv[1:]
HERE = OUT.parent if OUT.name == "agent_output" else OUT
S = json.loads((OUT / "S.json").read_text(encoding="utf-8"))
MAP = OUT.parent / "hosts_map.json"
TEMPLATE = "GJ 9404"
sys.path.insert(0, str(mb.ROOT / "data" / "unconfirmed_search" / "pack"))
import hz  # noqa: E402

LETTER = {"O": 0, "B": 10, "A": 20, "F": 30, "G": 40, "K": 50, "M": 60, "L": 70, "T": 80, "Y": 90}


def val(h, k):
    f = (h.get("fields") or {}).get(k) or {}
    v = f.get("value")
    return None if v in ("", None) else v


def src(h, k):
    return str(((h.get("fields") or {}).get(k) or {}).get("source") or "")


def short(s):
    for key, label in (("DR4", "Gaia DR4"), ("gaiadr4", "Gaia DR4"), ("DR3", "Gaia DR3"), ("gaiadr3", "Gaia DR3"),
                       ("SIMBAD", "SIMBAD"), ("simbad", "SIMBAD"), ("TIC", "TIC v8.2")):
        if key in s:
            return label
    return s[:40] or "?"


def sort_key(cls):
    c = str(cls or "").strip().lstrip("~")
    if not c:
        return ""
    if c[0] == "D" or "white dwarf" in c.lower():
        return 95
    m = re.match(r"(?:sd|esd|usd|d)?([OBAFGKMLTY])\s*(\d+(?:\.\d+)?)?", c)
    if not m:
        return ""
    k = LETTER[m.group(1)] + (float(m.group(2)) if m.group(2) else 5)
    return int(k) if k == int(k) else k


def kinematics(ra, dec, d_ly, pmra, pmdec, rv):
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    c = SkyCoord(ra=ra * u.deg, dec=dec * u.deg)
    out = {"l": round(c.galactic.l.deg, 2), "b": round(c.galactic.b.deg, 2), "mu": "", "v": "", "ml": "", "mb": ""}
    if pmra is None or pmdec is None:
        return out
    mu = math.hypot(pmra, pmdec) / 1000
    out["mu"] = round(mu, 3)
    if rv is None:
        return out
    g = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, distance=(d_ly / 3.26156) * u.pc, pm_ra_cosdec=pmra * u.mas / u.yr,
                 pm_dec=pmdec * u.mas / u.yr, radial_velocity=rv * u.km / u.s).galactic
    U, V, W = g.velocity.d_xyz.to(u.km / u.s).value
    s = math.sqrt(U * U + V * V + W * W)
    out.update(v=round(math.hypot(rv, 4.74047 * mu * d_ly / 3.26156), 2),
               ml=round(math.degrees(math.atan2(V, U)) % 360, 2), mb=round(math.degrees(math.asin(W / s)), 2))
    return out


def build(h):
    """(typed values by header, notes, orange headers, map entry) for one host."""
    name = h["proposed_system_name"]
    star = h.get("host_component") or name
    d, ra, dec = val(h, "distance_ly"), val(h, "ra_deg"), val(h, "dec_deg")
    lum, teff, cls = val(h, "luminosity_lsun"), val(h, "teff_k"), val(h, "sp_type")
    k = kinematics(ra, dec, d, val(h, "pmra_masyr"), val(h, "pmdec_masyr"), val(h, "rv_kms"))
    n_stars = int(h.get("stars_in_system") or 1)
    comps = h.get("companions") or []
    stars_text = ""
    if n_stars > 1:
        lines = [f"{star}: {cls or 'class unknown'} (host of the candidate)"]
        lines += [f"{c.get('name')}: ({c.get('separation') or 'separation not on file'}; {c.get('source') or '?'})"
                  for c in comps if c.get("name") and c.get("name") != star]
        stars_text = "\n".join(lines)
    b = hz.bounds(lum, teff) if lum and teff and sort_key(cls) != 95 else None
    rv_s, pm_s = short(src(h, "rv_kms")), short(src(h, "pmra_masyr"))
    has_rv = val(h, "rv_kms") is not None
    gid = val(h, "gaia_dr3_source_id")
    v = {
        "System / Host": name, "Distance (ly)": round(d, 2), "Stars in system": n_stars, "System stars": stars_text,
        "Confirmed planets": 0, "Host mass (M-sun)": val(h, "mass_msun") or "", "Stellar Class": cls or "",
        "Class (sort key)": sort_key(cls), "Effective temp (K)": teff or "", "Age (Gyr)": val(h, "age_gyr") or "",
        "Metallicity [Fe/H]": val(h, "feh") if val(h, "feh") is not None else "",
        "Host luminosity (L-sun)": lum or "",
        "HZ distance": f"{b[0]:.3f} - {b[3]:.3f}\n(conservative: {b[1]:.3f} - {b[2]:.3f})" if b else "",
        "Planets in HZ": 0, "HZ planet names": "—",
        "Radial velocity (km/s)": val(h, "rv_kms") if has_rv else "",
        "Proper motion in RA, μα·cos δ (mas/yr)": val(h, "pmra_masyr") if val(h, "pmra_masyr") is not None else "",
        "Proper motion in Dec, μδ (mas/yr)": val(h, "pmdec_masyr") if val(h, "pmdec_masyr") is not None else "",
        "Total proper motion, μ (arcsec/yr)": k["mu"], "Space velocity (km/s)": k["v"],
        "Galactic longitude l (deg)": k["l"], "Galactic latitude b (deg)": k["b"],
        "Motion toward l (deg, heliocentric)": k["ml"], "Motion toward b (deg, heliocentric)": k["mb"],
        "Kinematics source": (f"RV: {rv_s}; PM: {pm_s}" if has_rv else f"PM: {pm_s}; no RV"),
        "Gaia DR3 source_id": str(gid) if gid else "", "Planet-host star": star, "Planet-host class": cls or "",
        "RA (deg, ICRS)": ra, "Dec (deg, ICRS)": dec, "SIMBAD main_id": val(h, "simbad_main_id") or "",
        "Existence": "confirmed: " + ", ".join(x for x, ok in (("SIMBAD", val(h, "simbad_main_id")), ("Gaia DR3", gid)) if ok),
        "Kinematics refs": (f"RV: {rv_s}; PM: {pm_s}" if has_rv else f"PM: {pm_s}"),
    }
    notes, orange = {}, []
    f_l = (h.get("fields") or {}).get("luminosity_lsun") or {}
    if lum:
        if f_l.get("inferred"):
            notes["Host luminosity (L-sun)"] = f"INFERRED, not looked up ({DATE}): {f_l.get('source')}"
            orange.append("Host luminosity (L-sun)")
        else:
            notes["Host luminosity (L-sun)"] = f"SOURCE ({DATE}): {f_l.get('source')}"
    if b:
        notes["HZ distance"] = ("TYPED, not looked up: Kopparapu et al. 2013 bounds from this row's Teff and luminosity, "
                                "computed with the column's own recipe (data/unconfirmed_search/pack/hz.py), "
                                f"{DATE}.")
    for key, hd in (("mass_msun", "Host mass (M-sun)"), ("teff_k", "Effective temp (K)"), ("sp_type", "Stellar Class"),
                    ("distance_ly", "Distance (ly)")):
        if val(h, key) is not None:
            f = h["fields"][key]
            notes.setdefault(hd, ("INFERRED: " if f.get("inferred") else f"SOURCE ({DATE}): ") + str(f.get("source")))
            if f.get("inferred"):
                orange.append(hd)
    if n_stars > 1 or h.get("multiplicity_notes"):
        notes["Stars in system"] = (f"{DATE}: {h.get('multiplicity_notes') or ''} Companions are named in 'System stars'; "
                                    "none has a Multi-stars row yet.").strip()
    entry = {"system": name, "star": star, "lum": lum, "teff": teff, "cls": cls, "distance_ly": round(d, 2),
             "hz": list(b) if b else None, "new": True}
    return v, notes, orange, entry


def main():
    log = load_log()
    assert "notes" in log and "hosts" not in log
    sy = tab(SY)
    on_file = {x[0] for x in sy.v[1:] if x}
    hosts, hmap, skipped = [], {}, []
    for h in S["hosts"]:
        key = str(h["key"])
        if not h.get("new_systems_row"):
            ex = h.get("existing_system_on_file")
            hmap[key] = {"system": ex, "star": h.get("host_component") or ex, "lum": val(h, "luminosity_lsun"),
                         "teff": val(h, "teff_k"), "cls": val(h, "sp_type"), "distance_ly": val(h, "distance_ly"),
                         "new": False}
            lum, teff = hmap[key]["lum"], hmap[key]["teff"]
            hmap[key]["hz"] = list(hz.bounds(lum, teff)) if lum and teff else None
            continue
        # A brown dwarf is a planet under the model's rule, so it cannot be a host row: held, with its candidate.
        if any("brown dwarf by SIMBAD" in str(f) for f in h.get("flags") or []):
            skipped.append((key, h.get("proposed_system_name"), "host is a brown dwarf: held"))
            continue
        # A candidate round a secondary: the row is that star's own (its class, mass and light), named for it,
        # with the primary named in 'System stars'. S proposed the primary's name over the secondary's data.
        comp = str(h.get("host_component") or "")
        if comp in ("B", "C"):
            h["proposed_system_name"] = f"{h['proposed_system_name']} {comp}"
        elif comp.startswith("secondary"):
            own = [f for f in h.get("flags") or [] if "own name is" in str(f)]
            h["proposed_system_name"] = (own[0].split("own name is")[1].strip() if own else
                                         str(h.get("v2_host_name") or h["proposed_system_name"] + " B"))
        h["host_component"] = h["proposed_system_name"]
        if val(h, "distance_ly") is None or val(h, "ra_deg") is None:
            skipped.append((key, h.get("proposed_system_name"), "no distance or position"))
            continue
        if val(h, "distance_ly") > 100:
            skipped.append((key, h.get("proposed_system_name"), f"beyond 100 ly: {val(h, 'distance_ly')}"))
            continue
        assert h["proposed_system_name"] not in on_file, h["proposed_system_name"]
        v, notes, orange, entry = build(h)
        hosts.append((key, v, notes, orange))
        hmap[key] = entry
    names = [v["System / Host"] for _, v, _, _ in hosts]
    assert len(set(names)) == len(names), [n for n in names if names.count(n) > 1]
    hosts.sort(key=lambda x: x[1]["Distance (ly)"])
    n = len(hosts)
    print(f"{n} new Systems rows; {sum(1 for e in hmap.values() if not e['new'])} hosts in systems on file; "
          f"skipped: {skipped}")
    for key, v, notes, orange in hosts:
        print(f"  {v['System / Host'][:26]:26} {v['Distance (ly)']:6} ly  {str(v['Stellar Class'])[:10]:10} key {v['Class (sort key)']!s:5} "
              f"M {v['Host mass (M-sun)']!s:6} T {v['Effective temp (K)']!s:7} L {v['Host luminosity (L-sun)']!s:9} "
              f"stars {v['Stars in system']} RV {v['Radial velocity (km/s)']!s:8} orange {[o[:8] for o in orange]}")
    for key, e in hmap.items():
        if not e["new"]:
            print(f"  ON FILE: {key} -> system {e['system']!r}, star {e['star']!r}")
            assert e["system"] in on_file, e
    MAP.write_text(json.dumps(hmap, indent=1, ensure_ascii=False), encoding="utf-8")
    if PLAN:
        print("PLAN only.")
        return

    api, sid = mb.API, props()[SY]["sheetId"]
    ncol = len(sy.h)
    last = sy.last_data_row()
    at = last - 1                                   # 0-based index of the last row: insert before it
    last_name = sy.row(last)["System / Host"]
    api.batchUpdate(spreadsheetId=SID, body={"requests": [{"insertDimension": {"range": {
        "sheetId": sid, "dimension": "ROWS", "startIndex": at, "endIndex": at + n}, "inheritFromBefore": True}}]}).execute()
    gs.invalidate_cache(SID)
    sy = tab(SY)
    t = sy.find(TEMPLATE)
    assert sy.row(last + n)["System / Host"] == last_name
    api.batchUpdate(spreadsheetId=SID, body={"requests": [{"copyPaste": {
        "source": {"sheetId": sid, "startRowIndex": t - 1, "endRowIndex": t, "startColumnIndex": 0, "endColumnIndex": ncol},
        "destination": {"sheetId": sid, "startRowIndex": at, "endRowIndex": at + n, "startColumnIndex": 0, "endColumnIndex": ncol},
        "pasteType": "PASTE_NORMAL"}}]}).execute()
    typed = [h for h in sy.h if not str(sy.formula(t, h)).startswith("=")]
    upd, exp, note_cells, boxes, rows = {}, {}, {}, [], {}
    for k, (key, v, notes, orange) in enumerate(hosts):
        r = at + 1 + k
        exp[sy.a1("System / Host", r)] = TEMPLATE
        for h in typed:
            upd[sy.a1(h, r)] = v.get(h, "")
        for h, text in notes.items():
            note_cells[sy.a1(h, r)] = text
        boxes += [sy.a1(h, r) for h in orange]
        rows[v["System / Host"]] = r
    gs.update_cells(SID, upd, expect=exp)
    gs.set_note(SID, note_cells)
    if boxes:
        gs.set_border(SID, boxes, gs.INFERRED_BORDER)
    log["hosts"] = {"date": ISO, "rows": rows, "skipped": skipped,
                    "title": gs.rename_workbook(None, gs.versioned_title())}
    save_log(log)
    gs.invalidate_cache(SID)
    print("written:", n, "rows at", at + 1, "to", at + n, log["hosts"]["title"])


if __name__ == "__main__":
    main()
