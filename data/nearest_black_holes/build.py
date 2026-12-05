# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the two black hole tabs from the owner's sheet, checked and corrected.

    python data/nearest_black_holes/build.py          what it would do; touches nothing (writes list.json, plan.json)
    python data/nearest_black_holes/build.py write    add the tabs, fill them, mark them, record them, rename the workbook
    python data/nearest_black_holes/build.py revise   rewrite the confirmed tab in place from the plan, and record it
    python data/nearest_black_holes/build.py revise-candidates   the same for the candidates tab
    python data/nearest_black_holes/build.py revise-rulings      the candidates tab again, after a ruling of the
                                                                 owner's on a disputed candidate (`REFUTED`)
    python data/nearest_black_holes/build.py revise-full-read    the candidates tab again, after the cluster papers
                                                                 read as abstracts were read in full

The rows are the owner's (`Nearest_Black_Holes.xlsx`: Confirmed, Including candidates). What
the check of 4 Dec 2026 changed is `CHANGES` below and nothing else; what it found and left
alone is in each row's `Checked` cell and in `validation.md`. The research files the check
read are in `research/`. The pattern is `data/bursts/build.py`'s: a new tab after the burst
tabs, every cell expected blank, orange boxes and notes keyed by the row's name.

The inclusive list's one confirmed row (Gaia BH1) is on the first tab only, so the second
tab holds the owner's 99 candidates; `Owner's sheet rank` keeps each row's place on the owner's
list. Since 5 Dec 2026 it also holds the disputed candidates (`DISPUTED`): clusters with a
published, unconfirmed claim of a central black hole. A claim the owner rules refuted (`REFUTED`)
comes off the tab; its entry stays in `DISPUTED`, as the record of what was read.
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


# ── Disputed candidates (the owner's ruling of 5 Dec 2026) ──────────────────────────────────────────────────────────
# A cluster with a published claim of a central black hole that is not confirmed goes on the candidates tab as a
# Disputed candidate, if it is no farther than the farthest row of either tab. Mass and distance are the most recent
# published; the others are in Mass detail, Distance basis and Checked. Read on 5 Dec 2026: research/g1.json,
# research/globular_clusters.json (what each paper says, and which were read in full and which as abstracts),
# research/baumgardt_distances.json (distance and position) and research/arxiv_titles.json (each arXiv number's paper).
def _ax(label, arxiv, journal=""):
    return (label, f"{label}, " + (journal + ", " if journal else "") + f"arXiv:{arxiv}", f"https://arxiv.org/abs/{arxiv}")


BAUMGARDT_DB = "https://people.smp.uq.edu.au/HolgerBaumgardt/globular/"
P_BAUMGARDT = "Baumgardt globular cluster database, 4th version (orbits_table.txt), read 5 Dec 2026: the cluster's centre"
S_DB = ("Baumgardt database", "Baumgardt globular cluster database, 4th version (distances of Baumgardt & Vasiliev "
        "2021, MNRAS 505, 5957)", BAUMGARDT_DB)
S_B17 = _ax("Baumgardt 2017", "1609.08794", "MNRAS 464, 2174")
S_T18 = _ax("Tremou et al. 2018", "1806.00259")
S_L13 = _ax("Lützgendorf et al. 2013", "1212.3475", "A&A 552, A49")
S_GSH = _ax("Greene, Strader & Ho 2020", "1911.09678")
C_DISPUTED = "ADDED on the owner's decision, 5 Dec 2026; not on the owner's sheet. DISPUTED: "
N_DISPUTED = "A claimed central black hole that later work contests or has not confirmed; not a confirmed black hole."
VITRAL_FULL = (
    "Vitral & Mamon's preference for an extended mass falls to 91% confidence under one of their own data cuts, and "
    "a black hole alone still fits (above 200 Msun at 95%). Vitral et al. 2022 halve the mass to about 800 Msun, find "
    "by likelihood that 'it is difficult to tell whether it is extended or not', and by mock data 'good evidence for "
    "it being extended (but not as strong as found by VM21)'; the white dwarfs are a simulation's count, not a "
    "measurement. The paper that excludes a black hole is Baumgardt 2017: the steep central density is 'in complete "
    "disagreement' with black-hole models.")
# (name, database key or None, mass, mass detail, system, method, notes, checked, sources)
DISPUTED = [
    ("G1 (Mayall II, M31 cluster)", None, 18000, "18,000 ± 5,000 (1σ); earlier 20,000 (+14,000 / −8,000)",
     "Globular cluster in M31", "Stellar dynamics",
     "Andromeda's most massive globular cluster, perhaps the stripped core of a dwarf galaxy. " + N_DISPUTED,
     C_DISPUTED + "Gebhardt, Rich & Ho 2005 fit (1.8 ± 0.5) x 10^4 Msun and put the no-black-hole model at under 3%; "
     "their 2002 paper had 2.0 (+1.4/-0.8) x 10^4. Baumgardt et al. 2003 fit the cluster with no black hole ('no need "
     "to invoke' one). Ulvestad, Greene & Ho 2007 reported radio emission; Miller-Jones et al. 2012 did not find it "
     "again and limit the X-ray source, if a black hole, to under 9,700 Msun at 95%, leaving the dynamical evidence "
     "'unaffected'. Greene, Strader & Ho 2020 list all three and call the evidence 'debated'. Nothing observational "
     "found since. van den Bosch 2016 prints log M = 5.24 for this measurement, ten times too high: it is log 4.26. "
     "All read in full (arXiv sources).",
     [_ax("Gebhardt, Rich & Ho 2005", "astro-ph/0508251", "ApJ 634, 1093"), S_GSH,
      _ax("Baumgardt et al. 2003", "astro-ph/0301469", "ApJ 589, L25"), _ax("Miller-Jones et al. 2012", "1206.5729"),
      _ax("Gebhardt, Rich & Ho 2002", "astro-ph/0209313", "ApJ 578, L41")]),
    ("M4 (NGC 6121)", "NGC_6121", 800, "800 ± 300 of dark mass; a black hole or a compact group of remnants",
     "Globular cluster centre", "Stellar proper motions",
     "The nearest globular cluster. " + N_DISPUTED,
     C_DISPUTED + "Vitral et al. 2023 'robustly measure a dark central mass of roughly 800 ± 300 Msun' and cannot tell "
     "a black hole from a group of stellar remnants of half-mass radius 0.016 pc: a black hole alone fits 792 Msun, "
     "remnants 939, and the difference between the fits is 'too small to yield significant statistics'. That small "
     "size rests on one fast star with a bright neighbour; without it the mass stays and the radius is 0.034 pc. The "
     "authors think remnants 'a more realistic solution', and their simulations make neither. No later test found. "
     "Tremou et al. 2018's earlier radio limit is under 390 Msun (3 sigma, model-dependent). Vitral et al. read in "
     "full.",
     [_ax("Vitral et al. 2023", "2305.12702"), S_T18, S_DB]),
    ("NGC 6397", "NGC_6397", 600, "600 ± 200, if the dark mass is one object",
     "Globular cluster centre", "Stellar dynamics",
     "The second-nearest globular cluster. Later studies find its dark mass spread out, not a point. " + N_DISPUTED,
     C_DISPUTED + "Kamann et al. 2016 find that a 600 ± 200 Msun black hole fits their data, and that 'a compact dark "
     "stellar component can also explain' them. Vitral & Mamon 2021 find 'robust evidence disfavoring a central IMBH' "
     "and prefer a diffuse dark subcluster of 1,000 to 2,000 Msun; Vitral et al. 2022 again prefer an extended mass, "
     "hundreds of white dwarfs. Radio limit under 610 Msun (Tremou et al. 2018). The claim is close to refuted. Read "
     "in full, the two later papers say disfavoured and never excluded: " + VITRAL_FULL + " All read in full.",
     [_ax("Kamann et al. 2016", "1602.01643", "A&A 588, A149"), _ax("Vitral & Mamon 2021", "2010.05532", "A&A 646, A63"),
      _ax("Vitral et al. 2022", "2202.01599"), S_T18, S_DB]),
    ("47 Tucanae (NGC 104)", "NGC_104", 2300, "2,300 (+1,500 / −850); later limit under 578 (3σ)",
     "Globular cluster centre", "Pulsar accelerations",
     "Most later dynamical studies find no need for the black hole; one favours it. " + N_DISPUTED,
     C_DISPUTED + "Kızıltan et al. 2017 report 'evidence for a central black hole in 47 Tuc with a mass of M ~ 2300 "
     "Msun (+1500 -850)' from pulsars: the 68% range (900 to 8,350 at 99%), from models whose stellar-mass black "
     "holes have all been ejected. Della Croce et al. 2024 find the inner kinematics 'incompatible with a central "
     "BH more massive than 578 Msun (at 3 sigma)', the most stringent dynamical limit, and say it holds for an "
     "extended dark mass too. They name Mann et al. 2020 (ApJ 893, 86; not opened), which favours 808 to 4,710 Msun, "
     "as in tension with it. van den Bosch 2016's entry is McLaughlin et al. 2006's upper limit, 1,000 to 1,500 "
     "Msun. Both read in full.",
     [_ax("Kızıltan et al. 2017", "1702.02149"), _ax("Della Croce et al. 2024", "2310.15221"), S_DB]),
    ("Omega Centauri (NGC 5139) centre", "NGC_5139", 8200,
     "At least 8,200; at least 21,100 at 99%; models prefer 39,000 to 47,000. Against: under 6,000 (3σ)",
     "Globular cluster centre", "Fast-moving stars (Hubble proper motions)",
     "The strongest case for an intermediate-mass black hole in any Milky Way cluster, and the row oMEGACat BH-2's "
     "note refers to. " + N_DISPUTED,
     C_DISPUTED + "Häberle et al. 2024 find seven fast stars in the central 3 arcsec and 'a firm lower limit of the "
     "black hole mass of ~8,200 Msun'; with accelerations 21,100 at 99%, and their models prefer 39,000 to 47,000. "
     "Bañares-Hernández et al. 2025, from stellar kinematics and pulsar accelerations, find 'the data strongly favor "
     "an extended central mass' (2 to 3 x 10^5 Msun of remnants) over a black hole, and put a 3-sigma upper limit of "
     "6 x 10^3 Msun on one: below Häberle's lower limit. They call that an 'apparent tension' and suggest, without "
     "testing it, that the extended mass raises the escape velocity by about 10% and so lowers what the fast stars "
     "need; the fast stars are not in their fit. No published model that fits both was found. No radio, X-ray or "
     "infrared counterpart. van den Bosch 2016's 8,700 is van der Marel & Anderson 2010's conditional fit; that paper "
     "concludes with an upper limit, and its distance there (4.0 kpc) is 47 Tucanae's row. Both read in full "
     "(Bañares-Hernández et al. as arXiv v6).",
     [_ax("Häberle et al. 2024", "2405.06015", "Nature 631, 285"),
      _ax("Bañares-Hernández et al. 2025", "2408.00939", "A&A 693, A104"), S_DB]),
    ("M62 (NGC 6266)", "NGC_6266", 2000, "2,000 ± 1,000 (about 2σ)",
     "Globular cluster centre", "Stellar dynamics (integrated light)",
     N_DISPUTED,
     C_DISPUTED + "Lützgendorf et al. 2013 'predict a central black hole of ... (2 ± 1) x 10^3 Msun for NGC 6266'. "
     "Abbate et al. 2019 find from pulsars a central excess of 1,200 to 6,000 Msun (3,900 the best value; no excess "
     "at 95%, and a wrong core radius 'can mimic' one) and 'can not unambiguously discriminate between an IMBH or a "
     "system of stellar mass dark remnants'. Baumgardt 2017 finds the black-hole models fit worse; radio limit under "
     "1,130 Msun (Tremou et al. 2018). All read in full.",
     [S_L13, _ax("Abbate et al. 2019", "1909.11091"), S_B17, S_T18, S_DB]),
    ("NGC 6624", "NGC_6624", 950, "At least 950 (+550 / −350); the first claim was over 7,500",
     "Globular cluster centre", "Pulsar timing",
     N_DISPUTED,
     C_DISPUTED + "Perera et al. 2017 argue from the timing of pulsar B1820-30A for a black hole 'of mass > 7,500 "
     "Msun', taking all its spin-down as acceleration (their cluster-model minimum, 60,000, was later revised to "
     "20,000). Gieles et al. 2018: 'no need for an IMBH to explain the timing observations'. Baumgardt et al. 2019 "
     "rule out more than about 3,000 Msun from the kinematics and about 1,000 with the brightness profile, and find "
     "their models cannot produce the pulsar's acceleration. Wang & Xie 2022 argue that one of 950 (+550/-350) Msun "
     "or more 'may reside in the cluster center'; the mass here is theirs, the most recent: a minimum, its range "
     "from the error on the pulsar's position, with remnants admitted as the alternative and Baumgardt et al. left "
     "unanswered. All read in full.",
     [_ax("Wang & Xie 2022", "2209.06714"), _ax("Perera et al. 2017", "1705.01612", "MNRAS 468, 2114"),
      _ax("Gieles et al. 2018", "1709.06874", "MNRAS 473, 4832"), _ax("Baumgardt et al. 2019", "1907.10845"), S_DB]),
    ("NGC 6517", "NGC_6517", 9000, "At least 9,000 (+4,000 / −3,000), or remnants of the same total mass",
     "Globular cluster centre", "Pulsar accelerations",
     "One group's claim, with no follow-up found. " + N_DISPUTED,
     C_DISPUTED + "Xie et al. find 'a central excess of dark mass is required' and are 'currently unable to "
     "differentiate' a black hole of 9,000 (+4,000/-3,000) Msun or more from 'a central concentration of stellar mass "
     "dark remnants'. Two pulsars set the mass and one pulsar's position error its range; the black-hole model "
     "'cannot account for the measured acceleration of pulsar I'; and with no cusp in the light the authors say "
     "remnants 'could be a more plausible interpretation'. Nothing later found, for or against. Read in full.",
     [_ax("Xie et al. 2023", "2311.11478"), S_DB]),
    ("M15 (NGC 7078)", "NGC_7078", 100, "At least 100 (98% credibility); the 2002 claim was 3,900 ± 2,200",
     "Globular cluster centre", "A star ejected from the cluster",
     N_DISPUTED,
     C_DISPUTED + "Huang et al. 2025 trace the fast star J0731+3717 back to M15 and read it as 'confirming an IMBH "
     "(>= 100 Msun with a credibility of 98%)': a lower limit from a simulation, if a black hole's break-up of a "
     "binary threw the star out, and capped at 10,000 Msun. No confirmation or rebuttal found. Gerssen et al. 2002 "
     "claimed (3.9 ± 2.2) x 10^3 Msun and, in an addendum (astro-ph/0210158), found models with no black hole "
     "acceptable. den Brok et al. 2014 find about 2,000 ± 1,000 Msun of dark mass, explain it by stellar remnants "
     "and see 'no evidence for an IMBH in M15'; radio limit about 500 Msun (3 sigma; Kirsten & Vlemmings 2012). van "
     "den Bosch 2016's log M = 2.70 matches none of these. The four read in full, the addendum as an abstract.",
     [_ax("Huang et al. 2025", "2406.00923"), _ax("den Brok et al. 2014", "1311.3303", "MNRAS 438, 487"),
      _ax("Gerssen et al. 2002", "astro-ph/0209315"), _ax("Kirsten & Vlemmings 2012", "1204.4457"), S_DB]),
    ("NGC 5286", "NGC_5286", 1500, "1,500 ± 1,000 (Jeans models, 1 to 1.5σ); 3,900 ± 2,000 (N-body)",
     "Globular cluster centre", "Stellar dynamics (integrated light)",
     "Its own authors put the detection at 1 to 1.5 sigma. " + N_DISPUTED,
     C_DISPUTED + "Feldmeier et al. 2013: 'our detection is at the 1- to 1.5-sigma level', (1.5 ± 1.0) x 10^3 Msun "
     "from Jeans models and (3.9 ± 2.0) x 10^3 from N-body models. Baumgardt 2017: 'the IMBH detection is not "
     "significant'. Feldmeier et al. add that the no-black-hole 'case cannot be excluded' and that a black hole is "
     "under 6,000 Msun. Nothing later found. Both read in full.",
     [_ax("Feldmeier et al. 2013", "1304.4176"), S_B17, S_DB]),
    ("NGC 6388", "NGC_6388", 28000, "28,000 ± 4,000; first 17,000 ± 9,000. Against: under 2,000",
     "Globular cluster centre", "Stellar dynamics (integrated light)",
     "Two groups measure two central velocity dispersions, about 25 and 13 km/s, and reach opposite answers. "
     + N_DISPUTED,
     C_DISPUTED + "Lützgendorf et al. 2011 derive (17 ± 9) x 10^3 Msun, and in 2015 (2.8 ± 0.4) x 10^4. Lanzoni et al. "
     "2013, from single stars, find the profiles 'inconsistent with the presence of a central black hole more massive "
     "than ~2000 Msol' ('consistent with both no IMBH and a black hole' of that mass), at 13.2 kpc against "
     "Lützgendorf's 11.6. Lützgendorf et al. 2015 answer that single-star velocities read low in a crowded core, "
     "and that their mass rests on the bins farther out, not the innermost; their 2011 fit needs no black hole if "
     "the orbits are radial. Radio limit under 1,770 Msun (Tremou et al. 2018). Unresolved. All read in full.",
     [_ax("Lützgendorf et al. 2015", "1507.02813", "A&A 581, A1"), _ax("Lützgendorf et al. 2011", "1107.4243", "A&A 533, A36"),
      _ax("Lanzoni et al. 2013", "1304.2953"), S_T18, S_DB]),
    ("M79 (NGC 1904)", "NGC_1904", 3000, "3,000 ± 1,000",
     "Globular cluster centre", "Stellar dynamics (integrated light)",
     N_DISPUTED,
     C_DISPUTED + "Lützgendorf et al. 2013: 'we conclude a black-hole mass of (3 ± 1) x 10^3 Msun for NGC 1904'. "
     "Baumgardt 2017: 'We conclude that NGC 1904 does not contain an IMBH.' Nothing later found. Both read in full.",
     [S_L13, S_B17, S_DB]),
    ("M54 (NGC 6715)", "NGC_6715", 9400, "About 9,400, or stars on radial orbits; 11,000 in a later model",
     "Nucleus of the Sagittarius dwarf galaxy", "Stellar dynamics",
     "The cluster at the heart of the Sagittarius dwarf galaxy. " + N_DISPUTED,
     C_DISPUTED + "Ibata et al. 2009: a point mass 'yields a black hole (BH) mass of ~ 9400 Msun. However, the "
     "observations can alternatively be explained if the cusp stars possess moderate radial anisotropy.' Baumgardt "
     "2017 finds 11,000 Msun a slightly better fit to the velocities and a worse one to the density, the evidence "
     "'weaker than in omega Cen'. Radio limit under 3,000 Msun (Tremou et al. 2018). Ibata et al. give the 9,400 no "
     "uncertainty (it is from the density cusp) and their radial-orbit model fits about as well. All read in full.",
     [_ax("Ibata et al. 2009", "0906.4894", "ApJ 699, L169"), S_B17, S_T18, S_DB]),
]
# Claims the owner ruled refuted (5 Dec 2026): off the tab. A refuted claim is not a candidate.
# VITRAL_FULL is what the full read of the two Vitral papers added, after the ruling (5 Dec 2026).
REFUTED = {
    "NGC 6397": "Kamann et al. 2016 found that a 600 ± 200 Msun black hole fits their data and that 'a compact dark "
                "stellar component can also explain' them. Vitral & Mamon 2021 find 'robust evidence disfavoring a "
                "central IMBH' and prefer a diffuse dark subcluster of 1,000 to 2,000 Msun; Vitral et al. 2022 again "
                "prefer an extended mass, hundreds of white dwarfs; Tremou et al. 2018's radio limit is under 610 "
                "Msun. Read in full, the two later papers say disfavoured and never excluded: " + VITRAL_FULL +
                " All read in full (arXiv:1602.01643, 2010.05532, 2202.01599, 1609.08794).",
}
G1_BASIS = ("0.780 Mpc, M31's distance as Greene, Strader & Ho 2020 list the mass, the most recent; not the cluster's "
            "own. Gebhardt et al. 2005 state none. Others: 0.73 Mpc (van den Bosch 2016), 0.75 (Miller-Jones et al. "
            "2012), 0.77 (Baumgardt et al. 2003); Federici et al. 2012 (arXiv:1207.4731) give G1 its own distance "
            "modulus, 24.56, about 0.82 Mpc.")


def disputed_rows():
    db = json.loads((RES / "baumgardt_distances.json").read_text(encoding="utf-8"))["rows"]
    out = []
    for name, key, mass, detail, system, method, notes, checked, sources in DISPUTED:
        if name in REFUTED:
            continue
        if key:
            _, ra, dec, lon, lat, kpc, err, _ = db[key]
            ra, dec, pc, where = float(ra), float(dec), float(kpc) * 1000.0, P_BAUMGARDT
            basis = f"Cluster distance {kpc} ± {err} kpc (Baumgardt & Vasiliev 2021, the most recent)."
            got = galactic(ra, dec)
            assert abs(got[0] - float(lon)) < 0.01 and abs(got[1] - float(lat)) < 0.01, name
        else:
            ra, dec, pc, basis = 8.19388492, 39.577918, 780000.0, G1_BASIS
            where = "SIMBAD (NAME Mayall II), through the Sesame resolver, 5 Dec 2026"
        out.append(dict(
            sheet_rank=None, name=name, status="Disputed candidate", mass_class="Intermediate mass", mass=mass,
            mass_detail=detail, system=system, method=method, companion="", period=None, pc=sig(pc, 7), basis=basis,
            notes=notes, ra=ra, dec=dec, urls=[], position_source=where, checked=checked,
            source="; ".join(s[1] for s in sources), links="\n".join(f"{s[0]}: {s[2]}" for s in sources), added=True))
    return out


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
            rows = [r for r in rows if r["status"] != "Confirmed"] + disputed_rows()
        else:
            rows += added_rows()
        for r in rows:
            name, first, inferred = r["name"], (r["urls"] or [""])[0], {}
            if r.get("added"):
                r["l"], r["b"] = galactic(r["ra"], r["dec"])
                r["ly"] = sig(r["pc"] * LY_PER_PC)
                r["inferred"] = {"Distance rank": N_RANK, "Distance (ly)": N_LY,
                                 **({"Mass (Msun)": N_LOGM} if r["mass_detail"].startswith("log") else {}),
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


def confirmed_lines(tab, rows, added, orange):
    """What the revision of 4 Dec 2026 recorded on Sources & Provenance."""
    return [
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


def candidate_lines(tab, rows, added, orange):
    """What the revision of 5 Dec 2026 records: the disputed candidates."""
    return [
        "",
        f"BLACK HOLE CANDIDATES TAB REVISED, {DATE} (data/nearest_black_holes/build.py revise-candidates): '{tab}' "
        f"now {len(rows)} rows.",
        "The owner's rulings of 5 Dec 2026. The confirmed tab stays at 110 rows. A cluster with a published claim of "
        "a central black hole that is not confirmed is listed here as a Disputed candidate, if it is no farther than "
        "the farthest black hole on either tab (16.5 Mpc). Mass and distance are the most recent published; earlier "
        "and rival values are in Mass detail, Distance basis and Checked.",
        f"Added, {len(added)} rows not on the owner's sheet: " + ", ".join(added) + ". All are Intermediate mass. "
        "G1 in M31 is the claim van den Bosch 2016 lists and the check of 4 Dec left out; its log M = 5.24 there is "
        "ten times too high (Gebhardt, Rich & Ho 2005 have 1.8 x 10^4 Msun, log 4.26). Twelve are globular clusters "
        "of the Milky Way (M54 is the Sagittarius dwarf's nucleus): the seven of van den Bosch 2016's fourteen with a claim (47 Tucanae, Omega Centauri, M62, "
        "NGC 6388, NGC 6397, M15, M79) and five more found in the search (M4, NGC 6624, NGC 6517, NGC 5286, M54). "
        "Left out: the seven with an upper limit only (NGC 1851, M3, NGC 5694, NGC 5824, M80, M13, M92; M80 has a "
        "mass for one of two possible centres, Göttgens et al. 2021), and NGC 2808, NGC 6535 and NGC 6752, which "
        "have no claim.",
        "Sources read 5 Dec 2026: the papers each row names, as arXiv full text or abstract (the row's Checked says "
        "which); the Baumgardt globular cluster database, 4th version, for each cluster's distance (Baumgardt & "
        "Vasiliev 2021) and position; SIMBAD for G1's position. Kept in data/nearest_black_holes/research/: g1.json, "
        "globular_clusters.json, baumgardt_distances.json, arxiv_titles.json.",
        "Confidence: high that each value is its paper's; none that any of these is a black hole. Omega Centauri is "
        "the strongest (fast stars, Häberle et al. 2024) and a later pulsar study puts an upper limit below its lower "
        "limit; NGC 6397's claim is close to refuted. A mass given as 'at least' is a lower limit. The search for "
        "later work was by arXiv and web search, not a full citation trawl. Before this, the tab was the published "
        "candidates nearer than about 1,800 light years; it now also holds these, out to 2.5 million.",
        "Orange (inferred) cells on the tab: " + str(orange) + ". No Wikipedia-derived cell.",
    ]


def ruling_lines(tab, rows, added, orange):
    """What the owner's further rulings of 5 Dec 2026 changed, and what they left as it was."""
    n = sum(1 for r in rows if r[HEADERS.index("Status")] == "Disputed candidate")
    return [
        "",
        f"BLACK HOLE CANDIDATES TAB, THE OWNER'S FURTHER RULINGS, {DATE} (data/nearest_black_holes/build.py "
        f"revise-rulings): '{tab}' now {len(rows)} rows, {n} of them Disputed candidates. This entry replaces the "
        "row count, the count of rows added and the list of them in the entry before it.",
        *(f"Removed as refuted, on the owner's ruling: {name}. {why} A refuted claim is not a candidate, so the row "
          "is off the tab and every row beyond it moves up one rank. Its text is kept in build.py (DISPUTED)."
          for name, why in REFUTED.items()),
        "Kept as a Disputed candidate, on the owner's ruling: Omega Centauri. Häberle et al. 2024's fast stars give a "
        "lower limit of about 8,200 Msun and Bañares-Hernández et al. 2025 a 3-sigma upper limit of 6,000; no "
        "published model reconciling the two was found. The confirmed tab stays at 110 rows.",
        "Left out, on the owner's ruling, with this note: M80 (NGC 6093). Göttgens et al. 2021 (arXiv:2108.11393; "
        "only the abstract was read) find 'two similarly probable solutions around different dynamical cluster "
        "centres'. The first, close to the photometric centre, 'does not need an IMBH to fit the observed "
        "kinematics'; the second, offset by about 2.4 arcsec, needs one of 4600 (+1700 -1400) Msun. Their N-body "
        "models allow a black hole of up to 6000 Msun, 'although models without an IMBH provide a better fit to the "
        "observed surface brightness profile'. Lützgendorf et al. 2013 (arXiv:1212.3475) put an upper limit of under "
        "800 Msun. So the paper is about evenly split between no black hole and one, and its own models without one "
        "fit the brightness profile better: not a claim of a black hole.",
        "Left out, on the owner's ruling: the clusters with a published upper limit only and no claim of a black hole "
        "(NGC 1851, M3, NGC 5694, NGC 5824, M13, M92 and NGC 2808; M80 is above). An upper limit is not a candidate, "
        "and the tab takes no status for one.",
        "Orange (inferred) cells on the tab: " + str(orange) + ". No Wikipedia-derived cell.",
    ]


def full_read_lines(tab, rows, added, orange):
    """What reading the cluster papers in full (5 Dec 2026) changed: wording in Checked and Notes, no value."""
    return [
        "",
        f"BLACK HOLE CANDIDATES TAB, THE CLUSTER PAPERS READ IN FULL, {DATE} (data/nearest_black_holes/build.py "
        f"revise-full-read): '{tab}' still {len(rows)} rows. No mass, distance, status or rank changed; the Checked "
        "cells of ten Disputed candidates and the Notes of two (47 Tucanae, NGC 6388) are rewritten.",
        "Read in full as arXiv PDFs, having been read as abstracts: arXiv:2305.12702 (M4); 1702.02149, 2310.15221 "
        "(47 Tucanae); 2408.00939 v6 (Omega Centauri); 1909.11091 (M62); 1705.01612, 1709.06874, 1907.10845, "
        "2209.06714 (NGC 6624); 2311.11478 (NGC 6517); 2406.00923, 1311.3303, astro-ph/0209315, 1204.4457 (M15); "
        "1304.4176 (NGC 5286); 1107.4243, 1507.02813, 1304.2953 (NGC 6388); 0906.4894 (M54); and 2010.05532, "
        "2202.01599 (NGC 6397, off the tab). Still an abstract only: Gerssen et al.'s addendum (astro-ph/0210158). "
        "Not opened: Mann et al. 2020 (ApJ 893, 86).",
        "Found: every phrase quoted and every mass on the tab is its paper's. Corrected: 47 Tucanae's note said "
        "every later dynamical study finds no need for the black hole; Della Croce et al. 2024 name Mann et al. 2020 "
        "as favouring one of 808 to 4,710 Msun. NGC 6388's note said the central velocity dispersion decides it; "
        "Lützgendorf et al. 2015 say their mass rests on the bins farther out. M4's 0.016 pc is a half-mass radius, "
        "not a width, and rests on one star. Omega Centauri: Bañares-Hernández et al. 2025 call the conflict with "
        "Häberle et al. 2024 an 'apparent tension' and suggest a way out they do not test; this replaces 'no "
        "published model reconciling the two was found' in the entry before with 'no published model that fits both'.",
        "NGC 6397, ruled refuted and off the tab: " + VITRAL_FULL + " So 'refuted' rests on Baumgardt 2017 and the "
        "radio limit more than on the two Vitral papers, which say disfavoured. The ruling stands until the owner "
        "changes it.",
        "Confidence: high that each statement is its paper's (each was checked against the line of the PDF text it "
        "came from); the readings of where each dispute stands are this project's. The search for later work is "
        "still by arXiv and web search, not a full citation trawl.",
        "Orange (inferred) cells on the tab: " + str(orange) + ". No Wikipedia-derived cell.",
    ]


LEGEND_DISPUTED = (
    f"BLACK HOLES, DISPUTED CANDIDATES ({DATE}): on '{CANDIDATE_TAB}' the Status 'Disputed candidate' is a star "
    "cluster with a published claim of a central black hole that later work contests or has not confirmed. These are "
    "not confirmed black holes. They are listed out to the farthest black hole on either tab, so the tab is no longer "
    "only the candidates nearer than about 1,800 light years. Mass is the most recent published claim, and 'at "
    "least' in Mass detail marks a lower limit; Checked gives the case against. Sources on Sources & Provenance under "
    f"'BLACK HOLE CANDIDATES TAB REVISED, {DATE}'.")


def revise(plan, lst, lines_of, legend=None, removed=()):
    """Rewrite a tab where it stands: new values, row count, rules, orange boxes and notes.

    A row of the tab the plan lacks stops the write, unless its name is in `removed`.
    """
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
    gone = [n for n in was[1:] if n not in names and n not in removed]
    assert was[0] == headers[0] and not gone, f"the tab holds rows the plan lacks: {gone}"
    assert len(was) - 1 - len(rows) == len([n for n in was[1:] if n in removed]), "row count is not the plan's"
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
    if nrows < old:                                   # the rows a removal leaves over, now below the plan's last
        api.batchUpdate(spreadsheetId=sid, body={"requests": [{"deleteDimension": {"range": {
            "sheetId": tid, "dimension": "ROWS", "startIndex": nrows, "endIndex": old}}}]}).execute()
        gs.invalidate_cache(sid)
    api.batchUpdate(spreadsheetId=sid, body={"requests": [
        {"setBasicFilter": {"filter": {"range": gal.rng(tid, 0, nrows, 0, ncols)}}}]}).execute()
    orange, notes = bursts.mark_and_check(gs, api, sid, plan)
    added = [r[0] for r in rows if r[headers.index("Owner's sheet rank")] == ""]
    lines = lines_of(tab, rows, added, orange)
    legend_row = None
    if legend:
        lv = api.values().get(spreadsheetId=sid, range=f"{q(LG)}!A1:A3000").execute().get("values", [])
        legend_row = len(lv) + 2
        gs.update_cells(sid, {f"{q(LG)}!A{legend_row}": [[legend]]}, expect={f"{q(LG)}!A{legend_row}": ""})
    log = json.loads(LOG.read_text(encoding="utf-8"))
    log.setdefault("revisions", []).append({
        "at": kin.now(), "tab": tab, "rows": len(rows), "orange": orange, "notes": notes, "added": added,
        "changed": lst["changed"], "legend_row": legend_row, "removed": [n for n in was[1:] if n in removed],
        "sp_block": gal.append_rows(gs, api, sid, SP, lines),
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
        return revise(plans[0], lst, confirmed_lines)
    if "revise-candidates" in sys.argv[1:]:
        return revise(plans[1], lst, candidate_lines, LEGEND_DISPUTED)
    if "revise-rulings" in sys.argv[1:]:
        return revise(plans[1], lst, ruling_lines, removed=set(REFUTED))
    if "revise-full-read" in sys.argv[1:]:
        return revise(plans[1], lst, full_read_lines)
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
