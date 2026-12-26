# kwapor

Computes the water consumption, yield and water productivity of a crop over
an area, from the [WaPOR](https://www.fao.org/in-action/remote-sensing-for-water-productivity/)
data of the FAO.

The original 2022 notebooks are in `old/`.

## Example

Citrus season from September 2020 to August 2021, read from the public FAO
files without an account (2018 onwards, about one minute):

```shell
uv run kwapor run --zone src/kwapor/areas/tadla_citrus.zip \
    --crop citrus --start-year 2020 --output citrus.xlsx
```

`--output` is optional. The file holds the results, the monthly values and the
crop parameters. Crops: `alfalfa`, `cereals`, `citrus`, `sugar_beet`.

The same from a web page, with a map of the zone:

```shell
uv run --extra app kwapor app
```

It runs on this computer only. Four study areas are ready to use: the plots of
each crop in a sector of the Tadla, as mapped in 2015-2016. Your own zone is a
zipped shapefile, a GeoJSON or a GeoPackage. The list of seasons goes from
2018-2019 to the last one that is over. The map background comes from
OpenStreetMap. Stop the application with Ctrl+C.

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

The environment is built by [uv](https://docs.astral.sh/uv/), which also
downloads Python 3.15 if it is missing:

```shell
uv sync
uv run pytest
```

`.venv` is not versioned: `uv sync` builds it again at any time. There is no
`requirements.txt`, two versioned files replace it:

- `pyproject.toml` lists the direct dependencies and their minimum versions
- `uv.lock` holds the exact version of every package. uv maintains it: do not
  edit it by hand

## Licence

[AGPL](LICENSE), version 3 or later: a modified version that is distributed, or
offered over a network, must stay free and share its source.

The plots in `src/kwapor/areas` come from the author's 2022 thesis. They are
given as examples and are not covered by the AGPL.

`old/V0/modules` is third-party code, from
[WAPORWP](https://github.com/wateraccounting/WAPORWP) (GPL-3.0). The package
does not use it. WaPOR data belong to the FAO and have their own terms.
