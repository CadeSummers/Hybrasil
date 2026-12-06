# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check the owner's pulsar and magnetar files against their catalogues, and write list.json.

    python data/nearest_pulsars_and_magnetars/research.py

Pulsars: the ATNF Pulsar Catalogue's own database (`atnf.py`), ranked by its best-estimate
distance. Magnetars: the McGill Online Magnetar Catalog's table (`research/mcgill_TabO1.csv`),
the owner's files for what McGill lacks, and the papers behind each distance the owner
updated (`research/arxiv_abstracts.json`). `build.py` writes the two tabs from list.json;
validation.md says what the check found.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import atnf  # noqa: E402
import calculations as calc  # noqa: E402

READ = "5 Dec 2026"
N_PULSARS = 100
ATNF_URL = "https://www.atnf.csiro.au/research/pulsar/psrcat/"
MCGILL_URL = "https://www.physics.mcgill.ca/~pulsar/magnetar/main.html"
MSP_PERIOD_S = 0.03
# The owner's file leaves these out, and so does the tab: a thermal X-ray source with no
# radio pulsar, and ATNF's provisional entries (names ending _P).
EXCLUDED = {"J1856-3754": "a thermal X-ray neutron star with no radio pulsar, left out by the owner's file",
            "J0720-3125": "the same kind of source as J1856-3754 (RX J0720.4-3125), left out by the same rule"}


def load(name):
    return json.loads((HERE / f"{name}.json").read_text(encoding="utf-8"))


def sig(x, n=6):
    from math import floor, log10
    return 0 if not x else round(x, n - 1 - int(floor(log10(abs(x)))))


def references():
    """ATNF's reference codes, as short citations."""
    text = (HERE / "research" / "psrcat_tar" / "psrcat_ref").read_text(encoding="utf-8", errors="replace")
    out = {}
    for entry in text.split("***")[1:]:
        code, _, rest = entry.partition(":")
        code = code.split()[0]
        rest = re.sub(r"\s+", " ", rest).strip()
        m = re.search(r",\s*((?:19|20)\d\d[a-z]?\.)", rest)
        if m and m.start() > 60:
            rest = rest[:rest.index(",")] + " et al., " + rest[m.start(1):]
        out[code] = rest
    return out


def cite(refs, code):
    if not code:
        return "ATNF Pulsar Catalogue 2.9.0"
    return f"ATNF Pulsar Catalogue 2.9.0, its reference {code}: {refs.get(code, 'not in its reference list')}"


def pulsars():
    version, psrs = atnf.load()
    assert version == "2.9.0", version
    refs = references()
    ranked = []
    for p in psrs:
        name = p["PSRJ"][0]
        d = atnf.best_distance(p)
        if d is None or name.endswith("_P") or name in EXCLUDED or atnf.position(p) is None:
            continue
        ranked.append((d[0], name, d, p))
    ranked.sort(key=lambda x: (x[0], x[1]))
    full_rank = {name: i + 1 for i, (_, name, _, _) in enumerate(ranked)}
    owner = {r["name"].replace("PSR ", ""): r for r in load("pulsars_catalogued_partial")}
    by_name = {n: p for p in psrs for n in atnf.names(p)}
    rows = []
    cut = ranked[N_PULSARS - 1][0]              # every pulsar as near as the hundredth: ties stay
    for i, (kpc, name, (_, basis, ref), p) in enumerate([x for x in ranked if x[0] <= cut], 1):
        ra, dec, pos_ref, pos_how = atnf.position(p)
        ly = sig(kpc * calc.LY_PER_KPC)
        g = calc.geometry(ra, dec, ly)
        period, pdot = atnf.spin(p)
        s = calc.spin(period, pdot) if period else {}
        types = p.get("TYPE", ("",))[0]
        cls = "rotating radio transient" if "RRAT" in types else \
            "millisecond pulsar" if period and period < MSP_PERIOD_S else "pulsar"
        binary = ""
        if "BINARY" in p:
            comp = p.get("BINCOMP", ("",))[0]
            comp = re.sub(r"\[.*?\]", "", comp)
            model = p["BINARY"][0]
            binary = "binary" + (f", companion type {comp}" if comp else "") +                      (" (no orbit model in ATNF)" if model == "?" else f" (ATNF model {model})")
        measured = basis in ("parallax", "association or HI (DIST_A)")
        o = owner.get(name) or next((owner[n] for n in atnf.names(p) if n in owner), None)
        if o is None:
            checked = "ADDED: not in the owner's file, whose secondary catalogue leaves it out or ranks it farther. " \
                      f"ATNF 2.9.0 ranks it here by its best-estimate distance (read {READ})."
        elif abs(o["distance_kpc"] - kpc) <= 0.005 * kpc:
            checked = f"Agrees with ATNF 2.9.0 in distance (read {READ}). The owner's file ranks it {o['snapshot_rank']}."
        else:
            px = atnf.num(p, "PX")
            why = f", which is 1 / ATNF's parallax of {px:g} mas" if px and abs(1 / px - o["distance_kpc"]) < 0.002 else ""
            checked = f"DISTANCE CHANGED: the owner's file has {o['distance_kpc']:.4g} kpc{why}; ATNF 2.9.0's best " \
                      f"estimate is {kpc:.4g} kpc ({basis}). The owner's file ranks it {o['snapshot_rank']}."
        notes = []
        if not measured:
            notes.append("MODEL DISTANCE: from the dispersion measure through the YMW16 electron-density model, not "
                         "measured. The NE2001 model gives " +
                         (f"{atnf.num(p, 'DIST_DM1'):g} kpc." if atnf.num(p, "DIST_DM1") is not None else "no value."))
        if "RAJ" not in p:
            notes.append(f"Position from ATNF's {pos_how}.")
        elif len(p["RAJ"][0].split(":")) < 3 or len(p["DECJ"][0].split(":")) < 3:
            notes.append(f"Position known only to ATNF's {pos_how}.")
        rows.append(dict(
            name="PSR " + name, rank=i, other="PSR " + p["PSRB"][0] if "PSRB" in p else "", cls=cls,
            confidence="measured" if measured else "model", ly=ly, kpc=sig(kpc, 5), basis=basis,
            px=atnf.num(p, "PX"), px_err=p["PX"][1] if "PX" in p else None,
            dm_kpc=atnf.num(p, "DIST_DM"), ne2001_kpc=atnf.num(p, "DIST_DM1"), dm=atnf.num(p, "DM"),
            l=sig(g["galactic_l_deg"], 7), b=sig(g["galactic_b_deg"], 6), ra=sig(ra, 9), dec=sig(dec, 8),
            period=period and sig(period, 10), pdot=pdot and sig(pdot, 5),
            b_dipole=s.get("b_dipole_g") and sig(s["b_dipole_g"], 4),
            age=s.get("characteristic_age_yr") and sig(s["characteristic_age_yr"], 4),
            edot=s.get("spin_down_erg_s") and sig(s["spin_down_erg_s"], 4),
            binary=binary, assoc=", ".join(x for x in re.sub(r"\[.*?\]", "", p.get("ASSOC", ("",))[0]).split(",")
                            if x and not x.endswith(":")),
            owner_rank=o["snapshot_rank"] if o else None, checked=checked, notes=" ".join(notes),
            position_source=cite(refs, pos_ref), distance_source=cite(refs, ref),
            timing_source=cite(refs, (p.get("P0") or p.get("F0") or ("", None, None))[2]),
            links=[["ATNF Pulsar Catalogue", ATNF_URL]],
        ))
    dropped = []
    for n, o in owner.items():
        if not any(r["name"] == "PSR " + n for r in rows):
            p = by_name[n]
            d = atnf.best_distance(p)
            dropped.append(dict(name=o["name"], owner_rank=o["snapshot_rank"], owner_kpc=o["distance_kpc"],
                                atnf_kpc=d[0], atnf_basis=d[1], atnf_rank=full_rank.get(p["PSRJ"][0])))
    report = dict(atnf_version=version, atnf_pulsars=len(psrs), ranked=len(ranked),
                  provisional_excluded=sum(1 for p in psrs if p["PSRJ"][0].endswith("_P")),
                  owner_rows=len(owner), kept=sum(1 for r in rows if r["owner_rank"]),
                  added=[r["name"] for r in rows if not r["owner_rank"]],
                  changed=[r["name"] for r in rows if r["checked"].startswith("DISTANCE CHANGED")],
                  dropped=dropped, rows=len(rows), cut_kpc=cut, excluded=EXCLUDED, measured=sum(1 for r in rows if r["confidence"] == "measured"))
    return rows, report


# Distances the owner's files take from somewhere other than McGill, each checked on the day.
DISTANCES = {
    "XTE J1810-197": dict(kpc=2.5, low=2.2, high=2.9, basis="VLBA parallax, 0.40 ± 0.05 mas",
                          source="Ding et al. 2020, MNRAS 498, 3736, arXiv:2008.06438 (abstract read " + READ + "): "
                                 "2.5 (+0.4, −0.3) kpc. McGill lists 3.5 kpc.",
                          link=["Ding et al. 2020", "https://arxiv.org/abs/2008.06438"]),
    "Swift J1818.0-1607": dict(kpc=9.4, low=7.8, high=11.4, basis="VLBA parallax, 0.12 ± 0.02 mas",
                               source="Ding et al. 2024, arXiv:2406.04674 (abstract read " + READ + "): 9.4 (+2.0, "
                                      "−1.6) kpc. The owner's file cites doi:10.1051/0004-6361/202659815 (Chrimes et "
                                      "al. 2026, not opened: the publisher refuses automated readers) and a lower "
                                      "error of 1.4, which was not found. McGill lists about 4.8 kpc.",
                               link=["Ding et al. 2024", "https://arxiv.org/abs/2406.04674"]),
    "SGR 1935+2154": dict(kpc=6.6, low=5.9, high=7.3, basis="Kinematic distance of the clouds supernova remnant G57.2+0.8 is striking",
                          source="Zhou et al. 2020, arXiv:2005.03517 (abstract read " + READ + "): 6.6 ± 0.7 kpc. "
                                 "McGill lists none. The owner's file cites a table at academic.oup.com, not opened.",
                          link=["Zhou et al. 2020", "https://arxiv.org/abs/2005.03517"]),
    "1E 161348-5055": dict(kpc=3.3, low=None, high=None, basis="The supernova remnant RCW 103's distance",
                           source="The owner's file, citing D'Aì et al. 2016 (doi:10.1093/mnras/stw2023), NOT OPENED: "
                                  "the publisher refuses automated readers. Not in McGill's table or ATNF.",
                           link=["D'Aì et al. 2016", "https://doi.org/10.1093/mnras/stw2023"]),
    "PSR J1119-6127": dict(kpc=8.4, low=None, high=None, basis="The supernova remnant G292.2−0.5's distance",
                           source="ATNF Pulsar Catalogue 2.9.0 (DIST_A, its reference cmc04), the owner's file's value.",
                           link=["ATNF Pulsar Catalogue", ATNF_URL]),
}
STATUS = {"confirmed magnetar in literature": "Confirmed",
          "confirmed rotation-powered pulsar with magnetar-like bursts": "Magnetar-like pulsar",
          "historical magnetar candidate": "Candidate", "disputed candidate": "Disputed candidate"}
TIMING_OTHER = {
    "SGR J1830-0645": "The owner's file, citing the NICER note of 12 Nov 2020; the address answers, the values were not found on it.",
    "Swift J1555.2-5402": "GCN Circular 30126 (read " + READ + ") gives the 3.86 s period; the derivative is the owner's file's.",
    "1E 161348-5055": "The owner's file: a 6.67 h modulation, which may not be the spin; no derivative, so no spin quantities.",
    "PSR J1119-6127": "ATNF Pulsar Catalogue 2.9.0 (0.407963 s, 4.02e-12), which the owner's file matches.",
}


def magnetars():
    mcgill = {re.sub(r"[^0-9a-z+\-]", "", r["Name"].lower()): r
              for r in csv.DictReader(open(HERE / "research" / "mcgill_TabO1.csv", encoding="utf-8"))}
    sesame = json.loads((HERE / "research" / "sesame_positions.json").read_text())
    j1119 = next(p for p in atnf.load()[1] if p["PSRJ"][0] == "J1119-6127")
    proposed = []
    rows = []
    for fname in ("magnetars_confirmed", "magnetar_like_pulsars", "magnetars_candidates"):
        for o in load(fname):
            if o["status"].startswith("proposed"):
                proposed.append(o["name"])
                continue
            name = o["name"]
            m = mcgill.get(re.sub(r"[^0-9a-z+\-]", "", name.lower()))
            links = [["McGill Online Magnetar Catalog", MCGILL_URL]] if m else []
            diffs = []
            if m:
                ra = atnf.sexagesimal(m["RA"].strip().replace(" ", ":"), True)
                dec = atnf.sexagesimal(m["Decl"].strip().replace(" ", ":"), False)
                position_source = f"McGill Online Magnetar Catalog, Table 1 (its reference {m['Ref_Pos']})"
                period, pdot = (float(m[k]) if m[k] else None for k in ("Period", "Pdot"))
                limit = m["Pdot_lim"].strip() == "<"
                timing_source = f"McGill Online Magnetar Catalog (its reference {m['Ref_Time']})" if period else ""
                assoc = m["Assoc"]
                for label, mine, theirs in (("period", o.get("period_s"), period), ("derivative", o.get("pdot_s_s"), pdot)):
                    if (mine is None) != (theirs is None) or (mine and abs(mine - theirs) > 0.01 * abs(theirs)):
                        diffs.append(f"{label} {mine} against McGill's {theirs}")
            else:
                if name == "PSR J1119-6127":
                    ra, dec = atnf.position(j1119)[:2]
                    position_source = "ATNF Pulsar Catalogue 2.9.0"
                    links = [["ATNF Pulsar Catalogue", ATNF_URL]]
                else:
                    s = sesame[name]
                    ra, dec = s["ra"], s["dec"]
                    position_source = f"SIMBAD ({s['simbad_name']}), through the CfA Sesame resolver, {READ}. The " \
                                      f"owner's file had an approximate {o['ra_deg']:.4g}, {o['dec_deg']:.4g}."
                period, pdot, limit = o.get("period_s"), o.get("pdot_s_s"), o.get("pdot_limit") == "upper"
                timing_source, assoc = TIMING_OTHER[name], ""
            d = DISTANCES.get(name)
            if d:
                kpc, low, high, basis, distance_source = d["kpc"], d["low"], d["high"], d["basis"], d["source"]
                links.append(d["link"])
            elif m and m["Dist"]:
                kpc = float(m["Dist"])
                low = kpc - float(m["Dist_EDn"]) if m["Dist_EDn"] else None
                high = kpc + float(m["Dist_EUp"]) if m["Dist_EUp"] else None
                basis = ("Approximate: " if m["Dist_lim"].strip() == "~" else "") + \
                        (f"association with {assoc}" if assoc else "as McGill adopts it")
                distance_source = f"McGill Online Magnetar Catalog (its reference {m['Ref_Dist']})"
            else:
                kpc = low = high = None
                basis, distance_source = "No distance adopted", ""
            assert kpc == o.get("distance_kpc"), (name, kpc, o.get("distance_kpc"))
            status = STATUS[o["status"]]
            if not m and name not in ("PSR J1119-6127",):
                checked = f"NOT IN McGILL's table (last modified 17 Nov 2020) or ATNF 2.9.0: the row rests on the " \
                          f"owner's file and the sources named. Position replaced with SIMBAD's ({READ})."
            elif name == "PSR J1119-6127":
                checked = f"Agrees with ATNF 2.9.0 in distance, period and derivative (read {READ}). Not a McGill row."
            elif d:
                checked = f"Position and timing agree with McGill (read {READ}). The distance is not McGill's: see " \
                          "Distance source, whose abstract gives the value."
            else:
                checked = f"Agrees with the McGill catalogue in distance, position, period and derivative (read {READ})."
            if diffs:
                checked += " DIFFERS: " + "; ".join(diffs) + "."
            if o.get("additional_source_url") and not d:
                links.append(["The owner's file's second source", o["additional_source_url"]])
            ly = sig(kpc * calc.LY_PER_KPC) if kpc else None
            g = calc.geometry(ra, dec, ly)
            spin_ok = period and not o.get("skip_spin") and name != "1E 161348-5055"
            s = calc.spin(period, pdot, limit) if spin_ok else {}
            rows.append(dict(
                name=name, status=status, ly=ly, kpc=kpc, kpc_low=low and sig(low, 4), kpc_high=high and sig(high, 4),
                basis=basis, l=sig(g["galactic_l_deg"], 7), b=sig(g["galactic_b_deg"], 6), ra=sig(ra, 9), dec=sig(dec, 8),
                period=period, pdot=pdot, pdot_is_limit="upper limit" if limit and pdot else "",
                b_dipole=s.get("b_dipole_g") and sig(s["b_dipole_g"], 4),
                age=s.get("characteristic_age_yr") and sig(s["characteristic_age_yr"], 4),
                edot=s.get("spin_down_erg_s") and sig(s["spin_down_erg_s"], 4),
                assoc=assoc, owner_order=o.get("adopted_distance_order"), checked=checked, notes=o.get("notes") or "",
                position_source=position_source, distance_source=distance_source, timing_source=timing_source,
                links=links))
    rows.sort(key=lambda r: (r["kpc"] is None, r["kpc"] or 0, r["name"]))
    n = 0
    for r in rows:
        n += 1
        r["rank"] = n if r["kpc"] is not None else None
    in_mcgill = {re.sub(r"[^0-9a-z+\-]", "", r["name"].lower()) for r in rows}
    report = dict(rows=len(rows), by_status={s: sum(1 for r in rows if r["status"] == s) for s in STATUS.values()},
                  with_distance=sum(1 for r in rows if r["kpc"] is not None),
                  mcgill_rows=len(mcgill), mcgill_missing=[k for k in mcgill if k not in in_mcgill],
                  proposed_left_out=proposed)
    return rows, report


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p, pr = pulsars()
    m, mr = magnetars()
    out = dict(read=READ, pulsars=p, magnetars=m, report=dict(pulsars=pr, magnetars=mr))
    (HERE / "list.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out["report"], indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
