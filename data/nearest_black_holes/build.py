# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the two black hole tabs from the owner's sheet, checked and corrected.

    python data/nearest_black_holes/build.py          what it would do; touches nothing (writes list.json, plan.json)
    python data/nearest_black_holes/build.py write    add the tabs, fill them, mark them, record them, rename the workbook
    python data/nearest_black_holes/build.py revise   rewrite the confirmed tab in place from the plan, and record it

The rows are the owner's (`Nearest_Black_Holes.xlsx`: Confirmed, Including candidates). What
the check of 4 Dec 2026 changed is `CHANGES` below and nothing else; what it found and left
alone is in each row's `Checked` cell and in `validation.md`. The research files the check
read are in `research/`. The pattern is `data/bursts/build.py`'s: a new tab after the burst
tabs, every cell expected blank, orange boxes and notes keyed by the row's name.

The inclusive list's one confirmed row (Gaia BH1) is on the first tab only, so the second
tab holds the 99 candidates; `Owner's sheet rank` keeps each row's place on the owner's list.
"""
from __future__ import annotations

import datetime
import importlib.util
import json
import math
import re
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


XLSX, RES = HERE / "Nearest_Black_Holes.xlsx", HERE / "research"
LIST, PLAN, LOG = HERE / "list.json", HERE / "plan.json", HERE / "write_log.json"
CONFIRMED_TAB, CANDIDATE_TAB = "100 Nearest Black Holes", "Nearest Black Hole Candidates"
SP, LG, SYS, AFTER = "Sources & Provenance", "Legend & Notes", "Systems within 100 ly", "Magnetar Giant Flares"
GREY_RULE = "FFBFBFBF"
CHECKED = "4 DEC 2026"
DATE = datetime.date.today().strftime("%d %b %Y").lstrip("0").upper()
LY_PER_PC = 3.261563777
XYZ = ["X (ly, toward galactic centre)", "Y (ly, toward l = 90)", "Z (ly, toward north galactic pole)"]
HEADERS = ["Black hole", "Distance rank", "Status", "Mass class", "Distance (ly)", "Distance (pc)", "Mass (Msun)",
           "Mass detail or limit", "System type", "Identification method", "Companion", "Orbital period (days)",
           "Galactic longitude l (deg)", "Galactic latitude b (deg)", "RA (deg, ICRS)", "Dec (deg, ICRS)", *XYZ,
           "Distance basis", "Notes", "Position source", "Source", "Checked", "Owner's sheet rank", "Links"]
WIDE = {"Black hole": 250, "Mass detail or limit": 230, "System type": 190, "Identification method": 260,
        "Companion": 160, "Distance basis": 330, "Notes": 420, "Position source": 280, "Source": 380,
        "Checked": 420, "Links": 420, "Status": 150}
N_RANK = "INFERRED: this row's place by Distance among the rows of this tab; equal distances by name."
N_LY = "INFERRED: Distance (pc) x 3.261563777 light years per parsec."
N_LB = "INFERRED: RA and Dec through the ICRS-to-galactic rotation."
N_XYZ = "INFERRED: Distance (ly) x the unit vector toward (l, b). X points at the galactic centre, Y at l = 90 deg, " \
        "Z at the north galactic pole; the Sun is the origin."
N_PLX = "INFERRED: 1000 / the Gaia DR3 parallax in mas (Distance basis). No prior and no zero-point correction."
N_LOGM = "INFERRED: 10 to the power of the logarithm in Mass detail or limit, to three figures."

# What each address on the owner's sheet is, as the check found it. (label, citation)
CITE = {
    "https://www.esa.int/media/gaia-black-holes": ("ESA", "ESA, Gaia black holes (media page)"),
    "https://mkenne15.github.io/BHCAT/index.html": ("BHCAT", "BHCAT, the online catalogue of dormant black holes"),
    "https://arxiv.org/abs/2503.07820": ("Sahu et al. 2025", "Sahu et al. 2025, arXiv:2503.07820"),
    "https://ogle.astrouw.edu.pl/ogle4/ews/2011/blg-0462.html": ("OGLE EWS", "OGLE Early Warning System, 2011-BLG-0462"),
    "https://doi.org/10.3847/1538-4357/ab5db5": ("Rodriguez et al. 2020", "Rodriguez et al. 2020, doi:10.3847/1538-4357/ab5db5"),
    "https://pubmed.ncbi.nlm.nih.gov/33602863/": ("Miller-Jones et al. 2021", "Miller-Jones et al. 2021, Science 371, 1046"),
    "https://doi.org/10.1038/s41550-026-02828-3": ("Prabu et al. 2026", "Prabu et al. 2026, Nat. Astron. 10, 1039, doi:10.1038/s41550-026-02828-3"),
    "https://academic.oup.com/mnras/article/510/3/3658/6482858": ("Paduano et al. 2022", "Paduano et al. 2022, MNRAS 510, 3658"),
    "https://doi.org/10.1051/0004-6361/201936203": ("Giesers et al. 2019", "Giesers et al. 2019, A&A 632, A3, arXiv:1909.04050"),
    "https://doi.org/10.3847/2041-8213/ae7a5c": ("Discovery paper", "The oMEGACat BH-2 discovery paper, doi:10.3847/2041-8213/ae7a5c, arXiv:2606.18350"),
    "https://science.nasa.gov/missions/hubble/nasas-hubble-discovers-first-of-star-clusters-missing-black-holes/": ("NASA", "NASA Science, Hubble release on Omega Centauri's black hole"),
    "https://www.researchgate.net/publication/389647725_Mixed_Origins_Strong_Natal_Kicks_for_Some_Black_Holes_and_None_for_Others": ("Nagarajan & El-Badry", "Nagarajan & El-Badry, arXiv:2411.16847, Table 1"),
    "https://doi.org/10.1051/0004-6361/202142465": ("GRAVITY 2022", "GRAVITY Collaboration 2022, A&A 657, L12, arXiv:2112.07478"),
    "https://doi.org/10.3847/2041-8213/ac6674": ("EHT 2022", "Event Horizon Telescope Collaboration 2022, ApJL 930, L12"),
    "https://academic.oup.com/mnras/article/551/2/stag1022/8700975": ("Crook-Mansour et al. 2026", "Crook-Mansour et al. 2026, MNRAS 551, stag1022, arXiv:2605.14003"),
    "https://stellarcollapse.org/sites/default/files/table.pdf": ("Wiktorowicz & Belczynski", "Wiktorowicz & Belczynski, table of black hole binaries (stellarcollapse.org, 1 Oct 2014)"),
    "https://doi.org/10.1038/s41586-019-0999-4": ("Pietrzynski et al. 2019", "Pietrzynski et al. 2019, Nature 567, 200 (the LMC's distance)"),
    "https://www.nature.com/articles/s41550-022-01730-y": ("Shenar et al. 2022", "Shenar et al. 2022, Nat. Astron. 6, 1085, arXiv:2207.07675"),
    "https://arxiv.org/abs/2111.08720": ("Pechetti et al. 2022", "Pechetti et al. 2022, arXiv:2111.08720"),
    "https://arxiv.org/abs/2604.24084": ("Graham 2026", "Graham 2026, arXiv:2604.24084"),
    "https://doi.org/10.3847/0004-637X/831/2/134": ("van den Bosch 2016", "van den Bosch 2016, ApJ 831, 134 (VizieR J/ApJ/831/134)"),
    "https://ora.ox.ac.uk/objects/uuid:b9be5b40-738c-4362-bb05-a32efc57f4e0": ("Nguyen et al. 2019", "Nguyen et al. 2019, ApJ 872, 104, arXiv:1901.05496"),
    "https://arxiv.org/abs/1911.09678": ("Greene, Strader & Ho 2020", "Greene, Strader & Ho 2020, ARA&A 58, 257, arXiv:1911.09678"),
    "https://academic.oup.com/mnras/article/486/4/4710/5484896": ("Sellwood, Shen & Li 2019", "Sellwood, Shen & Li 2019, MNRAS 486, 4710 (M33's distance only)"),
    "https://doi.org/10.3847/1538-4357/abe6a9": ("Binder et al. 2021", "Binder et al. 2021, doi:10.3847/1538-4357/abe6a9"),
    "https://doi.org/10.1146/annurev-astro-052722-105936": ("ARA&A review", "The Evolution of Massive Binary Stars, ARA&A, doi:10.1146/annurev-astro-052722-105936"),
    "https://doi.org/10.1093/mnras/staf956": ("Annuar et al. 2025", "Annuar et al. 2025, MNRAS 540, 3827, arXiv:2506.08527, Table 1"),
    "https://arxiv.org/abs/0906.0772": ("Goulding & Alexander 2009", "Goulding & Alexander 2009, arXiv:0906.0772 (the AGN identification and distance)"),
    "https://arxiv.org/abs/2110.08476": ("Nguyen et al. 2022", "Nguyen et al. 2022, arXiv:2110.08476"),
    "https://academic.oup.com/mnras/article/530/3/3240/7657817": ("MNRAS 530, 3240", "MNRAS 530, 3240 (2024), not opened: the publisher refuses automated readers"),
    "https://arxiv.org/abs/1804.02399": ("Ahn et al. 2018", "Ahn et al. 2018, arXiv:1804.02399"),
    "https://arxiv.org/abs/1703.09221": ("Ahn et al. 2017", "Ahn et al. 2017, arXiv:1703.09221"),
    "https://arxiv.org/abs/2601.14499": ("Nosirov et al. 2026", "Nosirov et al. 2026, arXiv:2601.14499"),
    "https://zenodo.org/records/19181131": ("Zenodo catalogue", "Mueller-Horn et al., Zenodo record 19181131 (the MS+BH catalogue)"),
    "https://doi.org/10.1051/0004-6361/202557587": ("Mueller-Horn et al.", "Mueller-Horn et al., A&A, doi:10.1051/0004-6361/202557587"),
    "https://arxiv.org/html/2512.20087v1": ("arXiv:2512.20087", "arXiv:2512.20087 (dark companions from eclipse timing and astrometry)"),
    "https://doi.org/10.3847/1538-4357/ac7965": ("Mereghetti et al. 2022", "Mereghetti et al. 2022, ApJ 934, 62, Table 1, relaying Soto et al. 2007"),
}
ARXIV_OF = {"https://www.researchgate.net/publication/389647725_Mixed_Origins_Strong_Natal_Kicks_for_Some_Black_Holes_and_None_for_Others":
            "https://arxiv.org/abs/2411.16847"}
WRONG = "https://doi.org/10.1103/PhysRevLett.132.191403"   # the VFTS 243 natal-kick paper, cited on the M33 X-7 row

# The only places a tab's value differs from the owner's sheet. name -> {field: new value}, plus "why".
CHANGES = {
    "M33 X-7": {
        "mass_detail": "11.4 (+3.3 / −1.7)",
        "sources": [("Ramachandran et al. 2022", "Ramachandran et al. 2022, A&A 667, A77, arXiv:2208.07773",
                     "https://arxiv.org/abs/2208.07773"),
                    ("Sellwood, Shen & Li 2019", CITE["https://academic.oup.com/mnras/article/486/4/4710/5484896"][1],
                     "https://academic.oup.com/mnras/article/486/4/4710/5484896")],
        "why": "The sheet cited doi:10.1103/PhysRevLett.132.191403, which is a paper on VFTS 243. The mass, period and "
               "840 kpc are Ramachandran et al. 2022 (11.4 +3.3/-1.7 Msun, P 3.45301 d, an O9 II donor), now cited. "
               "The older value is 15.65 +/- 1.45 (Orosz et al. 2007)."},
    "M59-UCD3": {
        "mass_detail": "4.2 million (+2.1 / −1.7 million)", "pc": 16500000.0, "basis": "Adopted host distance 16.5 Mpc, the one the mass was derived at.",
        "why": "The sheet had 14.9 Mpc, which is the Greene, Strader & Ho review's table. Ahn et al. 2018 derive the "
               "4.2 (+2.1/-1.7) million Msun at 16.5 Mpc and say so (M59's own distance is 14.9 +/- 0.4; at that "
               "distance the mass would be 10% lower). Moved to 16.5 so mass and distance are one study's."},
    "LMC X-3": {
        "mass_detail": "6.98 ± 0.56",
        "extra_sources": [("Orosz et al. 2014", "Orosz et al. 2014, arXiv:1402.0085", "https://arxiv.org/abs/1402.0085")],
        "period": 1.7,
        "why": "The cited table prints 7.00 +/- 0.32 Msun and 40.8 h. The sheet's 6.98 is Orosz et al. 2014 "
               "(6.98 +/- 0.56), now cited. The sheet's 1.705 d period was not found in a source opened; the owner "
               "ruled on 4 Dec 2026 for the table's 40.8 h, 1.700 d."},
    "LMC X-1": {"mass_detail": "10.91 ± 1.55", "why": "Agrees with the cited table (10.91 +/- 1.55 Msun, 93.84 h, O7/O8)."},
    "VFTS 243": {
        "mass_detail": "10.1 (+2.0 / −2.1), assuming a random orientation. Minimum 8.7 ± 0.5",
        "why": "Agrees with Shenar et al. 2022 (read as arXiv:2207.07675): 10.1 is a posterior median, the measured "
               "quantity is the minimum mass 8.7 +/- 0.5. P 10.4031 +/- 0.0004 d, e 0.017, O7 V."},
    "GX 339−4": {
        "pc": 10000.0,
        "basis": "10 kpc (8 to 12), the distance the cited paper adopts. It quotes 8.4 ± 0.9 kpc, a NuSTAR and Swift "
                 "spectral model, from Parker et al. 2016. BlackCAT: > 5 kpc.",
        "why": "Mass, period and donor agree with BlackCAT entry 5. The sheet had 8.4 +/- 0.9 kpc, which the cited "
               "paper (Crook-Mansour et al. 2026) only quotes from Parker et al. 2016; it adopts 10 kpc with a "
               "uniform 8 to 12, and the owner ruled for that on 4 Dec 2026. The row moves from rank 26 to after "
               "GRS 1915+105."},
    "M60-UCD1": {
        "mass_detail": "21 million (+14 / −7 million)",
        "extra_sources": [("Seth et al. 2014", "Seth et al. 2014, Nature 513, 398, arXiv:1409.4769", "https://arxiv.org/abs/1409.4769")],
        "why": "The sheet cited only the review, which tabulates log M = 7.3. Seth et al. 2014 is the measurement "
               "(2.1 +1.4/-0.7 x 10^7 Msun at 16.5 Mpc), now cited."},
    "M59cO": {"mass_detail": "5.8 million (+2.5 / −2.8 million, 3σ)",
              "why": "Agrees with Ahn et al. 2017 (5.8 +2.5/-2.8 x 10^6 Msun, 3 sigma, at 16.5 Mpc)."},
    "NGC 300 X-1": {
        "pc": 2000000.0, "basis": "Host distance 2.0 Mpc, assumed by the cited paper.",
        "why": "Mass 17 +/- 4, period 32.7921 h and the Wolf-Rayet donor agree with Binder et al. 2021. The sheet had "
               "1.87 (+0.115/-0.108) Mpc, which is not in that paper and whose origin was not found; the paper "
               "assumes 2.0 Mpc, and the owner ruled for that on 4 Dec 2026, so mass and distance are one study's."},
}
# What the check found for a row and left as the sheet has it.
FOUND = {
    "Gaia BH1": "Mass and period agree with El-Badry et al. 2023 (arXiv:2209.06833). 477 pc is Nagarajan & El-Badry's "
                "Table 1 (0.477 +/- 0.004 kpc); the discovery paper prints 480 pc and ESA 1560 ly.",
    "Gaia BH2": "Agrees with the discovery paper (arXiv:2302.07880) and Nagarajan & El-Badry's Table 1.",
    "Gaia BH3": "Agrees with the discovery paper (arXiv:2404.10486).",
    "OGLE-2011-BLG-0462": "Agrees with Sahu et al. 2025 (7.15 +/- 0.83 Msun, 1.52 +/- 0.15 kpc). The position is Sahu "
                          "et al. 2022 (arXiv:2201.13296).",
    "Cygnus X-1": "Agrees with Miller-Jones et al. 2021 (21.2 +/- 2.2 Msun, 2.22 +0.18/-0.17 kpc). Prabu et al. 2026 "
                  "reuses both unchanged.",
    "GS 2000+25 (QZ Vul)": "DISTANCE IN QUESTION, left as the sheet has it (owner, 4 Dec 2026). Mass, period and donor agree with BlackCAT entry 13. The distance departs from it on "
                           "purpose: BlackCAT has 2.7 +/- 0.7 kpc; 2.0 (+0.6/-0.4) is what Rodriguez et al. 2020 adopt "
                           "from Harlaftis et al. At 2.7 kpc the row would rank after XTE J1650-500.",
    "XTE J1859+226": "DISTANCE IN QUESTION, left as the sheet has it (owner, 4 Dec 2026). Mass and donor agree with BlackCAT entry 31, which also lists a newer period of 6.624 h. The "
                     "distance departs from it on purpose: BlackCAT has 12.5 +/- 1.5 kpc; 6.3 +/- 1.7 is Nagarajan & "
                     "El-Badry's Table 1 (ellipsoidal, from Hynes et al.). At 12.5 kpc the row would rank after "
                     "GRS 1915+105.",
    "MAXI J1305-704": "Agrees with BlackCAT entry 53, which lists two periods: 9.5 +/- 0.1 h (the sheet's) and a "
                      "newer 9.74 +/- 0.04 h.",
    "MAXI J1820+070": "Agrees with BlackCAT entry 63 (the radio parallax of its two distances).",
    "NGC 3201 / ACS 12560": "Agrees with Giesers et al. 2019. The 4.74 +/- 0.04 kpc is Baumgardt et al. 2019, quoted "
                            "by Paduano et al. 2022.",
    "NGC 3201 / ACS 21859": "Agrees with Giesers et al. 2019. The 4.74 +/- 0.04 kpc is Baumgardt et al. 2019, quoted "
                            "by Paduano et al. 2022.",
    "oMEGACat BH-2": "Agrees with the discovery paper (arXiv:2606.18350), which calls it 'almost certain to be a black "
                     "hole'. The paper gives the period as 94 (+63/-42) yr and prints no distance: 18,000 ly is NASA's.",
    "Sagittarius A*": "Agrees with GRAVITY 2022: (4.297 +/- 0.012) million Msun, 8277 +/- 9 pc statistical, about "
                      "30 pc systematic.",
    "B023-G078 (M31 cluster)": "Mass agrees with Pechetti et al. 2022, who place M31 at 0.77 Mpc; the sheet's 0.75 "
                               "Mpc is Graham 2026's distance for M31.",
    "NGC 205 (M110) nucleus": "Agrees with Nguyen et al. 2019: 6.8 (+95.6/-6.7) thousand Msun at 3 sigma. The paper "
                              "calls it a first detection and hedges it: a 5 km/s error in the dispersion would erase "
                              "it. The 0.82 Mpc is Nguyen et al. 2018 (arXiv:1711.04314).",
    "NGC 5102 nucleus": "Agrees with Nguyen et al. 2019: 9.12 (+1.84/-1.53) x 10^5 Msun, 3 sigma; 3.2 Mpc is Nguyen "
                        "et al. 2018. Graham 2026 has log M = 6.06 at 4.0 Mpc.",
    "NGC 5206 nucleus": "Agrees with Nguyen et al. 2019: 6.31 (+1.06/-2.74) x 10^5 Msun, 3 sigma; 3.5 Mpc is Nguyen "
                        "et al. 2018. Graham 2026 has log M = 5.76 at 3.2 Mpc.",
    "NGC 3593 nucleus": "Agrees with Nguyen et al. 2022: 2.40 (+1.87/-1.05) million Msun (3 sigma), ALMA CO(2-1), "
                        "7 +/- 2 Mpc.",
    "M63 (NGC 5055) nucleus": "Agrees with van den Bosch 2016, Table 2. The measurement is Blais-Ouellette et al. "
                              "2004, a gas rotation curve.",
    "M51b (NGC 5195) nucleus": "Agrees with Annuar et al. 2025, Table 1. The mass is Goulding et al. 2010 "
                               "(arXiv:1003.3015), who call it poorly determined.",
    "NGC 1792 nucleus": "Agrees with Annuar et al. 2025, Table 1. The mass is Goulding et al. 2010 "
                        "(arXiv:1003.3015), who say it should be considered a lower limit.",
    "V Puppis tertiary": "Agrees with arXiv:2512.20087, which calls it 'a promising stellar-mass black-hole "
                         "candidate' and says 'a definitive conclusion is not yet possible': a B star would explain "
                         "the third light. The 320 +/- 10 pc is Budding et al. 2021 (arXiv:2102.00362).",
    "OGLE-00-BUL-43": "Agrees with Mereghetti et al. 2022, Table 1, which relays Soto et al. 2007 (not opened). The "
                      "bulge-source model has its own mass, 2 (+6/-1.5) Msun.",
}
C_BLACKCAT = "Agrees with BlackCAT entry {}, read " + CHECKED.title() + "."
C_GRAHAM = "Agrees with Graham 2026, Table {} (distance, log M, its error, morphology)."
C_VDB = "Agrees with van den Bosch 2016, Table 2."
C_ANNUAR = "CONFIRMED BY ACTIVITY ALONE: an active nucleus was identified; no orbit or gas motion measures the black " \
           "hole. Agrees with Annuar et al. 2025, Table 1. The mass is Goulding et al. 2010 (arXiv:1003.3015), from " \
           "a host scaling relation."
N_ACTIVITY = " Confirmed by nuclear activity alone: the black hole's mass is not measured."
N_BASIS = {"GS 2000+25 (QZ Vul)": " BlackCAT lists 2.7 ± 0.7 kpc; the row would then rank after XTE J1650-500.",
           "XTE J1859+226": " At BlackCAT's 12.5 kpc the row would rank after GRS 1915+105."}
VDB = ("van den Bosch 2016", "van den Bosch 2016, ApJ 831, 134 (VizieR J/ApJ/831/134)", "https://doi.org/10.3847/0004-637X/831/2/134")
ANNUAR = ("Annuar et al. 2025", "Annuar et al. 2025, MNRAS 540, 3827, arXiv:2506.08527, Table 1", "https://arxiv.org/abs/2506.08527")
C_GAS = "ADDED on the owner's decision, 4 Dec 2026; not on the owner's sheet. ROUGH: a gas-kinematic mass from " \
        "Beifiori et al. 2012 (MNRAS 419, 2497), as van den Bosch 2016's Table 2 gives it with its distance; that " \
        "paper was not opened. Graham 2026 does not list the galaxy."
# Rows the owner's sheet lacks, added on the owner's decision of 4 Dec 2026 (validation.md, 'Added').
# (name, van den Bosch key or None, Mpc, distance error, log M, its error, method, notes, checked, sources)
ADDED = [
    ("NGC 4565 nucleus", None, 10.0, None, 7.56, None, "Nuclear activity (Seyfert 2)",
     "Active nucleus in an edge-on spiral.",
     "ADDED on the owner's decision, 4 Dec 2026; not on the owner's sheet. Distance and log M are Annuar et al. 2025, "
     "Table 1, which takes the mass from McKernan et al. 2010; that paper was not opened, so how the mass was "
     "obtained is NOT CHECKED.", [ANNUAR]),
    ("NGC 4486B nucleus", "NGC4486B", 16.5, 0.6, 8.60, 0.02, "Stellar dynamics",
     "Compact elliptical companion of M87.",
     "ADDED on the owner's decision, 4 Dec 2026; not on the owner's sheet. van den Bosch 2016, Table 2: stellar "
     "dynamics, Saglia et al. 2016 (ApJ 818, 47), not opened. Graham 2026 does not list the galaxy.", [VDB]),
] + [(f"NGC {n} nucleus", f"NGC{n}", d, e, lm, le, "Gas dynamics",
      "Rough gas-kinematic mass; treat as an estimate.", C_GAS, [VDB])
     for n, d, e, lm, le in ((7331, 12.2, 1.2, 8.02, 0.18), (4203, 14.1, 1.4, 7.82, 0.26), (5005, 14.6, 1.5, 8.27, 0.23),
                             (4143, 14.8, 1.5, 7.92, 0.36), (4278, 15.0, 1.5, 7.96, 0.27), (3992, 15.3, 1.5, 7.51, 0.28),
                             (3953, 15.4, 1.5, 7.33, 0.29), (4698, 16.4, 1.6, 7.76, 0.16))]


def added_rows():
    vdb = json.loads((RES / "vdb.json").read_text(encoding="utf-8"))["rows"]
    out = []
    for name, key, mpc, err, logm, lerr, method, notes, checked, sources in ADDED:
        if key:
            v = vdb[key]
            assert (float(v["Dist"]), float(v["logBHMass"]), float(v["E_logBHMass"])) == (mpc, logm, lerr), name
            ra, dec, where = float(v["_RA"]), float(v["_DE"]), "SIMBAD, as VizieR J/ApJ/831/134 gives it"
        else:
            ra, dec, where = 189.08668333, 25.98739167, P_SIMBAD.format("NGC 4565")
        out.append(dict(
            sheet_rank=None, name=name, status="Confirmed", mass_class="Supermassive", mass=int(sig(10 ** logm, 3)),
            mass_detail=f"log₁₀ M = {logm:.2f}" + (f" ({lerr:.2f} dex)" if lerr else " (no error given)"),
            system="Galaxy nucleus", method=method, companion="", period=None, pc=sig(mpc * 1e6, 7),
            basis=f"Host distance {mpc:g}" + (f" ± {err:g}" if err else "") + " Mpc.", notes=notes, ra=ra, dec=dec,
            urls=[], position_source=where, checked=checked, source="; ".join(s[1] for s in sources),
            links="\n".join(f"{s[0]}: {s[2]}" for s in sources), added=True))
    return out
C_SURVEY = "Agrees with the Zenodo catalogue in every column; the catalogue's 92 flagged, over-3-Msun rows within " \
           "this distance are the 92 here."
C_NOSIROV = "Agrees with Nosirov et al. 2026 and the Gaia archive. The paper names these five, calls their solutions " \
            "'likely spurious', and adds that they 'cannot be ruled out as genuine black holes without further " \
            "observations'."
P_SHEET_VDB = "SIMBAD, as VizieR J/ApJ/831/134 gives it (the owner's sheet's value)"
P_SHEET_GAIA = "Gaia DR3 (the owner's sheet's value)"
P_SIMBAD = "SIMBAD ({}), through the CfA Sesame resolver, " + CHECKED.title()
# Positions the owner's sheet lacks and SIMBAD does not hold. name -> (RA, Dec, source)
POSITIONS = {
    "NGC 3201 / ACS 12560": (154.40454, -46.41537, "Giesers et al. 2019, Table 3"),
    "NGC 3201 / ACS 21859": (154.41347, -46.40691, "Giesers et al. 2019, Table 3"),
    "oMEGACat BH-2": (201.704774, -47.480898, "The discovery paper (arXiv:2606.18350), epoch 2002.5"),
    "M59-UCD3": (190.50940891, 11.64691931, "M59's centre (SIMBAD, NGC 4621): the dwarf is about 2 arcmin from it "
                                            "and SIMBAD did not resolve its name"),
    "OGLE-00-BUL-43": (272.179333, -32.410972, "OGLE Early Warning System, 2000-BUL-43 (18:08:43.04 -32:24:39.5)"),
    "Gaia DR3 4318384355378007424": (294.0057292155468, 15.59871595756036, "Gaia DR3 archive, " + CHECKED.title()),
    "Gaia DR3 4269379774976572160": (286.95038827170777, 4.287781177750233, "Gaia DR3 archive, " + CHECKED.title()),
    "Gaia DR3 4039831777499368960": (266.75356473629233, -37.69815287553137, "Gaia DR3 archive, " + CHECKED.title()),
    "Gaia DR3 2021981409373336448": (295.17728787935164, 26.114698280243225, "Gaia DR3 archive, " + CHECKED.title()),
    "Gaia DR3 4114677389434590720": (259.6622417554194, -22.83283214087656, "Gaia DR3 archive, " + CHECKED.title()),
}


def sig(x, n=6):
    return 0 if not x else round(x, n - 1 - int(math.floor(math.log10(abs(x)))))


def galactic(ra, dec):
    """ICRS -> galactic (l, b), degrees; the IAU pole (192.85948, 27.12825) and l of the celestial pole 122.93192."""
    a, d, ag, dg = (math.radians(v) for v in (ra, dec, 192.85948, 27.12825))
    b = math.asin(math.sin(d) * math.sin(dg) + math.cos(d) * math.cos(dg) * math.cos(a - ag))
    lon = 122.93192 - math.degrees(math.atan2(math.cos(d) * math.sin(a - ag),
                                              math.sin(d) * math.cos(dg) - math.cos(d) * math.sin(dg) * math.cos(a - ag)))
    return round(lon % 360.0, 5), round(math.degrees(b), 5)


def xyz(lon, lat, r):
    lo, la = math.radians(lon), math.radians(lat)
    return [sig(r * math.cos(la) * math.cos(lo)), sig(r * math.cos(la) * math.sin(lo)), sig(r * math.sin(la))]


def sexagesimal(text):
    h, d = text.split()
    hh, mm, ss = (float(v) for v in h.split(":"))
    sign = -1 if d.startswith("-") else 1
    dd, dm, ds = (abs(float(v)) for v in d.split(":"))
    return round((hh + mm / 60 + ss / 3600) * 15, 6), round(sign * (dd + dm / 60 + ds / 3600), 6)


def read_sheet(title):
    import openpyxl
    out = []
    for row in openpyxl.load_workbook(XLSX)[title].iter_rows(min_row=7):
        v = [c.value for c in row[1:]]
        if not isinstance(v[0], (int, float)):
            continue
        urls = [(c.hyperlink.target if c.hyperlink else c.value) for c in row[17:19] if c.value]
        out.append(dict(sheet_rank=int(v[0]), name=v[1], status=v[3], mass_class=v[4], mass=v[5], mass_detail=v[6] or "",
                        system=v[7] or "", method=v[8] or "", companion=v[9] or "", period=v[10], pc=float(v[11]),
                        basis=v[12] or "", notes=v[13] or "", ra=v[14], dec=v[15], urls=urls))
    return out


def research():
    blackcat = json.loads((RES / "blackcat.json").read_text(encoding="utf-8"))
    graham = json.loads((RES / "graham.json").read_text(encoding="utf-8"))
    sesame = json.loads((RES / "sesame_positions.json").read_text(encoding="utf-8"))
    g_table = {re.sub(r"\s+", "", k.split("/")[0]).upper().replace("NGC0", "NGC"): v["table"] for k, v in graham.items()}
    g_table.update({re.sub(r"\s+", "", k.split("/")[1]).upper(): v["table"] for k, v in graham.items() if "/" in k})
    out, changed = {}, []
    for title, key in (("Confirmed", "confirmed"), ("Including candidates", "candidates")):
        rows = read_sheet(title)
        if key == "candidates":
            rows = [r for r in rows if r["status"] != "Confirmed"]
        else:
            rows += added_rows()
        for r in rows:
            name, first, inferred = r["name"], (r["urls"] or [""])[0], {}
            if r.get("added"):
                r["l"], r["b"] = galactic(r["ra"], r["dec"])
                r["ly"] = sig(r["pc"] * LY_PER_PC)
                r["inferred"] = {"Distance rank": N_RANK, "Distance (ly)": N_LY, "Mass (Msun)": N_LOGM,
                                 **{h: N_LB for h in HEADERS[12:14]}, **{h: N_XYZ for h in XYZ}}
                continue
            r["basis"] += N_BASIS.get(name, "")
            if "staf956" in first:
                r["notes"] += N_ACTIVITY
            ch = CHANGES.get(name, {})
            for f in ("mass_detail", "pc", "basis", "period"):
                if f in ch and ch[f] != r[f]:
                    changed.append([name, f, r[f], ch[f]])
                    r[f] = ch[f]
            # sources
            if "sources" in ch:
                src = ch["sources"]
                changed.append([name, "source", WRONG, src[0][2]])
            else:
                assert WRONG not in r["urls"], name
                src = [(*CITE.get(u, ("BlackCAT", "BlackCAT")), ARXIV_OF.get(u, u)) for u in r["urls"]]
                assert all(s[1] != "BlackCAT" or "BlackCAT/info" in s[2] for s in src), name
                src += ch.get("extra_sources", [])
            m = re.search(r"BlackCAT/info\.php\?id=(\d+)", first)
            if m:
                src[0] = ("BlackCAT", f"BlackCAT (Corral-Santana et al. 2016, A&A 587, A61), entry {m.group(1)}", first)
            if "staf956" in first:
                src.append(("Goulding et al. 2010", "Goulding et al. 2010, MNRAS 406, 597, arXiv:1003.3015 (the mass)",
                            "https://arxiv.org/abs/1003.3015"))
            r["source"] = "; ".join(s[1] for s in src)
            r["links"] = "\n".join(f"{s[0]}: {s[2]}" for s in src)
            # checked
            if name in CHANGES:
                kinds = {c[1] for c in changed if c[0] == name} - {"period"} | ({"pc"} if "period" in ch else set())
                r["checked"] = ("CHANGED from the owner's sheet. " if kinds - {"mass_detail"} else
                                "Mass detail completed from the source. " if kinds else "") + ch["why"]
            elif name in FOUND:
                r["checked"] = FOUND[name]
            elif m:
                r["checked"] = C_BLACKCAT.format(m.group(1))
            elif "2604.24084" in first:
                k = re.search(r"\((NGC \d+[A-Z]?)\)", name) or re.match(r"(NGC \d+[A-Z]?|Circinus)", name)
                r["checked"] = C_GRAHAM.format(g_table[k.group(1).replace(" ", "").upper()])
            elif "831/2/134" in first:
                r["checked"] = C_VDB
            elif "staf956" in first:
                r["checked"] = C_ANNUAR
            elif "zenodo" in first:
                r["checked"] = C_SURVEY
            elif "2601.14499" in first:
                r["checked"] = C_NOSIROV
            else:
                raise AssertionError(f"no check recorded for {name}")
            # position
            if r["ra"] is not None:
                r["position_source"] = P_SHEET_GAIA if ("Gaia" in name or "zenodo" in first) else P_SHEET_VDB
                if name == "OGLE-2011-BLG-0462":
                    r["position_source"] = "Sahu et al. 2022, arXiv:2201.13296 (the owner's sheet's value)"
                if name == "V Puppis tertiary":
                    r["position_source"] = "SIMBAD, V Pup (the owner's sheet's value)"
            elif name in POSITIONS:
                r["ra"], r["dec"], r["position_source"] = POSITIONS[name]
            elif m:
                r["ra"], r["dec"] = sexagesimal(blackcat[m.group(1)]["radec"])
                r["position_source"] = f"BlackCAT entry {m.group(1)}"
            else:
                s = sesame[name]
                assert s["ra"] is not None, name
                r["ra"], r["dec"], r["position_source"] = s["ra"], s["dec"], P_SIMBAD.format(re.sub(r"\s+", " ", s["main_id"]))
            r["l"], r["b"] = galactic(r["ra"], r["dec"])
            r["ly"] = sig(r["pc"] * LY_PER_PC)
            r["pc"] = sig(r["pc"], 7)
            if isinstance(r["mass"], float):
                r["mass"] = sig(r["mass"], 6)
            if isinstance(r["period"], float):
                r["period"] = sig(r["period"], 8)
            for h in ("Distance rank", "Distance (ly)", *HEADERS[12:14], *XYZ):
                inferred[h] = {"Distance rank": N_RANK, "Distance (ly)": N_LY}.get(h, N_XYZ if h in XYZ else N_LB)
            if "zenodo" in first or "2601.14499" in first or name == "V Puppis tertiary":
                inferred["Distance (pc)"] = N_PLX
            if r["mass_detail"].startswith("log"):
                inferred["Mass (Msun)"] = N_LOGM
            if name == "oMEGACat BH-2":
                inferred["Orbital period (days)"] = "INFERRED: 94 years x 365.25 days. The paper gives 94 (+63 / -42) years."
            r["inferred"] = inferred
        rows.sort(key=lambda r: (r["pc"], r["name"]))
        for i, r in enumerate(rows, 1):
            r["rank"] = i
        assert len({r["name"] for r in rows}) == len(rows)
        out[key] = rows
    out["changed"] = changed
    return out


def tabs(lst):
    plans = []
    for tab, key in ((CONFIRMED_TAB, "confirmed"), (CANDIDATE_TAB, "candidates")):
        rows, inferred = [], {}
        for r in lst[key]:
            b = lambda v: "" if v is None else v
            rows.append([r["name"], r["rank"], r["status"], r["mass_class"], r["ly"], r["pc"], b(r["mass"]),
                         r["mass_detail"], r["system"], r["method"], r["companion"], b(r["period"]), r["l"], r["b"],
                         r["ra"], r["dec"], *xyz(r["l"], r["b"], r["ly"]), r["basis"], r["notes"],
                         r["position_source"], r["source"], r["checked"], b(r["sheet_rank"]), r["links"]])
            inferred.update({f"{r['name']}|{h}": n for h, n in r["inferred"].items()})
        assert all(len(r) == len(HEADERS) for r in rows), tab
        headers = list(HEADERS)
        if key == "candidates":
            headers[0] = "Candidate"
        plans.append(dict(tab=tab, headers=headers, rows=rows, inferred=inferred, distance="Distance (ly)"))
    return plans


def sp_column_rows():
    both = f"{CONFIRMED_TAB}, {CANDIDATE_TAB}"
    return [
        [f"{both}: the lists, and every column but those below",
         "The owner's sheet of the 100 nearest confirmed black holes and the 100 nearest including candidates "
         "(data/nearest_black_holes/Nearest_Black_Holes.xlsx, compiled 2 Dec 2026; its Field guide tab states the "
         "rules). Each row's Source names what it was read from: BlackCAT (20 X-ray binaries), Graham 2026 "
         "arXiv:2604.24084 (39 nuclei), van den Bosch 2016 (6), Annuar et al. 2025 with Goulding et al. 2010 (11 "
         "active nuclei), the Mueller-Horn et al. Zenodo catalogue 19181131 (92 candidates), Nosirov et al. 2026 "
         "(5), and single papers for the rest. Checked on " + CHECKED + " against those sources "
         "(data/nearest_black_holes/validation.md); every row's Checked cell says what was compared and what was "
         "found. Changed from the owner's sheet: M33 X-7's citation (it named a paper on VFTS 243), M59-UCD3's "
         "distance (14.9 to 16.5 Mpc, the distance its mass was derived at), and citations added where the cited "
         "work only relayed the number.",
         "High that a value is its source's: 190 of 199 rows were compared cell by cell with a table fetched that "
         "day. Lower that the list is the nearest hundred: it is the nearest KNOWN, it mixes compilations with "
         "different distance scales, and membership past the Local Group depends on which compilation is preferred "
         "(validation.md, 'Left out'). 'Confirmed' for the eleven active nuclei means an active nucleus was "
         "identified; their masses are from host scaling relations and nothing measures them",
         "data/nearest_black_holes/build.py rebuilds list.json from the owner's sheet and research/*.json; the "
         "row's Links"],
        [f"{both}: Distance (ly), Distance rank, Galactic l and b, X Y Z; Distance (pc) of a Gaia candidate; Mass "
         "(Msun) where Mass detail is a logarithm",
         "INFERRED (orange). Distance (ly): parsecs x 3.261563777. Rank: by distance within the tab, ties by name. "
         "l, b: RA and Dec through the ICRS-to-galactic rotation. X, Y, Z: distance x the unit vector toward "
         "(l, b), Sun at the origin. Distance (pc) of a survey or likely-spurious candidate and of V Puppis: "
         "1000 / parallax in mas, no prior, no zero-point correction. Mass (Msun) of a nucleus: 10 to the power of "
         "the source's log M, to three figures.",
         "As good as the distance, which for a galaxy or cluster member is its host's. A parallax of a likely "
         "spurious source is not a distance at all: those five rows are placed where the catalogue says, and the "
         "authors doubt it",
         "Recompute from the row's Distance (pc), RA and Dec"],
        [f"{both}: RA, Dec, Position source",
         "The owner's sheet's position where it has one (SIMBAD by way of VizieR J/ApJ/831/134 for nuclei; Gaia DR3 "
         "for Gaia sources). The 38 confirmed rows and 6 candidates it leaves blank were filled on " + CHECKED +
         ": BlackCAT's position for its 20 binaries, SIMBAD through the CfA Sesame resolver "
         "(research/sesame_positions.json), the Gaia DR3 archive for the five likely-spurious sources, and the "
         "paper named in Position source for the rest. M59-UCD3 is placed at M59's centre.",
         "High; arcsecond or better except M59-UCD3 (2 arcmin). A nucleus is placed at its galaxy's catalogued "
         "centre",
         "simbad.cds.unistra.fr; gea.esac.esa.int for a Gaia DR3 source_id"],
    ]


def sp_lines(plans, lst, n_orange):
    return [
        "",
        f"BLACK HOLE TABS ADDED, {DATE} (data/nearest_black_holes/, log write_log.json).",
        "Why: a model of where the nearest black holes are, relative to the Solar System. "
        + "; ".join(f"{p['tab']}: {len(p['rows'])} rows in {len(p['headers'])} columns" for p in plans) + ".",
        "The lists are the owner's sheet (data/nearest_black_holes/Nearest_Black_Holes.xlsx), checked on " + CHECKED +
        " against the sources it names. Distances are from the Sun, in light years and parsecs. The owner's "
        "inclusive list holds one confirmed object, Gaia BH1; it is on the first tab only, so the second holds 99.",
        "Changed from the owner's sheet: " + "; ".join(
            f"{n} {f}: {str(a)[:60]} -> {str(b_)[:60]}" for n, f, a, b_ in lst["changed"]) +
        ". Everything else is the sheet's value; ranks are recomputed.",
        "Sources read: BlackCAT (astro.puc.cl/BlackCAT, all 73 entries; its 20 dynamically confirmed are the 20 on "
        "the tab); Graham 2026, arXiv:2604.24084, Tables 1 to 3; van den Bosch 2016, VizieR J/ApJ/831/134; Annuar et "
        "al. 2025, arXiv:2506.08527, Table 1; Goulding et al. 2010, arXiv:1003.3015; Goulding & Alexander 2009, "
        "arXiv:0906.0772; Zenodo record 19181131 (both catalogues); Nosirov et al. 2026, arXiv:2601.14499; the Gaia "
        "DR3 archive; and the single papers in research/check_galactic.json and research/check_extragalactic.json.",
        f"Orange (inferred) cells: {n_orange}. Each cell's note gives the method. No Wikipedia-derived cell.",
        "Known limits: validation.md. Not settled: which measured nuclei belong (NGC 4486B, NGC 4565 and several gas "
        "measurements lie nearer than the hundredth row and are not on the owner's sheet), and three distances that "
        "depart from BlackCAT on purpose (GS 2000+25, XTE J1859+226, GX 339-4).",
    ]


def revise(plan, lst):
    """Rewrite the confirmed tab where it stands: new values, row count, rules, orange boxes and notes."""
    kin = _module("kinematics_common", ROOT / "data" / "known_within_100ly" / "kinematics" / "common.py")
    gal = _module("galaxies_build", ROOT / "data" / "nearest_galaxies" / "build.py")
    bursts = _module("bursts_build", ROOT / "data" / "bursts" / "build.py")
    letter, q = kin.letter, kin.q
    gs, sid, api = kin.sheets()
    tab, headers, rows = plan["tab"], plan["headers"], plan["rows"]
    props = {s["properties"]["title"]: s["properties"] for s in
             api.get(spreadsheetId=sid, fields="sheets.properties").execute()["sheets"]}[tab]
    tid, old = props["sheetId"], props["gridProperties"]["rowCount"]
    was = gs.read_cells(sid, [f"{q(tab)}!A1:A{old}"])[f"{q(tab)}!A1:A{old}"]
    was = [r[0] for r in was]
    names = {r[0] for r in rows}
    gone = [n for n in was[1:] if n not in names]
    assert was[0] == headers[0] and not gone, f"the tab holds rows the plan lacks: {gone}"
    nrows, ncols = len(rows) + 1, len(headers)
    last = f"{letter(ncols - 1)}{nrows}"
    grey = {"style": "SOLID", "color": gs._hex_to_color(GREY_RULE)}
    reqs = [{"clearBasicFilter": {"sheetId": tid}}]
    if nrows > old:
        reqs.append({"appendDimension": {"sheetId": tid, "dimension": "ROWS", "length": nrows - old}})
    reqs += [
        {"repeatCell": {"range": gal.rng(tid, 1, nrows, 0, ncols), "cell": {"note": "", "userEnteredFormat": {
            "verticalAlignment": "TOP", "wrapStrategy": "CLIP"}},
            "fields": "note,userEnteredFormat.verticalAlignment,userEnteredFormat.wrapStrategy"}},
        {"updateBorders": {"range": gal.rng(tid, 1, nrows, 0, ncols), "top": grey, "bottom": grey, "left": grey,
                           "right": grey, "innerHorizontal": grey, "innerVertical": grey}},
    ]
    api.batchUpdate(spreadsheetId=sid, body={"requests": reqs}).execute()
    gs.invalidate_cache(sid)
    gs.update_cells(sid, {f"{q(tab)}!A1:{last}": [headers] + rows},
                    expect={f"{q(tab)}!A1": was[0], f"{q(tab)}!A2": was[1], f"{q(tab)}!A{old}": was[-1]})
    api.batchUpdate(spreadsheetId=sid, body={"requests": [
        {"setBasicFilter": {"filter": {"range": gal.rng(tid, 0, nrows, 0, ncols)}}}]}).execute()
    orange, notes = bursts.mark_and_check(gs, api, sid, plan)
    added = [r[0] for r in rows if r[headers.index("Owner's sheet rank")] == ""]
    lines = [
        "",
        f"BLACK HOLE TAB REVISED, {DATE} (data/nearest_black_holes/build.py revise): '{tab}' now {len(rows)} rows.",
        "The owner's rulings of 4 Dec 2026 on what the check found. GX 339-4: 10 kpc, the distance its cited paper "
        "adopts, in place of the 8.4 it only quotes. NGC 300 X-1: 2.0 Mpc, the distance its mass was derived at, in "
        "place of 1.87, whose origin was not found. LMC X-3: period 1.700 d (the cited table's 40.8 h) in place of "
        "1.705. GS 2000+25 and XTE J1859+226: left as they were, each marked DISTANCE IN QUESTION with BlackCAT's "
        "value in Distance basis. The eleven active nuclei: marked CONFIRMED BY ACTIVITY ALONE.",
        f"Added, {len(added)} rows not on the owner's sheet: " + ", ".join(n.replace(" nucleus", "") for n in added) +
        ". NGC 4486B (stellar dynamics, Saglia et al. 2016) and eight gas-kinematic masses of Beifiori et al. 2012 "
        "are van den Bosch 2016's Table 2 values, distance and log M together (VizieR J/ApJ/831/134, read 4 Dec "
        "2026); the eight are marked ROUGH. NGC 4565 is Annuar et al. 2025's Table 1 (arXiv:2506.08527), which takes "
        "the mass from McKernan et al. 2010; neither that paper, Saglia et al. nor Beifiori et al. was opened. "
        "Positions: SIMBAD. Confidence: medium for NGC 4486B, low for the gas masses, and unknown for NGC 4565, "
        "whose method was not checked.",
        f"The tab keeps every row and ranks them all, so it holds the hundred nearest and the {len(rows) - 100} "
        "beyond them out to 16.5 Mpc. Orange (inferred) cells on the tab: " + str(orange) + ".",
    ]
    log = json.loads(LOG.read_text(encoding="utf-8"))
    log.setdefault("revisions", []).append({
        "at": kin.now(), "tab": tab, "rows": len(rows), "orange": orange, "notes": notes, "added": added,
        "changed": lst["changed"], "sp_block": gal.append_rows(gs, api, sid, SP, lines),
        "title": gs.rename_workbook(None, gs.versioned_title())})
    gs.invalidate_cache(sid)
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    print("revised:", json.dumps(log["revisions"][-1], ensure_ascii=False)[:600])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    write = "write" in sys.argv[1:]
    lst = research()
    LIST.write_text(json.dumps(lst, indent=1, ensure_ascii=False), encoding="utf-8")
    plans = tabs(lst)
    PLAN.write_text(json.dumps(plans, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in plans:
        print(f"{p['tab']}: {len(p['rows'])} rows x {len(p['headers'])} columns; {len(p['inferred'])} orange cells; "
              f"farthest {p['rows'][-1][0]}")
    for c in lst["changed"]:
        print("changed:", c)
    if "revise" in sys.argv[1:]:
        return revise(plans[0], lst)
    if not write:
        return
    kin = _module("kinematics_common", ROOT / "data" / "known_within_100ly" / "kinematics" / "common.py")
    gal = _module("galaxies_build", ROOT / "data" / "nearest_galaxies" / "build.py")
    bursts = _module("bursts_build", ROOT / "data" / "bursts" / "build.py")
    letter, q = kin.letter, kin.q
    gs, sid, api = kin.sheets()
    meta = {s["properties"]["title"]: s["properties"] for s in
            api.get(spreadsheetId=sid, fields="sheets.properties").execute()["sheets"]}
    for p in plans:
        assert p["tab"] not in meta, f"{p['tab']} already exists"
    index, source, log = meta[AFTER]["index"], meta[SYS], {"at": kin.now(), "tabs": {}}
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
            "properties": {"pixelSize": WIDE.get(h, 115)}, "fields": "pixelSize"}} for i, h in enumerate(HEADERS)]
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
    log["sp_column_rows"] = gal.column_table_rows(gs, api, sid, meta, sp_column_rows())
    log["sp_block"] = gal.append_rows(gs, api, sid, SP, sp_lines(plans, lst, n_orange))
    lv = api.values().get(spreadsheetId=sid, range=f"{q(LG)}!A1:A3000").execute().get("values", [])
    row = len(lv) + 2
    gs.update_cells(sid, {f"{q(LG)}!A{row}": [[
        f"BLACK HOLES ({DATE}): the tab '{CONFIRMED_TAB}' lists the nearest confirmed black holes and "
        f"'{CANDIDATE_TAB}' the published candidates nearer than about 1,800 light years, by distance from the Sun. "
        "Status: Confirmed (dynamical, lensing or active-nucleus evidence), Survey candidate (a Gaia star whose "
        "scatter fits a dark companion over 3 Msun; a luminous companion or a triple can mimic it), Targeted "
        "candidate, Model-dependent candidate, Likely spurious (a Gaia parallax the authors doubt). Mass classes: "
        "stellar under 100 Msun, intermediate to a million, supermassive above. A black hole in a cluster or galaxy "
        "takes its host's distance. Orange cells are computed. Checked says what each row was compared with. "
        f"Sources on Sources & Provenance under 'BLACK HOLE TABS ADDED, {DATE}'."]]}, expect={f"{q(LG)}!A{row}": ""})
    log["legend_row"] = row
    log["title"] = gs.rename_workbook(None, gs.versioned_title())
    gs.invalidate_cache(sid)
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done:", json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    main()
