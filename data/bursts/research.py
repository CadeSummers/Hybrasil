# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The burst lists, checked and widened: research/*.json -> list.json and validation.md.

    python data/bursts/research.py

Three lists come out, one per workbook tab:

    frb     the 100 nearest fast radio burst sources with a host distance
    grb     the 100 nearest gamma-ray bursts: the owner's sheet, and the bursts ruled in since
    flare   magnetar giant flares, which are neither

The owner's sheet (research/sheet.json, from data/Burst_distance_rankings.xlsx) is the
list; this file checks it against the catalogues `extract.py` read, settles the rows that
disagree, and adds a class and a few measures to each row. What it found is validation.md.

Every row has a light-travel time (4 Dec 2026): the lookback time to its redshift, or, where the
distance is a host's or a magnetar's own and there is no redshift, that distance's (`travel_myr`).
The Nearest Bursts view's Play sends each burst's light for that long.

Every row also names what its distance rests on (6 Dec 2026): a GRB's Redshift source, an FRB's
Distance source, and a Links cell of addresses a reader can open (`links.py`, research/links.json).
research/grb_redshift_sources.json and research/frb_distance_sources.json are the bursts the
owner's sheet gave a distance with no redshift, each traced to the circular or paper that
measured it; "read" there says whether the page was opened on the day.

The dictionaries below marked RECALLED are the literature as the assistant remembers it,
with the paper named, and were not re-read on the day. validation.md says so.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import links as linkbook  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE / "research"
H0, OM = 70.0, 0.3                     # the sheet's flat LCDM
MLY_PER_MPC = 3.26156
KLY_PER_KPC = 3.26156
C_KMS = 299792.458
PAPER_A = "Wang & Fang 2026, arXiv:2611.31805, Table A1"
PAPER_B = "Zhang et al. 2026, arXiv:2606.29761, Appendix A"
GRBWEB = "GRBweb summary table (user-web.icecube.wisc.edu/~grbweb_public), read 1 Dec 2026"
GREINER = "J. Greiner's table of localized GRBs (mpe.mpg.de/~jcg/grbgen.html), read 1 Dec 2026"
MCGILL = "McGill Online Magnetar Catalog (Olausen & Kaspi 2014, ApJS 212, 6), read 1 Dec 2026"
GRBWEB_URL = "https://user-web.icecube.wisc.edu/~grbweb_public/Summary_table.txt"
GREINER_URL = "https://www.mpe.mpg.de/~jcg/"
MCGILL_URL = "https://www.physics.mcgill.ca/~pulsar/magnetar/main.html"
TNS_URL = "https://www.wis-tns.org/object/"
TNS_NAMES = {"FRB 200428": "FRB20200428A"}
Z_TOLERANCE = 0.003                    # a published redshift this close to the sheet's is the same measurement

# ── FRBs ────────────────────────────────────────────────────────────────────────────────────
# Two pairs on the sheet are one source each: same position to 0.5 arcmin, same dispersion
# measure to 1.4 pc/cm3, same redshift to 0.0004. The later name is a burst of the repeater.
SAME_SOURCE = {"FRB 20231204A": "FRB 20190303A", "FRB 20231128A": "FRB 20191106C"}
# RECALLED: a repeater paper B's type column (1 or 2 = repeater) does not mark.
REPEATERS = {
    "FRB 200428": "the magnetar SGR 1935+2154 has given several radio bursts (CHIME/FRB 2020, Nature 587, 54; "
                  "Bochenek et al. 2020, Nature 587, 59; Kirsten et al. 2021, Nat. Astron. 5, 414)",
    "FRB 20200120E": "Bhardwaj et al. 2021, ApJL 910, L18; Kirsten et al. 2022, Nature 602, 585",
    "FRB 20240209A": "Shah et al. 2025, ApJL 979, L21",
    "FRB 20190417A": "CHIME/FRB 2019, ApJL 885, L24",
}
# RECALLED: what else is known about a source, for the panel.
FRB_NOTES = {
    "FRB 200428": "The only FRB-like burst from a known object: a magnetar in the Milky Way.",
    "FRB 20200120E": "In an old globular cluster, where no young magnetar is expected.",
    "FRB 20180916B": "Active in a 16.35-day cycle (CHIME/FRB 2020, Nature 582, 351).",
    "FRB 20121102A": "The first repeater found. Active in a cycle of about 160 days (Rajwade et al. 2020, MNRAS "
                     "495, 3551), with a persistent radio source (Chatterjee et al. 2017, Nature 541, 58).",
    "FRB 20190520B": "Has a persistent radio source (Niu et al. 2022, Nature 606, 873).",
    "FRB 20190425A": "Host proposed from a possible link to the neutron-star merger GW190425 (Moroianu et al. "
                     "2023, Nat. Astron. 7, 579); the link is disputed.",
    "FRB 20240209A": "On the outskirts of an old elliptical galaxy.",
}

# ── GRBs ────────────────────────────────────────────────────────────────────────────────────
# RECALLED. A burst whose class the duration alone gets wrong.
GRB_CLASS = {
    "GRB 170817A": ("short", "T90 is 2.0 s, at the dividing line; a neutron-star merger by its gravitational "
                             "waves (Abbott et al. 2017, ApJL 848, L13)"),
    "GRB 050709": ("short", "a short spike with extended emission (Villasenor et al. 2005, Nature 437, 855)"),
    "GRB 050724": ("short", "a short spike with extended emission, in an elliptical galaxy (Berger et al. 2005, "
                            "Nature 438, 988)"),
    "GRB 211211A": ("long-duration merger", "long, with a kilonova and no supernova (Rastinejad et al. 2022, "
                                            "Nature 612, 223)"),
    "GRB 230307A": ("long-duration merger", "long, with a kilonova (Levan et al. 2024, Nature 626, 737)"),
    "GRB 060614": ("long-duration merger", "long, with no supernova to deep limits (Gal-Yam et al. 2006, Nature "
                                           "444, 1053) and a possible kilonova (Yang et al. 2015, Nat. Commun. 6, "
                                           "7323); a candidate"),
    "GRB 211227A": ("long-duration merger", "long, with no supernova, far from its host (Lu et al. 2022, ApJL "
                                            "931, L23); a candidate"),
    "GRB 191019A": ("long-duration merger", "long, with no supernova, in the nucleus of an old galaxy (Levan et "
                                            "al. 2023, Nat. Astron. 7, 976); a candidate"),
    "XRF 020903": ("X-ray flash", "peak energy of a few keV (Sakamoto et al. 2004, ApJ 602, 875)"),
}
# RECALLED. The supernova or kilonova seen with a burst.
CANO = "Cano et al. 2017, Adv. Astron. 2017, 8929054"
COUNTERPART = {
    "GRB 980425": ("SN 1998bw", "Galama et al. 1998, Nature 395, 670"),
    "GRB 030329": ("SN 2003dh", "Hjorth et al. 2003, Nature 423, 847"),
    "GRB 031203": ("SN 2003lw", "Malesani et al. 2004, ApJL 609, L5"),
    "GRB 060218": ("SN 2006aj", "Pian et al. 2006, Nature 442, 1011"),
    "GRB 100316D": ("SN 2010bh", CANO),
    "GRB 120422A": ("SN 2012bz", CANO),
    "GRB 130427A": ("SN 2013cq", CANO),
    "GRB 130702A": ("SN 2013dx", CANO),
    "GRB 091127": ("SN 2009nz", CANO),
    "GRB 081007": ("SN 2008hw", CANO),
    "GRB 011121": ("SN 2001ke", CANO),
    "GRB 130831A": ("SN 2013fu", CANO),
    "GRB 120714B": ("SN 2012eb", CANO),
    "GRB 140606B": ("iPTF14bfu", CANO),
    "GRB 161219B": ("SN 2016jca", "Cano et al. 2017, A&A 605, A107"),
    "GRB 171205A": ("SN 2017iuk", "Izzo et al. 2019, Nature 565, 324"),
    "GRB 171010A": ("SN 2017htp", "Melandri et al. 2019, MNRAS 490, 5366"),
    "GRB 180728A": ("SN 2018fip", "Rossi et al. 2026 and GCN 23142"),
    "GRB 190114C": ("SN 2019jrj", "Melandri et al. 2022, A&A 659, A39"),
    "GRB 190829A": ("SN 2019oyw", "Hu et al. 2021, A&A 646, A50"),
    "GRB 221009A": ("SN 2022xiw", "Blanchard et al. 2024, Nat. Astron. 8, 774"),
    "GRB 230812B": ("SN 2023pel", "Srinivasaragavan et al. 2024, ApJL 960, L18"),
    "GRB 170817A": ("kilonova AT 2017gfo; gravitational waves GW170817", "Abbott et al. 2017, ApJL 848, L12"),
    "GRB 130603B": ("kilonova", "Tanvir et al. 2013, Nature 500, 547"),
    "GRB 160821B": ("kilonova", "Troja et al. 2019, MNRAS 489, 2104"),
    "GRB 211211A": ("kilonova", "Rastinejad et al. 2022, Nature 612, 223"),
    "GRB 230307A": ("kilonova", "Levan et al. 2024, Nature 626, 737"),
    "GRB 050709": ("kilonova candidate", "Jin et al. 2016, Nat. Commun. 7, 12898"),
    "GRB 060614": ("kilonova candidate", "Yang et al. 2015, Nat. Commun. 6, 7323"),
}
# Read 2 Dec 2026: a burst Greiner's table does not list yet.
GRB_FOUND_BY = {"GRB 261010A": ("Swift", "GCN 45889 (Lien et al.), as GCN 45912 cites it: 'the Swift and Fermi GRB 261010A'")}
GRB_NOTES = {
    "GRB 980425": "The first burst tied to a supernova, and the nearest. Far fainter than a usual long burst.",
    "GRB 170817A": "The only burst seen with gravitational waves.",
    "GRB 221009A": "The brightest burst recorded.",
    "GRB 060218": "A faint burst that lasted over half an hour.",
    "GRB 111005A": "Long, with no supernova to deep limits (Michalowski et al. 2018, A&A 616, A169).",
    "GRB 060505": "Long, with no supernova to deep limits (Fynbo et al. 2006, Nature 444, 1047).",
    "GRB 130925A": "Ultra-long: gamma rays for over an hour.",
}

# ── Magnetar giant flares ───────────────────────────────────────────────────────────────────
# RECALLED, apart from the three magnetars' positions and distances, which are the McGill
# catalogue's (research/mcgill.json). An extragalactic row takes its host's distance, and a
# position that is the host's centre where the burst's own error box is arcminutes wide.
FLARES = [
    dict(name="5 March 1979 event", source="SGR 0526-66", date="1979-03-05", host="Large Magellanic Cloud (N49)",
         magnetar="SGR 0526-66", confidence="confirmed",
         notes="The first giant flare seen, by Venera 11 and 12 and seven other spacecraft.",
         cite="Mazets et al. 1979, Nature 282, 587; Cline et al. 1982, ApJL 255, L45"),
    dict(name="27 August 1998 giant flare", source="SGR 1900+14", date="1998-08-27", host="Milky Way",
         magnetar="SGR 1900+14", confidence="confirmed",
         notes="Ionised the Earth's night-side upper atmosphere to daytime levels.",
         cite="Hurley et al. 1999, Nature 397, 41"),
    dict(name="27 December 2004 giant flare", source="SGR 1806-20", date="2004-12-27", host="Milky Way",
         magnetar="SGR 1806-20", confidence="confirmed",
         notes="The brightest flash from outside the Solar System recorded: about a hundred times the other two.",
         cite="Hurley et al. 2005, Nature 434, 1098; Palmer et al. 2005, Nature 434, 1107"),
    dict(name="GRB 070201", source="unknown magnetar", date="2007-02-01", host="Andromeda Galaxy (M31)",
         ra=11.133, dec=42.239, kpc=776.0, kpc_err=(22.0, 22.0), confidence="candidate",
         position="centre of the IPN error box (00h44m32s, +42d14m21s), which overlaps M31's spiral arms",
         distance_source="M31's distance on the 100 Nearest Galaxies tab",
         notes="A short burst whose error box crosses M31. LIGO saw no merger there, which leaves a giant flare.",
         cite="Mazets et al. 2008, ApJ 680, 545; Ofek et al. 2008, ApJ 681, 1464; Abbott et al. 2008, ApJ 681, 1419"),
    dict(name="GRB 200415A", source="unknown magnetar", date="2020-04-15", host="Sculptor Galaxy (NGC 253)",
         ra=11.888, dec=-25.288, kpc=3500.0, kpc_err=(200.0, 200.0), confidence="candidate",
         position="the host galaxy's centre; the burst's error box covers the galaxy",
         distance_source="Radburn-Smith et al. 2011, ApJS 195, 18 (NGC 253)",
         notes="The best case for a giant flare outside the Local Group.",
         cite="Svinkin et al. 2021, Nature 589, 211; Roberts et al. 2021, Nature 589, 207"),
    dict(name="GRB 231115A", source="unknown magnetar", date="2023-11-15", host="Cigar Galaxy (M82)",
         ra=148.968, dec=69.680, kpc=3530.0, kpc_err=(250.0, 250.0), confidence="candidate",
         position="the host galaxy's centre; INTEGRAL's two-arcminute error circle lies on the galaxy",
         distance_source="Dalcanton et al. 2009, ApJS 183, 67 (M82)",
         notes="Localised by INTEGRAL within seconds; no merger signal and no afterglow.",
         cite="Mereghetti et al. 2024, Nature 629, 58"),
    dict(name="GRB 051103", source="unknown magnetar", date="2005-11-03", host="M81 group (M81 or M82)",
         ra=148.888, dec=69.065, kpc=3630.0, kpc_err=(300.0, 300.0), confidence="candidate",
         position="M81's centre; the IPN error box lies between M81 and M82",
         distance_source="Freedman et al. 1994, ApJ 427, 628 (M81)",
         notes="A short burst from the direction of the M81 group.",
         cite="Ofek et al. 2006, ApJ 652, 507; Frederiks et al. 2007, Astron. Lett. 33, 19; Hurley et al. 2010, "
              "MNRAS 403, 342"),    # Added 6 Dec 2026 (the owner's ruling of 5 Dec): the two candidates of the pulsar and magnetar research
    # that the tab lacked. Each paper's full text was searched that day (arXiv:2101.05144, arXiv:2311.09362 v1;
    # the A&A page of the second refuses automated readers), M83's distance read from Thim et al.'s abstract,
    # and M83's centre from SIMBAD. NGC 253 is taken as GRB 200415A's row takes it.
    dict(name="GRB 070222", source="unknown magnetar", date="2007-02-22", host="Southern Pinwheel Galaxy (M83)",
         ra=204.254, dec=-29.866, kpc=4500.0, kpc_err=(300.0, 300.0), confidence="candidate",
         position="the host galaxy's centre; the IPN's 0.004 square degree error region lies on the galaxy",
         distance_source="Thim et al. 2003, ApJ 590, 256 (M83)",
         notes="Two overlapping pulses, which no giant flare in the Milky Way has shown. Its paper puts the chance "
               "of a stray alignment with M83 at 1 in 100,000.",
         cite="Burns et al. 2021, ApJL 907, L28"),
    dict(name="GRB 180128A", source="unknown magnetar", date="2018-01-28", host="Sculptor Galaxy (NGC 253)",
         ra=11.888, dec=-25.288, kpc=3500.0, kpc_err=(200.0, 200.0), confidence="candidate",
         position="the host galaxy's centre; the IPN's 9.3 square degree error region is centred on the galaxy",
         distance_source="Radburn-Smith et al. 2011, ApJS 195, 18 (NGC 253)",
         notes="Found in a search of archived Fermi bursts, 3.3 sigma above the background: the second candidate "
               "from this galaxy. Its error region is wide and its paper adopts 3.7 Mpc.",
         cite="Trigg et al. 2025, A&A 694, A323"),
]


def comoving_mly(z: float, n: int = 2000) -> float:
    """Comoving distance in the sheet's cosmology (Simpson's rule)."""
    h = z / n
    s = sum((1 if i in (0, n) else (4 if i % 2 else 2)) / math.sqrt(OM * (1 + i * h) ** 3 + 1 - OM)
            for i in range(n + 1))
    return s * h / 3 * C_KMS / H0 * MLY_PER_MPC


def lookback_myr(z: float, n: int = 2000) -> float:
    """Light-travel time in million years."""
    h = z / n
    s = sum((1 if i in (0, n) else (4 if i % 2 else 2)) / ((1 + i * h) * math.sqrt(OM * (1 + i * h) ** 3 + 1 - OM))
            for i in range(n + 1))
    return s * h / 3 * 977.8 / H0 * 1000.0


def redshift_for(mly: float) -> float:
    lo, hi = 0.0, 3.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if comoving_mly(mid) < mly else (lo, mid)
    return lo


def travel_myr(mly: float) -> float:
    """Light-travel time of a distance that is not a redshift's, to four figures: the lookback time to
    the redshift whose comoving distance it is. Nearer than about 100 Mly that is the distance in light
    years to under 1%. The source's own motion is ignored."""
    t = lookback_myr(redshift_for(mly))
    return round(t, 3 - int(math.floor(math.log10(t))))


def galactic(ra: float, dec: float) -> tuple[float, float]:
    """ICRS -> galactic, degrees (the IAU 1958 pole and node at J2000)."""
    a, d = math.radians(ra), math.radians(dec)
    ap, dp, lcp = math.radians(192.85948), math.radians(27.12825), math.radians(122.93192)
    b = math.asin(math.sin(d) * math.sin(dp) + math.cos(d) * math.cos(dp) * math.cos(a - ap))
    y = math.cos(d) * math.sin(a - ap)
    x = math.sin(d) * math.cos(dp) - math.cos(d) * math.sin(dp) * math.cos(a - ap)
    return (math.degrees(lcp - math.atan2(y, x))) % 360.0, math.degrees(b)


def xyz(lon: float, lat: float, r: float) -> tuple[float, float, float]:
    lo, la = math.radians(lon), math.radians(lat)
    return r * math.cos(la) * math.cos(lo), r * math.cos(la) * math.sin(lo), r * math.sin(la)


def sexagesimal(ra: str, dec: str) -> tuple[float, float]:
    h, m, s = (float(x) for x in ra.split())
    sign = -1.0 if dec.strip().startswith("-") else 1.0
    d, dm, ds = (abs(float(x)) for x in dec.split())
    return 15 * (h + m / 60 + s / 3600), sign * (d + dm / 60 + ds / 3600)


def sep_arcsec(l1, b1, l2, b2) -> float:
    a = xyz(l1, b1, 1.0)
    b = xyz(l2, b2, 1.0)
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(p * q for p, q in zip(a, b)))))) * 3600


def date_of(name: str) -> str:
    digits = "".join(ch for ch in name.split()[1] if ch.isdigit())
    if len(digits) == 8:
        return f"{digits[:4]}-{digits[4:6]}-{digits[6:]}"
    year = int(digits[:2])
    return f"{1900 + year if year > 80 else 2000 + year}-{digits[2:4]}-{digits[4:6]}"


def load(name):
    return json.loads((RES / f"{name}.json").read_text(encoding="utf-8"))


def frbs(sheet, a, b, report):
    rows = []
    for f in sheet:
        key = f["name"].replace("FRB ", "")
        if f["name"] in SAME_SOURCE:
            report["merged"].append((f["name"], SAME_SOURCE[f["name"]], f["z"], (b.get(key) or {}).get("dm")))
            continue
        pa, pb = a.get(key), b.get(key)
        twin = [k for k, v in SAME_SOURCE.items() if v == f["name"]]
        rep_b = bool(pb and pb["type"] in ("1", "2"))
        repeater = rep_b or f["name"] in REPEATERS
        notes = [f["notes"]] if f["notes"] else []
        if f["name"] in FRB_NOTES:
            notes.append(FRB_NOTES[f["name"]])
        if twin:
            notes.append(f"{twin[0]} on the owner's sheet is a burst of this source: same position, dispersion "
                         "measure and redshift.")
        rec = dict(
            name=f["name"], cls="repeater" if repeater else "one-off so far",
            class_source=(PAPER_B + " (type 1 or 2)" if rep_b else REPEATERS.get(f["name"], "")) if repeater
            else (PAPER_B + " (type 3)" if pb else "no repeat burst reported in the sources read"),
            mly=f["mly"], z=f["z"], l=f["l"], b=f["b"], ra=f["ra"], dec=f["dec"],
            confidence="tentative" if f["tentative"] else "confirmed", basis=f["basis"],
            position_source=f["position_source"], distance_source=frb_distance_source(f, pa, pb),
            dm=(pa or pb or {}).get("dm"),
            dm_source=PAPER_A if pa else PAPER_B if pb else "", date=date_of(f["name"]) if key != "200428" else "2020-04-28",
            notes=" ".join(notes), sheet_rank=f["rank"])
        if key == "200428":
            rec.update(mly_low=0.02, mly_high=0.04, host="Milky Way (SGR 1935+2154, in supernova remnant G57.2+0.8)",
                       dm=332.7, dm_source="CHIME/FRB 2020, Nature 587, 54")
        if pa and f["z"] is not None and pa["z"] is not None and abs(pa["z"] - f["z"]) > 0.0006:
            report["frb_z"].append((f["name"], f["z"], "A", pa["z"]))
        if pb and f["z"] is not None and pb["z"] is not None and abs(pb["z"] - f["z"]) > 0.0006:
            report["frb_z"].append((f["name"], f["z"], "B", pb["z"]))
        if pa:
            la, ba = galactic(pa["ra"], pa["dec"])
            s = sep_arcsec(f["l"], f["b"], la, ba)
            if s > 5:
                report["frb_pos"].append((f["name"], "A", round(s, 1)))
        if pb and sep_arcsec(f["l"], f["b"], pb["l"], pb["b"]) > 5:
            report["frb_pos"].append((f["name"], "B", round(sep_arcsec(f["l"], f["b"], pb["l"], pb["b"]), 1)))
        if not pa and not pb:
            report["frb_unmatched"].append(f["name"])
        rows.append(rec)
    # Refill to 100 from the verified catalogue (paper A), nearest first.
    have = {r["name"] for r in rows} | set(SAME_SOURCE)
    spare = sorted((v["z"], k) for k, v in a.items() if "FRB " + k not in have and v["z"]
                   and v["z"] > max(r["z"] or 0 for r in rows))
    for z, k in spare[:100 - len(rows)]:
        la, ba = galactic(a[k]["ra"], a[k]["dec"])
        pb = b.get(k)
        rep_b = bool(pb and pb["type"] in ("1", "2"))
        rows.append(dict(name="FRB " + k, cls="repeater" if rep_b else "one-off so far",
                         class_source=PAPER_B + (" (type 1 or 2)" if rep_b else " (type 3)") if pb
                         else "no repeat burst reported in the sources read",
                         mly=round(comoving_mly(z), 1), z=z, l=round(la, 4), b=round(ba, 4), ra=round(a[k]["ra"], 4),
                         dec=round(a[k]["dec"], 4), confidence="confirmed", basis="Comoving from redshift",
                         position_source="Wang & Fang · Table A1", dm=a[k]["dm"], dm_source=PAPER_A,
                         distance_source=f"redshift {z:g}: {PAPER_A}",
                         date=date_of("FRB " + k), notes="Added to make up the hundred after two pairs on the owner's "
                                                         "sheet proved to be one source each.", sheet_rank=None))
        report["added"].append(("FRB " + k, z))
    rows.sort(key=lambda r: r["mly"])
    hosts = {"FRB 20200120E": "M81 (a globular cluster in its halo)", "FRB 20181030A": "NGC 3252",
             "FRB 20171020A": "ESO 601-G036", "FRB 20250316A": "NGC 4141"}
    # The discovery burst's measures (research/frb_measures.json): only values read from a table.
    measures = load("frb_measures")
    direct = {d["name"]: d for d in load("frb_distance_sources")["sources"]}
    book = load("links")
    for i, r in enumerate(rows, 1):
        r["rank"] = i
        r.setdefault("host", hosts.get(r["name"], ""))
        r["kind"] = "frb"
        d = direct.get(r["name"])
        given = []
        if r["z"] is None:
            # No redshift on the owner's sheet: the distance is the host's, traced to its paper.
            assert d and d["distance_ref"], r["name"]
            mly = d["distance_mpc"] * MLY_PER_MPC
            agrees = abs(mly - r["mly"]) <= 0.05 * r["mly"] or (
                d.get("distance_low_mpc") is not None
                and d["distance_low_mpc"] * MLY_PER_MPC <= r["mly"] <= d["distance_high_mpc"] * MLY_PER_MPC)
            report["frb_direct"].append((r["name"], r["mly"], round(mly, 2), d["read"], agrees))
            r["basis"] = "Not from a redshift: " + d["distance_kind"]
            r["distance_source"] = d["distance_ref"] + ("" if d["read"] else " (recalled, not opened)") + (
                "" if agrees else f". The paper adopts {d['distance_mpc']:g} Mpc ({mly:,.1f} Mly); the row keeps "
                                  "the owner's sheet's value")
            r["host"] = r["host"] or d.get("host") or ""
            given = d.get("links", [])
        m = measures.get(r["name"].replace("FRB ", "")) or {}
        got = m if m.get("read") else {}
        r.update(found_by=got.get("telescope") or "", fluence_jy_ms=got.get("fluence_jy_ms"),
                 fluence_note=(got.get("fluence_note") or "") if got.get("fluence_jy_ms") is not None else "",
                 width_ms=got.get("width_ms"),
                 width_kind=(got.get("width_kind") or "") if got.get("width_ms") is not None else "",
                 frequency_mhz=got.get("frequency_mhz"),
                 burst_source=got.get("source") or "")
        if got:
            report["frb_measured"].append(r["name"])
        r["links"] = merge(given, linkbook.links_in(
            [r["distance_source"], r["class_source"], r["dm_source"], r["burst_source"], r["notes"]], book),
            [["Transient Name Server", TNS_URL + TNS_NAMES.get(r["name"], r["name"].replace(" ", ""))]],
            book=book)
    return rows


def frb_distance_source(f, pa, pb) -> str:
    """Which paper gives the redshift an FRB row's distance comes from."""
    if f["z"] is None:
        return ""
    for paper, rec in ((PAPER_A, pa), (PAPER_B, pb)):
        if rec and rec["z"] is not None and abs(rec["z"] - f["z"]) <= 0.0006:
            return f"redshift {f['z']:g}: {paper}"
    return f"redshift {f['z']:g}: the owner's sheet ({f['position_source']}); not in the two papers read at that value"


def merge(*lists, book=None) -> list[list[str]]:
    """Link lists joined in order, each address once, none that did not answer when checked."""
    out, seen = [], set()
    for lst in lists:
        for label, url in lst:
            if url.startswith("https://") and url not in seen and url not in (book or {}).get("dead", {}):
                seen.add(url)
                out.append([label, url])
    return out


def grbs(sheet, web, greiner, report):
    rows = []
    traced = {t["name"]: t for t in load("grb_redshift_sources")["bursts"]}
    durations = {t["name"]: t for t in load("grb_t90")["bursts"]}
    book = load("links")
    for g in sheet:
        w, gr = web.get(g["name"]), greiner.get(g["name"])
        z = g["z"] if g["z"] is not None else round(redshift_for(g["mly"]), 4)
        t90 = w["t90"] if w else None
        t90_source = GRBWEB if t90 is not None else ""
        if t90 is None and g["name"] in durations:
            t90, t90_source = durations[g["name"]]["t90_s"], durations[g["name"]]["t90_ref"]
        # What the distance rests on. A row the owner's sheet gave no redshift takes the published
        # one where it is the distance's own (research/grb_redshift_sources.json).
        tr, mly, zrow, basis, given = traced.get(g["name"]), g["mly"], g["z"], g["basis"], []
        if g["z"] is not None:
            same = [n for n, v in (("GRBweb", (w or {}).get("z")), ("Greiner's table", _number((gr or {}).get("z"))))
                    if v is not None and abs(v - g["z"]) <= Z_TOLERANCE]
            z_source = (f"the owner's sheet ({g['position_source']})"
                        + (f"; {' and '.join(same)} give{'s' if len(same) == 1 else ''} the same value" if same
                           else "; not confirmed in GRBweb or Greiner's table"))
        elif tr and tr.get("distance_mpc"):
            basis = "The host galaxy's measured distance"
            z_source = (f"{tr['distance_mpc']:g} Mpc: {tr['distance_ref']}. Redshift {tr['z']:g}: {tr['z_ref']}"
                        + ("" if tr["read"] else " (recalled, not opened)"))
            given = tr.get("links", [])
            report["grb_traced"].append((g["name"], z, tr["z"], "host distance", tr["read"]))
        elif tr and tr.get("z_ref") and abs(tr["z"] - z) <= Z_TOLERANCE + 1e-9:
            zrow, basis = tr["z"], "Comoving from redshift"
            mly = g["mly"] if abs(comoving_mly(zrow) - g["mly"]) <= max(1.0, 0.002 * g["mly"]) \
                else float(round(comoving_mly(zrow)))
            z_source = f"{tr['z_kind']}: {tr['z_ref']}" + ("" if tr["read"] else " (recalled, not opened)") \
                + (f". Not secure: {tr['caveat']}" if tr["caveat"] else "")
            given = tr.get("links", [])
            report["grb_traced"].append((g["name"], z, tr["z"], g["mly"] if mly == g["mly"] else (g["mly"], mly),
                                         tr["read"]))
        else:
            z_source = ("no source found for this distance" if not (tr and tr.get("z_ref")) else
                        f"published {tr['z']:g} ({tr['z_ref']}) differs from the {z:g} this distance implies; "
                        "the row keeps the owner's sheet's distance")
            given = (tr or {}).get("links", [])
            report["grb_untraced"].append((g["name"], z, (tr or {}).get("z"), (tr or {}).get("note", "")))
        z = zrow if zrow is not None else z
        short_source = "BRIGHT" in (g["position_source"] or "")
        if g["name"] in GRB_CLASS:
            cls, why = GRB_CLASS[g["name"]]
        elif short_source:
            cls, why = "short", "in the BRIGHT catalogue of short-burst hosts (bright.ciera.northwestern.edu)"
        elif t90 is not None:
            cls, why = ("short", f"T90 {t90:g} s, under 2 s ({t90_source})") if t90 < 2 else \
                       ("long", f"T90 {t90:g} s, 2 s or over ({t90_source})")
        else:
            cls, why = "long", "long by its discovery papers; no T90 published"
        other = COUNTERPART.get(g["name"])
        if g["name"] == "GRB 260708A" and not other:
            other = ("SN 2026stf", "the owner's sheet (Notes)")
        notes = [n for n in (g["notes"] if g["name"] != "GRB 260708A" else "", GRB_NOTES.get(g["name"])) if n]
        if w and w["z"] is not None and abs(w["z"] - z) > 0.003:
            report["grb_z"].append((g["name"], z, "GRBweb", w["z"], bool(g["tentative"])))
        gz = "".join(ch for ch in (gr or {}).get("z", "") if ch.isdigit() or ch == ".")
        if gz and abs(float(gz) - z) > 0.003:
            report["grb_z"].append((g["name"], z, "Greiner", gr["z"], bool(g["tentative"])))
        if w and w["ra"] is not None:
            lw, bw = galactic(w["ra"], w["dec"])
            s = sep_arcsec(g["l"], g["b"], lw, bw)
            if s > 30:
                report["grb_pos"].append((g["name"], round(s / 3600, 2), w["pos_error_deg"]))
        if not w and not gr:
            report["grb_unmatched"].append(g["name"])
        rows.append(dict(
            kind="grb", rank=g["rank"], name=g["name"], cls=cls, class_source=why, mly=mly,
            z=zrow, z_implied=None if zrow is not None else z, l=g["l"], b=g["b"], ra=g["ra"], dec=g["dec"],
            confidence="tentative" if g["tentative"] else "confirmed", basis=basis, z_source=z_source,
            position_source=g["position_source"], date=date_of(g["name"]), time_utc=(w or {}).get("t0") or "",
            t90=t90, t90_source=t90_source,
            fluence=(w or {}).get("fluence"),
            instrument=(gr or {}).get("instrument") or GRB_FOUND_BY.get(g["name"], ("", ""))[0],
            instrument_source=GREINER if gr and gr.get("instrument") else GRB_FOUND_BY.get(g["name"], ("", ""))[1],
            counterpart=other[0] if other else "", counterpart_source=other[1] if other else "",
            notes=" ".join(notes), sheet_rank=g["rank"],
            links_given=merge(given, durations.get(g["name"], {}).get("links", [])), in_grbweb=bool(w),
            page=(gr or {}).get("page", "")))
    rows = ruled(rows, report)
    for r in rows:
        if not r["instrument"]:
            report["grb_no_instrument"].append(r["name"])
        page = r.pop("page")
        r["links"] = merge(
            r.pop("links_given"),
            linkbook.links_in([r["z_source"], r["position_source"], r["class_source"], r["t90_source"],
                               r["instrument_source"], r["counterpart_source"], r["notes"]], book),
            [["J. Greiner's page for this burst", GREINER_URL + page]] if page else [],
            [["GRBweb summary table", GRBWEB_URL]] if r.pop("in_grbweb") else [], book=book)
    return rows


def _number(text):
    digits = "".join(ch for ch in text or "" if ch.isdigit() or ch == ".")
    return float(digits) if digits else None


def ruled(rows, report):
    """The sheet's rows with the bursts research/grb_rulings.json lets in, nearest hundred kept.

    GRBweb lists 33 bursts the sheet does not with a redshift under its hundredth row's. Each was
    ruled on from the circulars (the file says how); the few that pass enter as tentative, and
    as many of the sheet's farthest rows leave.
    """
    rulings = load("grb_rulings")
    web = {r["name"]: r for r in load("grbweb_nearer")}
    for r in rulings["rulings"]:
        report["ruled"].append((r["name"], r["grbweb_z"], r["verdict"]))
        if r["verdict"] != "tentative":
            continue
        w = web[r["name"]]
        # The sheet's spelling: a lone burst of its day before 2010 carries no letter.
        name = r["name"][:-1] if r["name"] == "GRB 070729A" else r["name"]
        lon, lat = galactic(r["ra"], r["dec"])
        t90 = w["t90"]
        if r.get("cls"):
            cls, why = r["cls"], r["cls_why"]
        else:
            cls, why = ("short", f"T90 {t90:g} s, under 2 s ({GRBWEB})") if t90 < 2 else \
                       ("long", f"T90 {t90:g} s, 2 s or over ({GRBWEB})")
        rows.append(dict(
            kind="grb", rank=None, name=name, cls=cls, class_source=why, mly=round(comoving_mly(r["z"]), 1),
            z=r["z"], z_implied=None, l=round(lon, 4), b=round(lat, 4), ra=r["ra"], dec=r["dec"],
            confidence="tentative", basis="Comoving from redshift",
            position_source="the afterglow's position: " + r["refs"], date=date_of(name), time_utc=w["t0"] or "",
            z_source=f"{r['why']} ({r['refs']})", links_given=[], in_grbweb=True,
            page=(load("greiner").get(name) or {}).get("page", ""),
            t90=t90, t90_source=GRBWEB, fluence=w["fluence"], instrument=r["found_by"],
            instrument_source="the circulars named in Position source", counterpart="", counterpart_source="",
            notes=f"Not on the owner's sheet; added on a ruling of 1 Dec 2026. The redshift is {r['why']}.",
            sheet_rank=None))
        report["grb_added"].append((name, r["z"]))
    rows.sort(key=lambda r: r["mly"])
    report["grb_dropped"] = [(r["name"], r["mly"]) for r in rows[100:]]
    rows = rows[:100]
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows


def flares(mcgill):
    rows, book = [], load("links")
    for f in FLARES:
        r = dict(f, kind="flare", cls="giant flare")
        if f.get("magnetar"):
            m = mcgill[f["magnetar"]]
            r["ra"], r["dec"] = (round(v, 5) for v in sexagesimal(m["RA"], m["Decl"]))
            r["kpc"], r["kpc_err"] = float(m["Dist"]), (float(m["Dist_EDn"]), float(m["Dist_EUp"]))
            r["position"] = f"the magnetar's position ({MCGILL}, ref. {m['Ref_Pos']})"
            r["distance_source"] = f"{MCGILL}, ref. {m['Ref_Dist']}"
        lon, lat = galactic(r["ra"], r["dec"])
        r.update(l=round(lon, 4), b=round(lat, 4), kly=round(r["kpc"] * KLY_PER_KPC, 1),
                 kly_low=round((r["kpc"] - r["kpc_err"][0]) * KLY_PER_KPC, 1),
                 kly_high=round((r["kpc"] + r["kpc_err"][1]) * KLY_PER_KPC, 1))
        r["links"] = merge(linkbook.links_in([r["position"], r["distance_source"], r["cite"]], book),
                           [["McGill Online Magnetar Catalog", MCGILL_URL]] if f.get("magnetar") else [], book=book)
        rows.append(r)
    rows.sort(key=lambda r: r["kly"])
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows


def main():
    sheet = load("sheet")
    report = {k: [] for k in ("merged", "added", "frb_z", "frb_pos", "frb_unmatched", "grb_z", "grb_pos",
                              "grb_unmatched", "ruled", "grb_added", "grb_dropped", "frb_measured", "frb_direct",
                              "grb_traced", "grb_untraced", "grb_no_instrument")}
    out = {"frb": frbs(sheet["frb"], load("frb_paper_a"), load("frb_paper_b"), report),
           "grb": grbs(sheet["grb"], load("grbweb"), load("greiner"), report),
           "flare": flares(load("mcgill")),
           "cosmology": f"flat LCDM, H0 = {H0:g} km/s/Mpc, Omega_m = {OM:g}",
           "report": report, "nearer_grbs": load("grbweb_nearer")}
    for r in out["frb"] + out["grb"]:
        z = r["z"] if r["z"] is not None else r.get("z_implied")
        r["lookback_myr"] = round(lookback_myr(z), 1) if z else None
        if not z:
            # No redshift, measured or implied: the distance is a host's own, and the time is that distance's.
            r["lookback_myr"], r["lookback_from_distance"] = travel_myr(r["mly"]), True
        if r["z"] is not None:
            assert abs(comoving_mly(r["z"]) - r["mly"]) <= max(1.0, 0.002 * r["mly"]), r["name"]
    for r in out["flare"]:
        r["lookback_kyr"] = round(1000.0 * travel_myr(r["kly"] / 1000.0), 4)
    (HERE / "list.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    for k in ("frb", "grb", "flare"):
        print(k, len(out[k]), {c: sum(1 for r in out[k] if r["cls"] == c) for c in sorted({r["cls"] for r in out[k]})})
    for k, v in report.items():
        print(k, len(v), v)


if __name__ == "__main__":
    main()
