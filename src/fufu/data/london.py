"""Adapters for public smart-meter datasets."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pandas as pd

from fufu.data.ingestion import iter_meter_csv


def iter_london_csv(
    path: str | Path,
    *,
    chunksize: int = 250_000,
    timestamp_col: str = "DateTime",
    household_col: str = "LCLid",
    energy_col: str = "kWh/hh",
    timestamp_format: str | None = "%d/%m/%Y %H:%M:%S",
    timezone: str | None = None,
) -> Iterator[pd.DataFrame]:
    """Read a London Datastore Low Carbon London smart-meter CSV.

    Defaults match the original UK Power Networks column names:
    LCLid, DateTime and kWh/hh. For the commonly circulated processed
    sample, pass household_col="id", timestamp_col="datetime" and
    energy_col="kwh_hh".

    The energy column is kWh consumed during a half-hour interval. It is
    retained as interval energy; it is not converted to kW.

    The source timestamps are parsed but are timezone-naive by default.
    Supply timezone explicitly only when the chosen source file's time basis
    is known. Do not assume local civil time for every mirror or derivative.
    """
    return iter_meter_csv(
        path,
        timestamp_col=timestamp_col,
        household_col=household_col,
        energy_col=energy_col,
        chunksize=chunksize,
        timestamp_format=timestamp_format,
        timezone=timezone,
    )
