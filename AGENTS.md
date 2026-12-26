# kwapor

## Goal

Compute the water consumption, yield and water productivity of a crop over an
area, from WaPOR data. An addition belongs here if it serves one of these three
results.

## Quality attributes, ranked

1. Correctness: every formula has a test computed by hand, with its source
2. Reproducibility: same inputs, same results, without a personal account
3. Simplicity
4. Portability (Linux, Windows, macOS)

## Decisions in force

- 2026-12-26: a reusable, tested Python package comes first. The light map
  interface comes last and only calls the package
- 2026-12-26: `indicators.py` knows neither the network nor the map
- 2026-12-26: the light use efficiency correction is 1.0 for C3 crops, not the
  2.49 of the 2022 notebooks. Source: IHE Delft validation exercise,
  https://ocw.un-ihe.org/mod/resource/view.php?id=20003
  Confirmed by the 2022 thesis (p. 5 and 28): WaPOR already applies its light
  use efficiency (2.49 in v1, 2.7 in v2) when it computes the NPP
- 2026-12-26: crop parameters are published values, cited in `crops.py`. They
  are never adjusted to match observed yields (#9)
- 2026-12-26: no code is copied from `old/V0/modules`. It comes from
  https://github.com/wateraccounting/WAPORWP (GPL-3.0)
- 2026-12-26: rasters are read remotely with `rasterio`, over the zone only.
  No Earth Engine, no account (#3)
- 2026-12-26: a pixel belongs to the zone if its centre is inside (#3)
- 2026-12-26: a remote read is limited in time and tried again, then fails with
  an error. It never blocks (#7)
- 2026-12-26: the Excel file holds the crop parameters used, so that a result
  can be computed again (#7)
- 2026-12-26: the map interface is a local web application, in Streamlit and
  Folium. A notebook runs out of order and is hard to test, an exported page
  cannot compute. Streamlit has the fewest dependencies of the tools compared
  (#15)
- 2026-12-26: the application is optional (extra `app`), listens on this
  computer only and sends no usage statistics. `app.py` holds no calculation
  (#15)
- 2026-12-26: the ready-made areas of the application are the plots of one crop
  (Tadla sector, crop map 2015-2016, thesis chapter VI) and set the crop. The
  whole areas of 2022 (Oum Er Rbia basin, Tadla, Haouz, Doukkala) are left out:
  a yield would treat all their land as one crop (#15)
- 2026-12-26: only the latest Python release is supported and tested, 3.15 today
  (#19). Lower `requires-python` if a user cannot install it
- 2026-12-26: the licence is the AGPL, version 3 or later, as in the R packages
  of the author (#17)

## Comparison with 2022 (WaPOR v2)

AETI per season, checked on 2026-12-26 (#3, #7):

| Season | 2022, v2 | Now, v3 | v3, weighted by area |
| --- | --- | --- | --- |
| Citrus 2019-2020 | 1071 mm | 1010 mm | 1004 mm |
| Citrus 2020-2021 | 909 mm | 916 mm | 909 mm |
| Cereals 2020-2021 | 430 mm | 423 mm | not computed |

The totals agree within 6 %, but single months differ by up to 36 %: lower in
winter, higher in June. Do not mix v2 and v3 months in one series.

## Comparison with field yields (Tadla)

Fresh yields in t/ha, checked on 2026-12-26 (#9). Season 2015-2016 is the NPP
of the 2022 thesis (WaPOR v2) with the present parameters. The field values are
read on figure 51 of the thesis (Laguig 2014; Charkaoui and Filali 2014), so
they are approximate.

| Crop | 2015-2016 | 2020-2021 | Field |
| --- | --- | --- | --- |
| Citrus | 16.5 | 17.3 | 30 to 37 |
| Cereals | 5.4 | 4.8 | 5 to 7 |
| Sugar beet | 55 | 51 | 64 to 81 |
| Alfalfa | 52 | 49 | 25 to 60 |

- Citrus is about half of the field yields: do not use its yield. Matching them
  would need a harvest index of 0.40, above the published range (0.15 to 0.35).
  `Crop.warning` tells the user, on screen and in the Excel file (#11).
  Remove it only when the yield is explained
- Alfalfa, second check: 13.8 kg of dry matter per ha and mm, against 16.0 in a
  field trial in the Tadla (Bouazzama et al. 2015, 23.2 t/ha for 1450 mm)

## Contracts

- NPP in gC/m2, AETI in mm, yield in kg/ha of fresh matter, water productivity
  in kg/m3. WaPOR scale factors are applied when reading, never in formulas
- Months are written `YYYY-MM`, as in WaPOR v3. Level 2 starts in 2018-01
- Zones are in longitude/latitude (EPSG:4326). Missing pixels are NaN, and a
  missing month makes the seasonal total of the pixel NaN

## Check a change

`uv run pytest` (no network). When reading changes, also run the README example
and compare it with the table above

When `app.py` changes, also start `uv run kwapor app` and compute one season

The `tests` workflow runs the same tests on Linux, Windows and macOS, for each
pull request and each push to `dev` or `main`. The ruleset "dev and main" on
GitHub requires its checks by name: when the systems or the Python versions
of the workflow change, change the ruleset too
