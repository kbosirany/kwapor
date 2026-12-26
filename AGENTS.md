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

## Contracts

- NPP in gC/m2, AETI in mm, yield in kg/ha of fresh matter, water productivity
  in kg/m3. WaPOR scale factors are applied when reading, never in formulas
- Months are written `YYYY-MM`, as in WaPOR v3

## Check a change

`uv run pytest`
