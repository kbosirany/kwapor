"""Growing seasons as lists of months."""

from datetime import date

from kwapor.crops import Crop


def season_months(crop: Crop, start_year: int) -> list[str]:
    """Return the months of the season as "YYYY-MM", in order."""
    first_year = [
        f"{start_year}-{month:02d}" for month in range(crop.first_month, 13)
    ]

    second_year = [
        f"{start_year + 1}-{month:02d}"
        for month in range(1, crop.last_month + 1)
    ]

    return first_year + second_year


def finished_seasons(crop: Crop, first_month: str, today: date) -> list[int]:
    """Return the start years of the seasons that are over, latest first.

    `first_month` ("YYYY-MM") is the first one with data.
    """
    current_month = f"{today:%Y-%m}"
    start_years = []

    for start_year in range(int(first_month[:4]), today.year + 1):
        months = season_months(crop, start_year)

        if months[0] >= first_month and months[-1] < current_month:
            start_years.append(start_year)

    return start_years[::-1]
