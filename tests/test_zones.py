import geopandas as gpd
import pytest
from shapely.geometry import Point, Polygon, box

from kwapor.zones import read_zone


def write(path, shapes, crs="EPSG:4326"):
    gpd.GeoDataFrame(geometry=shapes, crs=crs).to_file(path)
    return path


def test_features_are_merged(tmp_path):
    path = write(tmp_path / "z.shp", [box(0, 0, 1, 1), box(1, 0, 2, 1)])

    assert read_zone(path).equals(box(0, 0, 2, 1))


def test_projected_file_is_converted_to_degrees(tmp_path):
    # UTM 29N: x = 500 km is the central meridian, 9 degrees West
    path = write(
        tmp_path / "z.shp", [box(499_000, 0, 501_000, 1000)], "EPSG:32629"
    )

    assert read_zone(path).centroid.x == pytest.approx(-9)


def test_self_crossing_outline_is_repaired(tmp_path):
    bow_tie = Polygon([(0, 0), (2, 2), (2, 0), (0, 2)])
    zone = read_zone(write(tmp_path / "z.shp", [bow_tie]))

    # Two triangles of base 2 and height 1
    assert zone.is_valid
    assert zone.area == pytest.approx(2)


def test_missing_coordinate_system_is_refused(tmp_path):
    with pytest.warns(UserWarning, match="crs"):
        path = write(tmp_path / "z.shp", [box(0, 0, 1, 1)], crs=None)

    with pytest.raises(ValueError, match="coordinate system"):
        read_zone(path)


def test_file_without_polygon_is_refused(tmp_path):
    with pytest.raises(ValueError, match="no polygon"):
        read_zone(write(tmp_path / "z.shp", [Point(0, 0)]))
