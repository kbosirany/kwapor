"""Crop parameters.

Seasons come from the 2022 notebooks, for the Tadla irrigated area in Morocco.
The other values are published ones, never adjusted to match observed yields:

[1] IHE Delft, WaPOR biomass production validation exercise, annex 1
    https://ocw.un-ihe.org/mod/resource/view.php?id=20003
[2] FAO and IHE Delft (2019), WaPOR quality assessment, table 30 (Fayoum)
    https://openknowledge.fao.org/server/api/core/bitstreams/77718913-2394-47a5-b8ad-3b91017612e6/content
[3] UC Davis (1991), California Alfalfa Symposium, table 2
    https://alfalfasymposium.ucdavis.edu/+symposium/proceedings/1991/91-63.Pdf
[4] University of California, Alfalfa management publication 8300
    https://alfalfa.sf.ucdavis.edu/sites/g/files/dgvnsk12586/files/media/documents/UCAlfalfa8300Curing-reg.pdf
[5] FAO (2024), AquaCrop 7.2 reference manual, annex I.7
    https://www.fao.org/media/docs/aquacroplibraries/default-document-library/annexesaquacropversion7-2.pdf
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Crop:
    """Growing season and biomass partition of a crop.

    The season starts in one calendar year and ends in the next one.
    """

    # First and last months of the season, both included (1 to 12)
    first_month: int
    last_month: int

    # Harvested part of the above-ground biomass (-)
    harvest_index: float

    # Water in the harvested fresh matter (-)
    moisture_content: float

    # Above-ground part of the total biomass (-). Default of WaPOR [2]
    above_ground_ratio: float = 0.65

    # Ratio to the light use efficiency of a C3 crop (-): 1.0 for C3 crops [1]
    light_use_correction: float = 1.0

    # Known limit of the results, shown to the user with them
    warning: str = ""


CROPS = {
    # Oranges [1], also used by [2] on an irrigated area in Egypt
    "citrus": Crop(
        first_month=9,
        last_month=8,
        harvest_index=0.22,
        moisture_content=0.85,
        # Comparison in AGENTS.md
        warning=(
            "Do not use the yield and water productivity of citrus: the "
            "yield is about half of those observed in the Tadla. "
            "The water consumption is not affected."
        ),
    ),
    # Harvest index: the whole above-ground part is cut [3]. Moisture: 0.75 to
    # 0.83 in the field [4], the 2022 value is kept. The yield is fresh forage,
    # not hay
    "alfalfa": Crop(
        first_month=9, last_month=8, harvest_index=1.0, moisture_content=0.75
    ),
    # Wheat, irrigated area in Egypt [2]
    "cereals": Crop(
        first_month=11, last_month=5, harvest_index=0.45, moisture_content=0.15
    ),
    # Harvest index and moisture [1], close to AquaCrop: 0.65 to 0.75 and 0.75
    # to 0.80 [5]. The harvested root is below ground: the index applies to the
    # total biomass, so the above-ground ratio is 1 (our reading)
    "sugar_beet": Crop(
        first_month=10,
        last_month=6,
        harvest_index=0.6,
        moisture_content=0.8,
        above_ground_ratio=1.0,
    ),
}
