# Sources and provenance

Snapshot compiled 2026-12-05 from accessible public material. No raw ATNF database was downloaded. Catalog entries are transcribed subsets with derived values; not a replacement for the original publications.

## Pulsars

- ATNF Pulsar Catalogue: https://www.atnf.csiro.au/research/pulsar/psrcat/ — primary source for full distance and timing catalog; export was inaccessible. Manchester et al. (2005), https://doi.org/10.1086/428488.
- NASA HEASARC mirror: https://heasarc.gsfc.nasa.gov/W3Browse/all/atnfpulsar.html .
- Secondary distance-sorted catalog: https://spacecatalog.org/neutron-stars?sort=distance ; https://spacecatalog.org/neutron-stars?page=2&sort=distance ; https://spacecatalog.org/neutron-stars?page=3&sort=distance . Three pages transcribed; thermal source J1856-3754 and two provisional-suffixed entries excluded. Individual distance methods, errors and exact astrometry were not retrieved. Selected familiar pulsar periods are rounded reference values, not a uniformly audited timing solution. Use ATNF for full parameters and citations.
- psrqpy: https://psrqpy.readthedocs.io/ ; https://github.com/mattpitkin/psrqpy .
- Mayer & Becker (2024), A&A 684 A208, Table 4, https://arxiv.org/html/2401.17295 ; electronic CDS catalog https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A+A/684/A208 . First 50 ranked counterpart rows transcribed; joint probabilities reflect source association plus pulsar nature, not pure detection certainty. Status is as published in 2024, not checked against later discoveries. No distances adopted.
- Pulsar Gleaners FAST archive, https://astro-sjgao.github.io/PulsarGleaners/ (catalog generated 2026-11-19): 22 rows explicitly marked candidate; the 10 marked confirmed were excluded from this candidate list. Beam centers are approximate; period and DM as listed. The candidate populations are not cross-matched for aliases or coincident counterparts.

## Magnetars

- McGill Online Magnetar Catalog: https://www.physics.mcgill.ca/~pulsar/magnetar/main.html ; positions https://www.physics.mcgill.ca/~pulsar/magnetar/Tab1.html . Olausen & Kaspi (2014), https://doi.org/10.1088/0067-0049/212/1/6 . Legacy header counts and table dates differ; use row classifications rather than treating every listed source as confirmed. Historical timing and distance values retained unless explicitly noted.
- Swift J1818.0-1607 updated parallax: https://doi.org/10.1051/0004-6361/202659815 (2026); adopted 9.4 kpc, quoted asymmetric interval +2.0/-1.4 kpc in research results. Older distance estimates differ.
- XTE J1810-197 parallax: https://science.nrao.edu/science/highlights/2020/the-distance-to-a-magnetar .
- SGR 0501+4516 association revision: https://esahubble.org/news/heic2504/ — historical 2 kpc value retained with warning, not a new distance measurement.
- Alternative timing/distance compilations: https://academic.oup.com/view-large/419154806 and https://academic.oup.com/view-large/462067722 . Values differ by analysis and adopted model; notes retain relevant alternatives, no systematic distance posterior reconciliation was performed.
- SGR J1830-0645: https://heasarc.gsfc.nasa.gov/docs/nicer/science_nuggets/20201112.html .
- Swift J1555.2-5402 discovery: https://gcn.nasa.gov/circulars/30126 .
- RCW 103/1E 161348-5055 magnetar classification: https://doi.org/10.1093/mnras/stw2023 ; modulation interpretation discussed in https://doi.org/10.1093/pasj/psag011 .
- Seven proposed new candidate sources: https://arxiv.org/abs/2609.26897 (September 2026 preprint). Three BAT localizations and four GBM subcluster identifiers; no secure distances or unique neutron-star identifications. Candidate probability values are publication-specific.
- Extragalactic flare candidates: https://www.frontiersin.org/journals/astronomy-and-space-sciences/articles/10.3389/fspas.2024.1388953/full ; GRB 231115A/M82 https://www.nature.com/articles/s41586-024-07285-4 . These are event-level associations, not confirmed unique magnetars. No host-distance assumptions added to the data.

## Calculation conventions

- ATNF parameter definitions and help: https://www.atnf.csiro.au/research/pulsar/psrcat/ .
- ICRS/Galactic coordinate transformation: https://docs.astropy.org/en/stable/coordinates/ .
- Standard spin-down proxies are conventional textbook dipole approximations, with assumptions stated in CALCULATIONS.md. Geometry and derived quantities are calculated locally, not independently observed.
