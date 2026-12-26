"""Yield and water productivity formulas, for numbers or arrays.

Source: WAPORWP, module 4 (https://github.com/wateraccounting/WAPORWP).
"""

import numpy as np

from kwapor.crops import Crop

# Dry matter per unit of carbon: 1 gC/m2 = 10 kgC/ha, with 0.45 gC per g of
# dry matter, so 10 / 0.45 = 22.222 kg/ha
DRY_MATTER_KG_HA_PER_GC_M2 = 22.222

# 1 mm of water over 1 ha is 10 m3
M3_HA_PER_MM = 10


def crop_yield(npp, crop: Crop):
    """Return the fresh yield (kg/ha) from the seasonal NPP (gC/m2)."""
    above_ground_dry_matter = (
        np.asarray(npp)
        * DRY_MATTER_KG_HA_PER_GC_M2
        * crop.above_ground_ratio
        * crop.light_use_correction
    )

    harvested_dry_matter = above_ground_dry_matter * crop.harvest_index

    return harvested_dry_matter / (1 - crop.moisture_content)


def water_productivity(yield_kg_ha, aeti):
    """Return the yield per volume of water consumed (kg/m3).

    aeti is the seasonal evapotranspiration (mm). Pixels without
    evapotranspiration have no defined productivity: they become NaN.
    """
    aeti = np.asarray(aeti, dtype=float)
    water_m3_ha = np.where(aeti > 0, aeti, np.nan) * M3_HA_PER_MM

    return yield_kg_ha / water_m3_ha
