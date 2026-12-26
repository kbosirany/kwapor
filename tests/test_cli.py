import geopandas as gpd
import numpy as np
import pytest
from shapely.geometry import box

from kwapor import cli, report


@pytest.fixture
def zone_file(tmp_path):
    path = tmp_path / "zone.geojson"
    gpd.GeoDataFrame(geometry=[box(0, 0, 1, 1)], crs="EPSG:4326").to_file(path)
    return str(path)


def run(zone, *options, crop="citrus"):
    return cli.main(
        ["run", "--zone", zone, "--crop", crop, "--start-year", *options]
    )


def test_run_prints_the_results_and_writes_the_file(
    zone_file, tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(
        report, "read_months", lambda layer, months, zone: np.ones((12, 1, 1))
    )
    output = tmp_path / "citrus.xlsx"

    assert run(zone_file, "2020", "--output", str(output)) == 0
    assert "Water consumption   12 mm" in capsys.readouterr().out
    assert output.exists()


@pytest.mark.parametrize(
    ("crop", "months", "warned"), [("citrus", 12, True), ("cereals", 7, False)]
)
def test_only_unreliable_yields_print_a_warning(
    crop, months, warned, zone_file, monkeypatch, capsys
):
    monkeypatch.setattr(
        report,
        "read_months",
        lambda layer, names, zone: np.ones((months, 1, 1)),
    )

    assert run(zone_file, "2020", crop=crop) == 0
    assert ("WARNING: Do not use" in capsys.readouterr().out) == warned


def test_errors_are_one_line_without_traceback(zone_file, tmp_path, capsys):
    assert run(zone_file, "2016") == 1
    assert capsys.readouterr().err == (
        "kwapor: WaPOR v3 level 2 starts in 2018-01\n"
    )

    assert run(str(tmp_path / "absent.shp"), "2020") == 1
    assert capsys.readouterr().err.startswith("kwapor: ")


@pytest.mark.parametrize("name", ["citrus.csv", "absent/citrus.xlsx"])
def test_wrong_output_is_refused_before_reading(name, zone_file, tmp_path):
    with pytest.raises(SystemExit):
        run(zone_file, "2020", "--output", str(tmp_path / name))
