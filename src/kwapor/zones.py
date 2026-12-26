"""Areas of interest, read from vector files."""

from pathlib import Path

import geopandas as gpd
from shapely.geometry.base import BaseGeometry


def read_zone(path: str | Path) -> BaseGeometry:
    """Return the area as one geometry, in longitude/latitude (EPSG:4326).

    Any file read by geopandas is accepted (shapefile, zipped or not, GeoJSON).
    All its features are merged.
    """
    features = gpd.read_file(path)

    if features.crs is None:
        raise ValueError(f"{path} has no coordinate system (.prj missing?)")

    # Hand-drawn outlines often cross themselves: repair them before merging
    outlines = features.to_crs("EPSG:4326").geometry.make_valid()
    zone = outlines.union_all()

    if zone.area == 0:
        raise ValueError(f"{path} contains no polygon")

    return zone
