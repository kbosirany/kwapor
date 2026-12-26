"""Water consumption, yield and water productivity of a season.

uv run examples/season.py ZONE_FILE CROP START_YEAR
"""

import sys

import numpy as np

from kwapor.crops import CROPS
from kwapor.indicators import crop_yield, water_productivity
from kwapor.seasons import season_months
from kwapor.wapor import AETI, NPP, read_months
from kwapor.zones import read_zone

zone_file, crop_name, start_year = sys.argv[1:]

crop = CROPS[crop_name]
months = season_months(crop, int(start_year))
zone = read_zone(zone_file)

# Dimensions: month, row, column
aeti = read_months(AETI, months, zone)
npp = read_months(NPP, months, zone)

# A pixel with a missing month has no seasonal total
season_aeti = aeti.sum(axis=0)
season_yield = crop_yield(npp.sum(axis=0), crop)
productivity = water_productivity(season_yield, season_aeti)

for month, value in zip(months, np.nanmean(aeti, axis=(1, 2))):
    print(f"{month}  {value:7.1f} mm")

print(f"Pixels              {np.isfinite(season_aeti).sum()}")
print(f"Water consumption   {np.nanmean(season_aeti):.0f} mm")
print(f"Yield               {np.nanmean(season_yield):.0f} kg/ha")
print(f"Water productivity  {np.nanmean(productivity):.2f} kg/m3")
