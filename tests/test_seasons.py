from datetime import date

import pytest

from kwapor.crops import CROPS
from kwapor.seasons import finished_seasons, season_months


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


@pytest.mark.parametrize(
    ("today", "expected"),
    [
        # The season 2019-2020 of citrus ends in August 2020
        (date(2020, 8, 31), [2018]),
        (date(2020, 9, 1), [2019, 2018]),
    ],
)
def test_seasons_are_offered_once_over(today, expected):
    assert finished_seasons(CROPS["citrus"], "2018-01", today) == expected


def test_seasons_started_before_the_data_are_not_offered():
    seasons = finished_seasons(
        CROPS["citrus"], "2018-10", today=date(2020, 12, 1)
    )

    assert seasons == [2019]
