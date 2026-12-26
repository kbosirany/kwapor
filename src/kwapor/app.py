"""Local web application, started by "kwapor app".

It only collects the inputs, calls the package and shows its results: no
calculation belongs here.
"""

import io
import tempfile
from datetime import date
from pathlib import Path

import folium
import streamlit as st
from pyogrio.errors import DataSourceError
from shapely.geometry.base import BaseGeometry
from streamlit_folium import st_folium

from kwapor.crops import CROPS
from kwapor.report import SeasonReport, season_report, write_excel
from kwapor.zones import read_zone

ERRORS = (ValueError, OSError, DataSourceError)


# Streamlit runs this file again at each click: the cache keeps what was
# already read


@st.cache_data(max_entries=20, show_spinner=False)
def load_zone(file_name: str, content: bytes) -> BaseGeometry:
    """Read an uploaded file through a temporary copy."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / Path(file_name).name
        path.write_bytes(content)

        try:
            return read_zone(path)
        except ERRORS as error:
            # The user knows the name of the file, not the temporary folder
            message = str(error).replace(str(path), file_name)
            raise ValueError(message) from error


@st.cache_data(
    max_entries=20, show_spinner="Reading WaPOR, about one minute..."
)
def compute(
    file_name: str, content: bytes, crop_name: str, start_year: int
) -> SeasonReport:
    return season_report(load_zone(file_name, content), crop_name, start_year)


def show_map(zone: BaseGeometry) -> None:
    west, south, east, north = zone.bounds

    outline = folium.Map()
    folium.GeoJson(zone.__geo_interface__).add_to(outline)
    outline.fit_bounds([[south, west], [north, east]])

    # Nothing returned: moving the map does not run the file again
    st_folium(
        outline, height=400, use_container_width=True, returned_objects=[]
    )


def show_report(report: SeasonReport) -> None:
    season = f"{report.start_year}-{report.start_year + 1}"
    st.subheader(f"{report.crop_name}, {season}")

    if CROPS[report.crop_name].warning:
        st.warning(CROPS[report.crop_name].warning)

    # Same rounding as "kwapor run"
    water, crop_yield, productivity = st.columns(3)
    water.metric("Water consumption", f"{report.water_consumption_mm:.0f} mm")
    crop_yield.metric("Yield", f"{report.yield_kg_ha:.0f} kg/ha")
    productivity.metric(
        "Water productivity", f"{report.water_productivity_kg_m3:.2f} kg/m3"
    )
    st.caption(f"Averages over {report.pixels} pixels")

    st.line_chart(
        report.monthly,
        x="month",
        y="aeti_mm",
        x_label="Month",
        y_label="Water consumption (mm)",
    )

    workbook = io.BytesIO()
    write_excel(report, workbook)
    st.download_button(
        "Download the Excel file",
        workbook.getvalue(),
        file_name=f"{report.crop_name}_{season}.xlsx",
    )


def main() -> None:
    st.set_page_config(page_title="kwapor")
    st.title("kwapor")
    st.write("Water consumption, yield and water productivity, from WaPOR.")

    uploaded = st.file_uploader(
        "Zone (zipped shapefile, GeoJSON or GeoPackage)",
        type=["zip", "geojson", "gpkg"],
    )
    crop_name = st.selectbox("Crop", sorted(CROPS))
    start_year = st.number_input(
        "Year of the first month",
        min_value=2018,
        max_value=date.today().year,
        # The last season that is complete whatever the crop and the date
        value=date.today().year - 2,
    )

    if uploaded is None:
        return

    inputs = (uploaded.name, uploaded.getvalue(), crop_name, start_year)

    try:
        show_map(load_zone(*inputs[:2]))

        if st.button("Compute", type="primary"):
            st.session_state.computed = inputs

        # Results of other inputs are never left on screen
        if st.session_state.get("computed") == inputs:
            show_report(compute(*inputs))
    except ERRORS as error:
        st.session_state.computed = None
        st.error(str(error))


if __name__ == "__main__":
    main()
