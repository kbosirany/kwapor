"""Growing seasons as lists of months."""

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
