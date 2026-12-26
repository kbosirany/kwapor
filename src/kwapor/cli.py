"""Command line.

kwapor run --zone FILE --crop NAME --start-year YEAR
kwapor app
"""

import argparse
import importlib.util
import logging
import subprocess
import sys
from pathlib import Path

from pyogrio.errors import DataSourceError

from kwapor.crops import CROPS
from kwapor.report import season_report, write_excel
from kwapor.zones import read_zone


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="kwapor")
    commands = parser.add_subparsers(dest="command", required=True)

    run = commands.add_parser(
        "run", help="water consumption, yield and productivity of a season"
    )
    run.add_argument(
        "--zone", type=Path, required=True, help="shapefile or GeoJSON"
    )
    run.add_argument("--crop", choices=sorted(CROPS), required=True)
    run.add_argument(
        "--start-year", type=int, required=True,
        help="year of the first month (2018 or later)",
    )
    run.add_argument("--output", type=Path, help="Excel file (.xlsx) to write")

    commands.add_parser("app", help="open the local web application")

    return parser


def start_app() -> int:
    """Run the web application until the user stops it (Ctrl+C)."""
    modules = ("folium", "streamlit", "streamlit_folium")
    if not all(importlib.util.find_spec(name) for name in modules):
        print(
            "kwapor: the application is not installed, add the extra "
            '"app" (uv sync --extra app)',
            file=sys.stderr,
        )
        return 1

    command = [
        sys.executable, "-m", "streamlit", "run",
        str(Path(__file__).with_name("app.py")),
        # Reachable from this computer only, nothing sent to Streamlit
        "--server.address=localhost",
        "--browser.gatherUsageStats=false",
        "--server.showEmailPrompt=false",
        # No "Deploy" button
        "--client.toolbarMode=minimal",
    ]

    try:
        return subprocess.run(command).returncode
    except KeyboardInterrupt:
        return 0


def main(arguments: list[str] | None = None) -> int:
    parser = build_parser()
    options = parser.parse_args(arguments)

    if options.command == "app":
        return start_app()

    # Checked before the reading, which takes about a minute
    if options.output and options.output.suffix != ".xlsx":
        parser.error("--output must end with .xlsx")
    if options.output and not options.output.parent.is_dir():
        parser.error(f"{options.output.parent} is not a folder")

    # Progress goes to the error stream, results to the output
    logging.basicConfig(format="%(message)s", stream=sys.stderr)
    logging.getLogger("kwapor").setLevel(logging.INFO)

    try:
        zone = read_zone(options.zone)
        report = season_report(zone, options.crop, options.start_year)
        if options.output:
            write_excel(report, options.output)
    except (ValueError, OSError, DataSourceError) as error:
        print(f"kwapor: {error}", file=sys.stderr)
        return 1

    for row in report.monthly.itertuples():
        print(f"{row.month}  {row.aeti_mm:7.1f} mm")

    print(f"Pixels              {report.pixels}")
    print(f"Water consumption   {report.water_consumption_mm:.0f} mm")
    print(f"Yield               {report.yield_kg_ha:.0f} kg/ha")
    print(f"Water productivity  {report.water_productivity_kg_m3:.2f} kg/m3")

    if CROPS[options.crop].warning:
        print(f"WARNING: {CROPS[options.crop].warning}")

    return 0
