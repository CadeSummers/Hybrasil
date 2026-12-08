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


def motion(refs, p, ra, dec, kpc):
    """A row's proper-motion fields, from ATNF pulsar `p` (None: no ATNF entry). Speeds need a distance."""
    pm = atnf.proper_motion(p) if p else None
    if not pm:
        return dict(pmra=None, pmra_err=None, pmdec=None, pmdec_err=None, pm_ecliptic=False, pm_source="",
                    vt=None, vx=None, vy=None, vz=None)
    t = calc.transverse(ra, dec, pm["pmra"], pm["pmdec"], kpc) if kpc else {}
    r = (lambda v: round(v, 4)) if pm["ecliptic"] else (lambda v: v)
    return dict(pmra=r(pm["pmra"]), pmra_err=pm["pmra_err"] and sig(pm["pmra_err"], 2), pmdec=r(pm["pmdec"]),
                pmdec_err=pm["pmdec_err"] and sig(pm["pmdec_err"], 2), pm_ecliptic=pm["ecliptic"],
                pm_source="; ".join(cite(refs, c) for c in pm["refs"]) or cite(refs, None),
                vt=t and sig(t["speed_km_s"], 4), vx=t and sig(t["vx_km_s"], 4), vy=t and sig(t["vy_km_s"], 4),
                vz=t and sig(t["vz_km_s"], 4))


def pulsar_row(refs, p, d, rank, checked, owner_rank=None):
    """One pulsar-tab row from ATNF pulsar `p` at distance `d` = (kpc, basis, reference)."""
    kpc, basis, ref = d
    name = p["PSRJ"][0]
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
    notes = []
    if not measured:
        notes.append("MODEL DISTANCE: from the dispersion measure through the YMW16 electron-density model, not "
                     "measured. The NE2001 model gives " +
                     (f"{atnf.num(p, 'DIST_DM1'):g} kpc." if atnf.num(p, "DIST_DM1") is not None else "no value."))
    if "RAJ" not in p:
        notes.append(f"Position from ATNF's {pos_how}.")
    elif len(p["RAJ"][0].split(":")) < 3 or len(p["DECJ"][0].split(":")) < 3:
        notes.append(f"Position known only to ATNF's {pos_how}.")
    return dict(
        name="PSR " + name, rank=rank, other="PSR " + p["PSRB"][0] if "PSRB" in p else "", cls=cls,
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
        owner_rank=owner_rank, checked=checked, notes=" ".join(notes),
        position_source=cite(refs, pos_ref), distance_source=cite(refs, ref),
        timing_source=cite(refs, (p.get("P0") or p.get("F0") or ("", None, None))[2]),
        links=[["ATNF Pulsar Catalogue", ATNF_URL]],
        **motion(refs, p, ra, dec, kpc),
    )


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
    for i, (kpc, name, d, p) in enumerate([x for x in ranked if x[0] <= cut], 1):
        basis = d[1]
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
        rows.append(pulsar_row(refs, p, (kpc, basis, d[2]), i, checked, o["snapshot_rank"] if o else None))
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
                  with_pm=sum(1 for r in rows if r["pmra"] is not None),
                  pm_ecliptic=sum(1 for r in rows if r["pm_ecliptic"]),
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
# A distance for the magnetars that have none (the owner's rule, 6 Dec 2026): the distance a paper
# on that source assumes, the most recent that states one; where no paper states any, the median
# of the confirmed Milky Way magnetars on the tab (`MEDIAN`). Each paper was opened on 6 Dec 2026
# and the sentence quoted is its own. An assumed row has no rank and is drawn only behind a switch.
ASSUMED_READ = "6 Dec 2026"
MAGELLANIC = {"SGR 0526-66", "CXOU J010043.1-721134"}
MEDIAN = "median"
ASSUMED = {
    "AX J1818.8-1559": dict(
        kpc=10.0, basis="Assumed: 10 kpc, a reference value its paper adopts",
        source="Mereghetti et al. 2012, A&A, arXiv:1208.0249 (full text searched " + ASSUMED_READ + "): 'The source "
               "distance is unknown, but considering its location in the direction of the Galactic center region "
               "and the large absorption, we assume in the following a reference value of 10 kpc.'",
        link=["Mereghetti et al. 2012", "https://arxiv.org/abs/1208.0249"]),
    "SGR 0755-2933": dict(
        kpc=3.5, basis="Assumed: 3.5 kpc, the distance of a star that may not be the burst's source",
        source="Doroshenko et al. 2021, A&A 647, A165, arXiv:2101.10834 (full text searched " + ASSUMED_READ + "): "
               "the Gaia parallax of the Be star CPD-29 2176 (2SXPS J075542.5-293353) 'allows to estimate the "
               "distance to the source at 3.5(2) kpc', and 'this object is likely not the counterpart to the burst "
               "detected by BAT'. Sherman et al. 2024 (arXiv:2404.05135) use 3.5 ± 0.2 kpc for the SGR and call the "
               "association 'tenuous'. Richardson et al. 2023 (arXiv:2302.00027) put the star at 3.36 ± 0.16 kpc. So "
               "this is a distance to a star in the burst's error circle, not to a magnetar.",
        link=["Doroshenko et al. 2021", "https://arxiv.org/abs/2101.10834"]),
    "SGR 1801-23": dict(
        kpc=MEDIAN,
        source="No paper states a distance. Cline et al. 2000 (ApJ, arXiv:astro-ph/9909054, full text searched "
               + ASSUMED_READ + ") localise it to a 3.8 degree long error box 'in the direction of the Galactic "
               "center' and give no figure in kpc.",
        link=["Cline et al. 2000", "https://arxiv.org/abs/astro-ph/9909054"]),
    "SGR 1808-20": dict(
        kpc=MEDIAN,
        source="No paper states a distance. GCN Circular 2351 (Lamb et al. 2003, read " + ASSUMED_READ + ") gives "
               "none; Sherman et al. 2024 (arXiv:2404.05135) say 'a magnetar distance measure and more tightly "
               "constrained position are necessary'.",
        link=["GCN Circular 2351", "https://gcn.nasa.gov/circulars/2351"]),
    "SGR 1833-0832": dict(
        kpc=10.0, basis="Assumed: 10 kpc, which its paper calls arbitrary",
        source="Esposito et al. 2011, MNRAS 416, 205, arXiv:1105.1323 (full text searched " + ASSUMED_READ + "): "
               "'Assuming an arbitrary distance of 10 kpc'. Göğüş et al. 2010 (ApJ 718, 331, arXiv:1005.3029) "
               "also use 10 kpc, and 6 to 12 kpc in one argument.",
        link=["Esposito et al. 2011", "https://arxiv.org/abs/1105.1323"]),
    "SGR J1830-0645": dict(
        kpc=4.0, basis="Assumed: 4 kpc, the near side of the Scutum-Centaurus arm",
        source="Younes et al. 2022, ApJ, arXiv:2201.05504 (full text searched " + ASSUMED_READ + "), the most "
               "recent: 'Due to the lack of any SNR around SGR 1830-0645, we assume a fiducial distance of SGR "
               "1830-0645 at 4 kpc as the close part of this spiral arm.' Coti Zelati et al. 2021 (ApJL 907, L34, "
               "arXiv:2011.08653) find the absorption suggests 5 kpc or more and scale to 10 kpc.",
        link=["Younes et al. 2022", "https://arxiv.org/abs/2201.05504"]),
    "Swift J1555.2-5402": dict(
        kpc=10.0, basis="Assumed: 10 kpc, a fiducial value on the Scutum-Centaurus arm",
        source="Enoto et al. 2021, ApJL, arXiv:2108.02939 (full text searched " + ASSUMED_READ + "): 'no definitive "
               "information is available about the distance to Swift J1555.2-5402 ... we assume a fiducial "
               "distance of 10 kpc, which corresponds to the location on the Scutum-Centaurus Arm.' Borghese et "
               "al. (A&A 706, A28, arXiv:2512.08692) keep 10 kpc.",
        link=["Enoto et al. 2021", "https://arxiv.org/abs/2108.02939"]),
}


def assume(rows):
    """Give each row with no distance its assumed one, in place. Returns what the median rests on."""
    from statistics import median, quantiles
    base = sorted(r["kpc"] for r in rows if r["status"] == "Confirmed" and r["kpc"] is not None
                  and r["name"] not in MAGELLANIC)
    q1, _, q3 = quantiles(base, n=4, method="inclusive")
    med = dict(kpc=median(base), n=len(base), q1=q1, q3=q3, low=base[0], high=base[-1])
    for r in rows:
        r["standing"], r["assumed_note"] = ("published" if r["kpc"] is not None else "assumed"), ""
        if r["kpc"] is not None:
            continue
        a = ASSUMED[r["name"]]
        if a["kpc"] == MEDIAN:
            kpc = med["kpc"]
            basis = f"Assumed: {kpc:g} kpc, the median of the Milky Way's confirmed magnetars; no paper states one"
            how = (f"the median distance of the {med['n']} Confirmed magnetars of the Milky Way on this tab that "
                   f"have a published distance ({med['low']:g} to {med['high']:g} kpc; half lie between "
                   f"{med['q1']:g} and {med['q3']:g}). It says where magnetars tend to be found, and nothing "
                   "about this one.")
        else:
            kpc, basis = a["kpc"], a["basis"]
            how = "the distance a paper on this source assumes, which no measurement supports."
        r.update(kpc=kpc, ly=sig(kpc * calc.LY_PER_KPC), basis=basis, distance_source=a["source"],
                 assumed_note=f"WEAK. ASSUMED, not measured ({ASSUMED_READ}): {how} {a['source']} The row has no "
                              "Distance rank and the view draws it only while Assumed distances is switched on.")
        r["links"].append(a["link"])
    assert not set(ASSUMED) - {r["name"] for r in rows if r["standing"] == "assumed"}
    return med


STATUS = {"confirmed magnetar in literature": "Confirmed",
          "confirmed rotation-powered pulsar with magnetar-like bursts": "Magnetar-like pulsar",
          "historical magnetar candidate": "Candidate", "disputed candidate": "Disputed candidate"}
TIMING_OTHER = {
    "SGR J1830-0645": "The owner's file, citing the NICER note of 12 Nov 2020; the address answers, the values were not found on it.",
    "Swift J1555.2-5402": "GCN Circular 30126 (read " + READ + ") gives the 3.86 s period; the derivative is the owner's file's.",
    "1E 161348-5055": "The owner's file: a 6.67 h modulation, which may not be the spin; no derivative, so no spin quantities.",
    "PSR J1119-6127": "ATNF Pulsar Catalogue 2.9.0 (0.407963 s, 4.02e-12), which the owner's file matches.",
}


ATNF_MATCH_DEG = 6.0 / 3600           # a magnetar and its ATNF entry: the widest true pair is 3.3 arcsec


def separation(ra1, dec1, ra2, dec2):
    from math import acos, cos, degrees, radians, sin
    a1, d1, a2, d2 = (radians(v) for v in (ra1, dec1, ra2, dec2))
    return degrees(acos(min(1.0, sin(d1) * sin(d2) + cos(d1) * cos(d2) * cos(a1 - a2))))


def magnetars():
    mcgill = {re.sub(r"[^0-9a-z+\-]", "", r["Name"].lower()): r
              for r in csv.DictReader(open(HERE / "research" / "mcgill_TabO1.csv", encoding="utf-8"))}
    sesame = json.loads((HERE / "research" / "sesame_positions.json").read_text())
    psrs = atnf.load()[1]
    j1119 = next(p for p in psrs if p["PSRJ"][0] == "J1119-6127")
    refs = references()
    placed = [(p, atnf.position(p)) for p in psrs]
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
            twin = [p for p, at in placed if at and abs(at[1] - dec) < 0.01 and separation(ra, dec, at[0], at[1]) < ATNF_MATCH_DEG]
            assert len(twin) <= 1, (name, [p["PSRJ"][0] for p in twin])
            rows.append(dict(
                atnf_name="PSR " + twin[0]["PSRJ"][0] if twin else "", **motion(refs, twin[0] if twin else None, ra, dec, kpc),
                name=name, status=status, ly=ly, kpc=kpc, kpc_low=low and sig(low, 4), kpc_high=high and sig(high, 4),
                basis=basis, l=sig(g["galactic_l_deg"], 7), b=sig(g["galactic_b_deg"], 6), ra=sig(ra, 9), dec=sig(dec, 8),
                period=period, pdot=pdot, pdot_is_limit="upper limit" if limit and pdot else "",
                b_dipole=s.get("b_dipole_g") and sig(s["b_dipole_g"], 4),
                age=s.get("characteristic_age_yr") and sig(s["characteristic_age_yr"], 4),
                edot=s.get("spin_down_erg_s") and sig(s["spin_down_erg_s"], 4),
                assoc=assoc, owner_order=o.get("adopted_distance_order"), checked=checked, notes=o.get("notes") or "",
                position_source=position_source, distance_source=distance_source, timing_source=timing_source,
                links=links))
    for r in rows:
        if r["pm_source"]:
            r["pm_source"] = f"As {r['atnf_name']}: " + r["pm_source"]
    with_distance = sum(1 for r in rows if r["kpc"] is not None)
    med = assume(rows)
    rows.sort(key=lambda r: (r["standing"] == "assumed", r["kpc"], r["name"]))
    for n, r in enumerate(rows, 1):
        r["rank"] = n if r["standing"] == "published" else None
    in_mcgill = {re.sub(r"[^0-9a-z+\-]", "", r["name"].lower()) for r in rows}
    report = dict(rows=len(rows), by_status={s: sum(1 for r in rows if r["status"] == s) for s in STATUS.values()},
                  with_pm=sum(1 for r in rows if r["pmra"] is not None),
                  with_distance=with_distance, assumed=[r["name"] for r in rows if r["standing"] == "assumed"],
                  assumed_median=med,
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
