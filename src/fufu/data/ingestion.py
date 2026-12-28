"""Chunked ingestion and validation for household smart-meter CSV files."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import numpy as np
import pandas as pd


def iter_meter_csv(
    path: str | Path,
    *,
    timestamp_col: str = "timestamp",
    household_col: str = "household_id",
    energy_col: str = "energy_kwh",
    chunksize: int = 250_000,
    timestamp_format: str | None = None,
    timezone: str | None = None,
) -> Iterator[pd.DataFrame]:
    """Yield validated meter readings from a CSV in bounded-size chunks.

    Each yielded frame has the canonical columns timestamp, household_id
    and energy_kwh. Missing energy readings are kept as NaN. Missing/invalid
    timestamps, blank household IDs, malformed numeric readings and infinite
    energy values raise ValueError.

    Timestamps remain timezone-naive when timezone is None. If a timezone
    is supplied, naive timestamps are localized to it and converted to UTC.
    Ambiguous/nonexistent local times raise rather than being guessed.
    """
    if chunksize <= 0:
        raise ValueError("chunksize must be a positive integer")

    columns = [timestamp_col, household_col, energy_col]
    if len(set(columns)) != len(columns):
        raise ValueError("timestamp_col, household_col and energy_col must differ")

    reader = pd.read_csv(
        Path(path),
        usecols=columns,
        dtype={
            timestamp_col: "string",
            household_col: "string",
            energy_col: "string",
        },
        chunksize=chunksize,
    )

    row_offset = 0
    for chunk in reader:
        row_count = len(chunk)
        csv_rows = np.arange(row_offset + 2, row_offset + row_count + 2)

        timestamps = pd.to_datetime(
            chunk[timestamp_col],
            format=timestamp_format,
            errors="coerce",
        )
        bad_timestamps = timestamps.isna().to_numpy()
        if bad_timestamps.any():
            rows = csv_rows[bad_timestamps].tolist()
            raise ValueError(f"Missing or invalid timestamps at CSV rows: {rows[:10]}")

        if timezone is not None:
            try:
                if timestamps.dt.tz is None:
                    timestamps = timestamps.dt.tz_localize(
                        timezone,
                        ambiguous="raise",
                        nonexistent="raise",
                    )
                timestamps = timestamps.dt.tz_convert("UTC")
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Could not localize timestamps using timezone {timezone!r}: {exc}"
                ) from exc

        household_ids = chunk[household_col].str.strip()
        bad_ids = household_ids.isna() | household_ids.eq("")
        if bad_ids.any():
            rows = csv_rows[bad_ids.to_numpy()].tolist()
            raise ValueError(f"Missing household IDs at CSV rows: {rows[:10]}")

        raw_energy = chunk[energy_col].str.strip()
        missing_energy = raw_energy.isna() | raw_energy.eq("")
        energy = pd.to_numeric(raw_energy.mask(missing_energy), errors="coerce")
        malformed_energy = (~missing_energy) & energy.isna()
        if malformed_energy.any():
            rows = csv_rows[malformed_energy.to_numpy()].tolist()
            raise ValueError(f"Invalid energy values at CSV rows: {rows[:10]}")

        finite_values = np.isfinite(energy.dropna().to_numpy(dtype=float))
        if not finite_values.all():
            raise ValueError("Energy readings must be finite numbers")

        yield pd.DataFrame(
            {
                "timestamp": timestamps,
                "household_id": household_ids,
                "energy_kwh": energy.astype("float64"),
            }
        )

        row_offset += row_count
