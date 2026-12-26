# kwapor

Computes the water consumption, yield and water productivity of a crop over
an area, from the [WaPOR](https://www.fao.org/in-action/remote-sensing-for-water-productivity/)
data of the FAO.

Under construction: the crop parameters, seasons and formulas are in place;
reading WaPOR data is next. The original 2022 notebooks are in `old/`.

## Example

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
