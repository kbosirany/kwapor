# kwapor

Computes the water consumption, yield and water productivity of a crop over
an area, from the [WaPOR](https://www.fao.org/in-action/remote-sensing-for-water-productivity/)
data of the FAO.

Under construction: the calculations, the reading of WaPOR v3 and the command
line are in place. A light map comes last. The original 2022 notebooks are in
`old/`.

## Example

Citrus season from September 2020 to August 2021, read from the public FAO
files without an account (2018 onwards, about one minute):

```shell
uv run kwapor run --zone old/V0/data/Assolement_projected/Agrumes.shp \
    --crop citrus --start-year 2020 --output citrus.xlsx
```

`--output` is optional. The file holds the results, the monthly values and the
crop parameters. Crops: `alfalfa`, `cereals`, `citrus`, `sugar_beet`.

The formulas also work alone:

```python
from kwapor.crops import CROPS
from kwapor.indicators import crop_yield, water_productivity
from kwapor.seasons import season_months

citrus = CROPS["citrus"]
months = season_months(citrus, start_year=2020)  # "2020-09" to "2021-08"

yield_kg_ha = crop_yield(npp=1000, crop=citrus)  # npp in gC/m2/season
productivity = water_productivity(yield_kg_ha, aeti=900)  # aeti in mm
```

## Development

```shell
uv run pytest
```
