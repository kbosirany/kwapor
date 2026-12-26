"""WaPOR v3 monthly rasters, read over an area without a full download.

Catalogue:
https://data.apps.fao.org/gismgr/api/v2/catalog/workspaces/WAPOR-3/mapsets
"""

import logging

import numpy as np
import rasterio
import rasterio.errors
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

# Read options of GDAL. A stalled request is dropped and tried again, instead
# of blocking for ever. Times in seconds
GDAL_OPTIONS = {
    "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",  # no remote folder listing
    "GDAL_HTTP_CONNECTTIMEOUT": 10,
    "GDAL_HTTP_TIMEOUT": 30,
    "GDAL_HTTP_MAX_RETRY": 3,
    "GDAL_HTTP_RETRY_DELAY": 1,
}

logger = logging.getLogger(__name__)


def read_raster(path: str, zone: BaseGeometry) -> np.ndarray:
    """Return the pixels whose centre is in the zone, NaN elsewhere.

    The scale factor stored in the raster is applied. The zone is in the
    coordinate system of the raster (EPSG:4326 for WaPOR).
    """
    with rasterio.Env(**GDAL_OPTIONS):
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

    rasters = []

    # One after the other: reading in threads was not faster (2026-12-26)
    for month in months:
        logger.info("Reading %s %s", layer, month)
        url = RASTER_URL.format(layer=layer, month=month)

        try:
            raster = read_raster(url, zone)
        except rasterio.errors.RasterioIOError as error:
            raise OSError(
                f"cannot read {layer} for {month}, not published yet or "
                f"network problem ({error})"
            ) from error

        if np.isnan(raster).all():
            raise ValueError(f"{layer} has no data in this zone for {month}")

        rasters.append(raster)

    return np.stack(rasters)
