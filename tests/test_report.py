import numpy as np
import openpyxl
import pytest

from kwapor import report as report_module
from kwapor.report import season_report, write_excel
from kwapor.wapor import AETI

# Two pixels, the same every month. Cereal season: 7 months
MONTHLY_AETI = [[50.0, 100.0]]  # mm
MONTHLY_NPP = [[100.0, 100.0]]  # gC/m2


@pytest.fixture
def cereals(monkeypatch):
    def fake_read_months(layer, months, zone):
        values = MONTHLY_AETI if layer == AETI else MONTHLY_NPP
        return np.stack([np.array(values)] * len(months))

    monkeypatch.setattr(report_module, "read_months", fake_read_months)
    return season_report(zone=None, crop_name="cereals", start_year=2020)


def test_season_matches_hand_calculation(cereals):
    # AETI: 350 and 700 mm. NPP: 700 gC/m2 on both pixels
    # Yield: 700 x 22.222 x 0.65 x 0.3 / 0.85 = 3568.592 kg/ha
    # Productivity: 3568.592 / 3500 = 1.019598 and / 7000 = 0.509799
    assert cereals.pixels == 2
    assert cereals.water_consumption_mm == pytest.approx(525)
    assert cereals.yield_kg_ha == pytest.approx(3568.592)
    assert cereals.water_productivity_kg_m3 == pytest.approx(0.764698, rel=1e-5)


def test_excel_file_holds_results_parameters_and_months(cereals, tmp_path):
    path = tmp_path / "cereals.xlsx"
    write_excel(cereals, path)

    workbook = openpyxl.load_workbook(path)
    results = dict(workbook["results"].iter_rows(min_row=2, values_only=True))
    parameters = dict(
        workbook["parameters"].iter_rows(min_row=2, values_only=True)
    )
    months = list(workbook["monthly"].iter_rows(values_only=True))

    assert results["season"] == "2020-2021"
    assert results["water_consumption_mm"] == pytest.approx(525)
    assert parameters["harvest_index"] == 0.3
    assert months[0] == ("month", "aeti_mm", "npp_gc_m2")
    assert months[1] == ("2020-11", 75, 100)
    assert len(months) == 1 + 7
