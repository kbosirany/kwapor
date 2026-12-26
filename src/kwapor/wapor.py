"""WaPOR v3 monthly rasters, read over an area without a full download.

Catalogue:
https://data.apps.fao.org/gismgr/api/v2/catalog/workspaces/WAPOR-3/mapsets
"""

import numpy as np
import rasterio
from rasterio.mask import mask
from shapely.geometry.base import BaseGeometry

# Level 2 (100 m) monthly layers
AETI = "L2-AETI-M"  # actual evapotranspiration and interception, mm/month
NPP = "L2-NPP-M"  # net primary production, gC/m2/month

# WaPOR v3 level 2 has no data before this month
FIRST_MONTH = "2018-01"

RASTER_URL = (
    "https://storage.googleapis.com/fao-gismgr-wapor-3-data/DATA/WAPOR-3/"
    "MAPSET/{layer}/WAPOR-3.{layer}.{month}.tif"
)


def read_raster(path: str, zone: BaseGeometry) -> np.ndarray:
    """Return the pixels whose centre is in the zone, NaN elsewhere.

    The scale factor stored in the raster is applied. The zone is in the
    coordinate system of the raster (EPSG:4326 for WaPOR).
    """
    # Without this option, GDAL tries to list the remote folder
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
        with rasterio.open(path) as raster:
            pixels, _ = mask(raster, [zone], crop=True, filled=False)
            values = pixels[0].astype(float).filled(np.nan)

            return values * raster.scales[0] + raster.offsets[0]


def read_months(
    layer: str, months: list[str], zone: BaseGeometry
) -> np.ndarray:
    """Return the layer over the zone, one raster per month ("YYYY-MM").

    The result has the dimensions (month, row, column).
    """
    if min(months) < FIRST_MONTH:
        raise ValueError(f"WaPOR v3 level 2 starts in {FIRST_MONTH}")

    urls = [RASTER_URL.format(layer=layer, month=month) for month in months]

    # One after the other: reading in threads was not faster (2026-12-26)
    rasters = np.stack([read_raster(url, zone) for url in urls])

    if np.isnan(rasters).all():
        raise ValueError(f"{layer} has no data in this zone")

    return rasters
