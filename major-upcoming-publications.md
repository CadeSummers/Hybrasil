# Major upcoming publications

Data releases and papers that are a reason to re-research the workbook's exoplanet
tabs (Systems, Multi-stars, Planets, Unconfirmed, Rejected candidates, Exomoons, all
within 100 light years). Compiled 13 December 2026; the full list, with what could not
be reached, is `data/research_2026_12/agent_output/H.json`.

How to use it: when a date here has passed, re-research the tabs it names, starting
from each tab's `Last researched` date on the workbook's **Research log** tab, then
update that row and this file. `TODO.md`, "Check up on new research", is the reminder.

Date confidence: **official** (the mission's own schedule), **tentative** (official but
soft), **inferred** (worked out from an official rule or a paper, not a stated date).

## Dated

| When | What | Tabs it could change | Confidence | Source |
| --- | --- | --- | --- | --- |
| Dec 2026 to Feb 2027 | **NASA Exoplanet Archive folds in Gaia DR4** (planets, parameters, DR4 ids, weekly; it is also restoring refuted planets as "False Positive Planet" rows) | Planets, Unconfirmed, Rejected | tentative | [archive news](https://exoplanetarchive.ipac.caltech.edu/docs/exonews_archive.html) |
| Dec 2026 to Jun 2027 | **Roman coronagraph**, first six months: bright nearby stars (47 UMa, beta Pic named), no exclusive-use period. The only Roman product that reaches stars within 100 ly | Planets, Unconfirmed | inferred | [arXiv:2608.17077](https://arxiv.org/abs/2608.17077) |
| 1 Jan 2027 | Roman starts full science operations. Its microlensing planets (bulge seasons from 12 Feb 2027, releases about six months after a season) are thousands of light years away: **not** a reason to re-research | none | tentative | [NASA](https://www.nasa.gov/news-release/nasa-releases-first-images-from-nancy-grace-roman-space-telescope/), [Roman docs](https://roman-docs.stsci.edu/roman-community-defined-surveys/roman-observations-in-the-first-two-years-of-science-operations) |
| 1 Jan 2027 to end 2029 | CHEOPS second extension: transits of known planets round bright nearby stars, exomoon searches. Results arrive as papers, no catalogue | Planets, Exomoons | official | [DLR](https://www.dlr.de/en/wr/about-us/departments-1/extrasolar-planets-and-atmospheres/news-from-our-department-epa/cheops-science-programm-for-extended-mission) |
| 25-26 Jan 2027 | Terra Hunting Experiment (HARPS3) status talk; a survey start date may be given. No planets before the 2030s | Planets, Unconfirmed (later) | official | [Royal Society](https://royalsociety.org/science-events-and-lectures/2027/01/finding-earths/) |
| Mar 2027; 1 Jul 2027 | JWST Cycle 6 programme list, then cycle start: shows which stars within 100 ly get imaged in 2027-28 | Planets, Unconfirmed, Exomoons | official | [Cycle 6 call](https://jwst-docs.stsci.edu/jwst-opportunities-and-policies/jwst-call-for-proposals-for-cycle-6) |
| 14 Mar to 10 May 2027 | **TESS sectors 115-116**: ecliptic sky never observed before; first-ever TOIs for bright nearby stars follow a few months later (so re-pull the TOI table about Jul-Sep 2027) | Unconfirmed, Planets | tentative | [TESS Year 9](https://tess.mit.edu/tess-year-9-observations/) |
| Mar-Apr 2027 | PLATO launch. First public data 2028-29 (inferred from its release rules); bright nearby stars are in the slowest tier | Unconfirmed, then Planets | tentative | [ESA](https://www.esa.int/missions/about-us/directorates/science/plato), [data products](https://www.cosmos.esa.int/web/plato/data-products) |
| During 2027 | **Gaia DR4 papers still to come**: exoplanet orbits with radial-velocity constraints (true masses for nearby RV planets), SB2 orbits | Planets, Unconfirmed, Multi-stars, Planetless 4+ Stars | tentative | [DR4 papers](https://www.cosmos.esa.int/web/gaia/dr4-papers) |
| 19 Sep 2027 | TESS Year 10 begins (northern sky continues) | Unconfirmed, Planets | inferred | [TESS observations](https://tess.mit.edu/observations/) |
| Jul-Nov 2028 | Rubin LSST Data Release 1: parallaxes and motions of faint ultracool dwarfs, wide brown-dwarf and white-dwarf companions | Planets (brown dwarfs), Multi-stars | tentative | [Rubin](https://rubinobservatory.org/for-scientists/resources/early-science) |
| Sep 2028 | TESS third extended mission ends (not verified from the official PDF); sets how long TOIs keep coming | Unconfirmed | tentative | [HEASARC guide](https://heasarc.gsfc.nasa.gov/docs/tess/docs/Guide-to-TESS-for-EM-planning.pdf) |
| 2029; Dec 2030 | Ariel launch (refines known transiting planets only); ELT first tests, then instruments (direct imaging from about 2031) | Planets | tentative | [Ariel](https://www.esa.int/Science_Exploration/Space_Science/Ariel_factsheet), [ELT](https://elt.eso.org/about/timeline/) |
| Not before Dec 2030 | **Gaia DR5**, the full 10.5 years: wider orbits, DR4 candidates confirmed or refuted, binary orbits closed | every tab | tentative | [Gaia releases](https://www.cosmos.esa.int/web/gaia/release) |

Marginal for these tabs, listed so they are not mistaken for more: Rubin Data Preview 2
(15 Dec 2026), Euclid DR1 (mid-2027) and the SPHEREx source catalogue (Aug 2027, Jan
2028) bear only on nearby brown dwarfs and spectral types.

## Recurring: what the monthly check looks at

| Source | Cadence | Where |
| --- | --- | --- |
| NASA Exoplanet Archive | roughly weekly | [news](https://exoplanetarchive.ipac.caltech.edu/docs/exonews_archive.html) |
| TESS TOI list | per sector (about 27 days) | [TOI releases](https://tess.mit.edu/toi-releases/) |
| exoplanet.eu | continuous, no schedule | [news](https://exoplanet.eu/news/) |
| Gaia DR4 papers list | as papers appear | [list](https://www.cosmos.esa.int/web/gaia/dr4-papers) |
| Rocky Worlds DDT (JWST + HST), nine nearby rocky planets | every two to four weeks | [MAST](https://archive.stsci.edu/hlsp/rocky-worlds) |
| HWO target star list (Tuchow et al. 2025) | living catalogue, undated | [arXiv:2509.20544](https://arxiv.org/abs/2509.20544) |
| Roman prompt products | from Jan 2027 | [Roman docs](https://roman-docs.stsci.edu/data-handbook/wfi-data-levels-and-products/data-releases) |

## Not established

- **MSC, WDS and ORB6 update cadence**: their servers refused the connection or failed
  the certificate check on 13 Dec 2026. They matter for Multi-stars and Planetless 4+ Stars.
- No dated release was found for CARMENES (after DR1, 2023), ESPRESSO, SPIRou, HPF,
  MAROON-X or NEID; their planets arrive as papers and through the archive.
- JWST proprietary-period expiries for nearby-star programmes, and the Roman
  coronagraph's official target list and dates (its page says TBD).
