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
  To confirm against the 2022 thesis
- 2026-12-26: no code is copied from `old/V0/modules`. It comes from
  https://github.com/wateraccounting/WAPORWP (GPL-3.0)
- 2026-12-26: rasters are read remotely with `rasterio`, over the zone only.
  No Earth Engine, no account (#3)
- 2026-12-26: a pixel belongs to the zone if its centre is inside (#3)
- 2026-12-26: a remote read is limited in time and tried again, then fails with
  an error. It never blocks (#7)
- 2026-12-26: the Excel file holds the crop parameters used, so that a result
  can be computed again (#7)

## Comparison with 2022 (WaPOR v2)

AETI per season, checked on 2026-12-26 (#3, #7):

| Season | 2022, v2 | Now, v3 | v3, weighted by area |
| --- | --- | --- | --- |
| Citrus 2019-2020 | 1071 mm | 1010 mm | 1004 mm |
| Citrus 2020-2021 | 909 mm | 916 mm | 909 mm |
| Cereals 2020-2021 | 430 mm | 423 mm | not computed |

The totals agree within 6 %, but single months differ by up to 36 %: lower in
winter, higher in June. Do not mix v2 and v3 months in one series.

## Contracts

- NPP in gC/m2, AETI in mm, yield in kg/ha of fresh matter, water productivity
  in kg/m3. WaPOR scale factors are applied when reading, never in formulas
- Months are written `YYYY-MM`, as in WaPOR v3. Level 2 starts in 2018-01
- Zones are in longitude/latitude (EPSG:4326). Missing pixels are NaN, and a
  missing month makes the seasonal total of the pixel NaN

## Check a change

`uv run pytest` (no network). When reading changes, also run the README example
and compare it with the table above

The `tests` workflow runs the same tests on Linux, Windows and macOS, for each
pull request and each push to `dev` or `main`
