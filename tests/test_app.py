from pathlib import Path

import geopandas as gpd
import numpy as np
import pytest
import streamlit as st
from shapely.geometry import Point, box
from streamlit.testing.v1 import AppTest

from kwapor import cli, report
from kwapor.crops import CROPS

APP = Path(cli.__file__).with_name("app.py")


@pytest.fixture
def app(monkeypatch):
    """The application, with 1 mm and 1 gC/m2 per month and no network."""
    monkeypatch.setattr(
        report,
        "read_months",
        lambda layer, months, zone: np.ones((len(months), 1, 1)),
    )
    st.cache_data.clear()
    return AppTest.from_file(APP, default_timeout=30).run()


def upload(app, tmp_path, shape):
    app.selectbox[0].set_value("My own file").run()

    path = tmp_path / "zone.geojson"
    gpd.GeoDataFrame(geometry=[shape], crs="EPSG:4326").to_file(path)
    file = (path.name, path.read_bytes(), "application/geo+json")
    return app.file_uploader[0].set_value(file).run()


def test_nothing_is_computed_before_the_button(app):
    assert app.button

    assert not app.exception
    assert not app.metric


@pytest.mark.parametrize("crop", sorted(CROPS))
def test_ready_made_areas_are_computed_with_their_crop(app, crop):
    app.selectbox[0].set_value(f"Tadla, {crop} plots").run()
    app.button[0].click().run()

    assert not app.exception
    assert not app.error
    assert app.subheader[0].value.startswith(f"{crop}, ")

    # Study area and season only: the crop cannot be changed
    assert len(app.selectbox) == 2


def test_seasons_are_named_and_start_with_the_data(app):
    season = app.selectbox[1]

    assert "2018" in season.label
    assert season.options[-1] == "2018-2019"


def test_own_file_is_asked_for(app):
    app.selectbox[0].set_value("My own file").run()

    assert len(app.file_uploader) == 1
    assert not app.button


def test_results_are_those_of_the_command_line(app, tmp_path, capsys):
    upload(app, tmp_path, box(0, 0, 1, 1))
    app.selectbox[1].set_value("cereals")
    app.selectbox[2].set_value(2020)
    app.button[0].click().run()

    zone = str(tmp_path / "zone.geojson")
    cli.main(
        ["run", "--zone", zone, "--crop", "cereals", "--start-year", "2020"]
    )
    printed = capsys.readouterr().out

    assert not app.exception
    assert app.subheader[0].value == "cereals, 2020-2021"
    assert len(app.metric) == 3
    for metric in app.metric:
        assert f" {metric.value}\n" in printed
    assert not app.warning


def test_citrus_warns_and_other_inputs_hide_the_results(app, tmp_path):
    upload(app, tmp_path, box(0, 0, 1, 1))
    app.selectbox[1].set_value("citrus")
    app.button[0].click().run()

    assert app.warning[0].value.startswith("Do not use the yield")

    app.selectbox[1].set_value("cereals").run()

    assert not app.metric


def test_errors_name_the_file_of_the_user(app, tmp_path):
    upload(app, tmp_path, Point(0, 0))

    assert not app.exception
    assert app.error[0].value == "zone.geojson contains no polygon"


def test_reading_error_is_shown_without_results(app, tmp_path, monkeypatch):
    def fail(layer, months, zone):
        raise OSError("WaPOR does not answer")

    monkeypatch.setattr(report, "read_months", fail)
    upload(app, tmp_path, box(0, 0, 1, 1))
    app.button[0].click().run()

    assert app.error[0].value == "WaPOR does not answer"
    assert not app.metric


def test_command_starts_on_this_computer_only(monkeypatch):
    commands = []

    def fake_run(command):
        commands.append(command)
        return cli.subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(cli.subprocess, "run", fake_run)

    assert cli.main(["app"]) == 0
    assert str(APP) in commands[0]
    assert "--server.address=localhost" in commands[0]
    assert "--browser.gatherUsageStats=false" in commands[0]


def test_missing_application_is_one_line(monkeypatch, capsys):
    monkeypatch.setattr(cli.importlib.util, "find_spec", lambda name: None)

    assert cli.main(["app"]) == 1
    assert "add the extra" in capsys.readouterr().err
