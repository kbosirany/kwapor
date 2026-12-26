import numpy as np
import pytest

from kwapor.crops import CROPS
from kwapor.indicators import crop_yield, water_productivity


def test_citrus_yield_matches_hand_calculation():
    # 1000 gC/m2 -> 22222 kg/ha dry matter -> x 0.65 = 14444.3 above ground
    # -> x 0.22 = 3177.746 harvested -> / (1 - 0.85) = 21184.97 fresh
    assert crop_yield(1000, CROPS["citrus"]) == pytest.approx(21184.97)


def test_cereal_yield_matches_hand_calculation():
    # 600 x 22.222 = 13333.2 -> x 0.65 = 8666.58 -> x 0.45 = 3899.961
    # -> / 0.85 = 4588.189
    assert crop_yield(600, CROPS["cereals"]) == pytest.approx(4588.189)


def test_alfalfa_yield_is_the_whole_above_ground_part():
    # 1000 x 22.222 x 0.65 = 14444.3 -> x 1 -> / 0.25 = 57777.2
    assert crop_yield(1000, CROPS["alfalfa"]) == pytest.approx(57777.2)


def test_sugar_beet_yield_counts_the_root():
    # 1000 x 22.222 = 22222 total dry matter -> x 0.6 = 13333.2 -> / 0.2
    assert crop_yield(1000, CROPS["sugar_beet"]) == pytest.approx(66666)


def test_water_productivity_matches_hand_calculation():
    # 9000 kg/ha over 900 mm = 9000 m3/ha -> 1 kg/m3
    assert water_productivity(9000, 900) == pytest.approx(1.0)


def test_arrays_keep_missing_pixels_and_drop_dry_ones():
    yields = crop_yield(np.array([1000, np.nan, 1000]), CROPS["citrus"])
    productivity = water_productivity(yields, np.array([900, 900, 0]))

    assert productivity[0] == pytest.approx(21184.97 / 9000)
    assert np.isnan(productivity[1:]).all()
