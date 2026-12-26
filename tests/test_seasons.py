import pytest

from kwapor.crops import CROPS
from kwapor.seasons import season_months


# First month, last month and length, read from the 2022 Excel outputs
# (alfalfa and citrus: 12 months, sugar beet: 9, cereals: 7)
@pytest.mark.parametrize(
    ("crop_name", "first", "last", "length"),
    [
        ("citrus", "2020-09", "2021-08", 12),
        ("alfalfa", "2020-09", "2021-08", 12),
        ("cereals", "2020-11", "2021-05", 7),
        ("sugar_beet", "2020-10", "2021-06", 9),
    ],
)
def test_season_months(crop_name, first, last, length):
    months = season_months(CROPS[crop_name], start_year=2020)

    assert (months[0], months[-1], len(months)) == (first, last, length)
    assert months == sorted(set(months))
