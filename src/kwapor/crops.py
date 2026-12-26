"""Crop parameters.

Values come from the 2022 notebooks (old/V0/V0_9_Conso_Yield_Wp.ipynb), for the
Tadla irrigated area in Morocco. Their original sources remain to be cited.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Crop:
    """Growing season and biomass partition of a crop.

    The season starts in one calendar year and ends in the next one.
    """

    # First and last months of the season, both included (1 to 12)
    first_month: int
    last_month: int

    # Harvested part of the above-ground biomass (-)
    harvest_index: float

    # Water in the harvested fresh matter (-)
    moisture_content: float

    # Above-ground part of the total biomass (-)
    above_ground_ratio: float = 0.65

    # Ratio to the light use efficiency of a C3 crop (-): 1.0 for C3 crops
    # Source: https://ocw.un-ihe.org/mod/resource/view.php?id=20003
    light_use_correction: float = 1.0


CROPS = {
    "citrus": Crop(
        first_month=9, last_month=8, harvest_index=0.4, moisture_content=0.8
    ),
    "alfalfa": Crop(
        first_month=9, last_month=8, harvest_index=0.094, moisture_content=0.75
    ),
    "cereals": Crop(
        first_month=11, last_month=5, harvest_index=0.3, moisture_content=0.15
    ),
    # To check: the harvested root is below ground, yet the 2022 notebooks
    # apply the above-ground ratio to it
    "sugar_beet": Crop(
        first_month=10, last_month=6, harvest_index=0.57, moisture_content=0.7
    ),
}
