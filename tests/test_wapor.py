import socket
import time

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box

from kwapor import wapor

NODATA = -9999


@pytest.fixture
def raster(tmp_path):
    """3 x 3 pixels of 1 degree, from (0, 0) to (3, 3), scale 0.1."""
    path = tmp_path / "raster.tif"
    values = np.array(
        [[10, 20, 30], [40, 50, 60], [70, NODATA, 90]], dtype="int16"
    )

    with rasterio.open(
        path, "w", driver="GTiff", width=3, height=3, count=1, dtype="int16",
        crs="EPSG:4326", transform=from_origin(0, 3, 1, 1), nodata=NODATA,
    ) as dataset:
        dataset.write(values, 1)
        dataset.scales = (0.1,)

    return str(path)


def test_only_the_zone_is_read_and_scaled(raster):
    # Two left columns, two bottom rows: 40, 50, 70 and one missing pixel
    values = wapor.read_raster(raster, box(0, 0, 2, 2))

    np.testing.assert_allclose(values, [[4, 5], [7, np.nan]])


def test_pixels_outside_an_irregular_zone_are_missing(raster):
    # L shape: bottom-left 2 x 2 block without its top-right pixel
    zone = box(0, 0, 2, 2) - box(1, 1, 2, 2)

    values = wapor.read_raster(raster, zone)

    np.testing.assert_allclose(values, [[4, np.nan], [7, np.nan]])


def test_months_are_stacked_in_order(raster, monkeypatch):
    monkeypatch.setattr(wapor, "RASTER_URL", raster)

    months = ["2020-01", "2020-02"]
    values = wapor.read_months(wapor.AETI, months, box(0, 1, 3, 3))

    assert values.shape == (2, 2, 3)


def test_url_follows_the_fao_catalogue():
    # downloadUrl given by the catalogue for January 2018
    assert wapor.RASTER_URL.format(layer=wapor.AETI, month="2018-01") == (
        "https://storage.googleapis.com/fao-gismgr-wapor-3-data/DATA/WAPOR-3/"
        "MAPSET/L2-AETI-M/WAPOR-3.L2-AETI-M.2018-01.tif"
    )


def test_seasons_before_2018_are_refused():
    with pytest.raises(ValueError, match="2018-01"):
        wapor.read_months(wapor.AETI, ["2017-12", "2018-01"], box(0, 0, 1, 1))


def test_zone_without_data_is_refused(raster, monkeypatch):
    monkeypatch.setattr(wapor, "RASTER_URL", raster)

    with pytest.raises(ValueError, match="no data"):
        wapor.read_months(wapor.AETI, ["2020-01"], box(1, 0, 2, 1))


def test_silent_server_does_not_block_the_reading(monkeypatch):
    # The server accepts the connection and never answers
    with socket.create_server(("127.0.0.1", 0)) as server:
        port = server.getsockname()[1]
        url = f"http://127.0.0.1:{port}/raster.tif"

        monkeypatch.setattr(wapor, "RASTER_URL", url)
        monkeypatch.setitem(wapor.GDAL_OPTIONS, "GDAL_HTTP_TIMEOUT", 1)
        monkeypatch.setitem(wapor.GDAL_OPTIONS, "GDAL_HTTP_MAX_RETRY", 0)

        start = time.monotonic()
        with pytest.raises(OSError, match="cannot read L2-AETI-M for 2020-01"):
            wapor.read_months(wapor.AETI, ["2020-01"], box(0, 0, 1, 1))

        assert time.monotonic() - start < 10
