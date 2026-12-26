"""Results of a season over an area, and their export to Excel."""

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import BinaryIO

import numpy as np
import pandas as pd
from shapely.geometry.base import BaseGeometry

from kwapor.crops import CROPS
from kwapor.indicators import crop_yield, water_productivity
from kwapor.seasons import season_months
from kwapor.wapor import AETI, NPP, read_months


@dataclass(frozen=True)
class SeasonReport:
    """Averages over the pixels of the area."""

    crop_name: str
    start_year: int
    pixels: int
    water_consumption_mm: float
    yield_kg_ha: float
    water_productivity_kg_m3: float

    # Columns: month, aeti_mm, npp_gc_m2
    monthly: pd.DataFrame


def season_report(
    zone: BaseGeometry, crop_name: str, start_year: int
) -> SeasonReport:
    """Read WaPOR over the area and compute the indicators of the season."""
    crop = CROPS[crop_name]
    months = season_months(crop, start_year)

    # Dimensions: month, row, column
    aeti = read_months(AETI, months, zone)
    npp = read_months(NPP, months, zone)

    # A pixel with a missing month has no seasonal total
    season_aeti = aeti.sum(axis=0)
    season_yield = crop_yield(npp.sum(axis=0), crop)
    productivity = water_productivity(season_yield, season_aeti)

    return SeasonReport(
        crop_name=crop_name,
        start_year=start_year,
        pixels=int(np.isfinite(productivity).sum()),
        water_consumption_mm=float(np.nanmean(season_aeti)),
        yield_kg_ha=float(np.nanmean(season_yield)),
        water_productivity_kg_m3=float(np.nanmean(productivity)),
        monthly=pd.DataFrame(
            {
                "month": months,
                "aeti_mm": np.nanmean(aeti, axis=(1, 2)),
                "npp_gc_m2": np.nanmean(npp, axis=(1, 2)),
            }
        ),
    )


def write_excel(report: SeasonReport, path: str | Path | BinaryIO) -> None:
    """Write the report, with the parameters needed to compute it again."""
    crop = CROPS[report.crop_name]

    results = {
        "crop": report.crop_name,
        "season": f"{report.start_year}-{report.start_year + 1}",
        "pixels": report.pixels,
        "water_consumption_mm": report.water_consumption_mm,
        "yield_kg_ha": report.yield_kg_ha,
        "water_productivity_kg_m3": report.water_productivity_kg_m3,
    }

    parameters = {"source": f"WaPOR v3, {AETI} and {NPP}", **asdict(crop)}

    # The warning goes next to the results, not among the parameters
    warning = parameters.pop("warning")
    if warning:
        results["warning"] = warning

    with pd.ExcelWriter(path, engine="openpyxl") as workbook:
        for sheet, content in (
            ("results", results),
            ("parameters", parameters),
        ):
            table = pd.DataFrame(content.items(), columns=["name", "value"])
            table.to_excel(workbook, sheet_name=sheet, index=False)

        report.monthly.to_excel(workbook, sheet_name="monthly", index=False)
