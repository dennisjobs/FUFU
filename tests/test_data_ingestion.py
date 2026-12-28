import numpy as np
import pandas as pd
import pytest

from fufu.data import iter_meter_csv


def write_csv(tmp_path, text):
    path = tmp_path / "meters.csv"
    path.write_text(text, encoding="utf-8")
    return path


def test_reads_and_normalizes_csv_in_chunks(tmp_path):
    path = write_csv(
        tmp_path,
        "timestamp,household_id,energy_kwh\n"
        "2024-01-01 00:00:00, H1 ,0.25\n"
        "2024-01-01 00:30:00,H2,\n"
        "2024-01-01 01:00:00,H1,0.40\n",
    )

    chunks = list(iter_meter_csv(path, chunksize=2))

    assert [len(chunk) for chunk in chunks] == [2, 1]
    assert list(chunks[0].columns) == [
        "timestamp",
        "household_id",
        "energy_kwh",
    ]
    assert chunks[0].loc[0, "household_id"] == "H1"
    assert chunks[0].loc[0, "energy_kwh"] == pytest.approx(0.25)
    assert np.isnan(chunks[0].loc[1, "energy_kwh"])


def test_rejects_invalid_timestamp_with_csv_row_number(tmp_path):
    path = write_csv(
        tmp_path,
        "timestamp,household_id,energy_kwh\n"
        "not-a-date,H1,0.25\n",
    )

    with pytest.raises(ValueError, match=r"CSV rows: \[2\]"):
        list(iter_meter_csv(path))


def test_rejects_blank_household_id(tmp_path):
    path = write_csv(
        tmp_path,
        "timestamp,household_id,energy_kwh\n"
        "2024-01-01 00:00:00,   ,0.25\n",
    )

    with pytest.raises(ValueError, match="Missing household IDs"):
        list(iter_meter_csv(path))


def test_rejects_malformed_energy_but_preserves_missing_energy(tmp_path):
    path = write_csv(
        tmp_path,
        "timestamp,household_id,energy_kwh\n"
        "2024-01-01 00:00:00,H1,\n"
        "2024-01-01 00:30:00,H2,unknown\n",
    )

    with pytest.raises(ValueError, match="Invalid energy values"):
        list(iter_meter_csv(path))


def test_localizes_naive_timestamps_to_utc(tmp_path):
    path = write_csv(
        tmp_path,
        "timestamp,household_id,energy_kwh\n"
        "2024-01-01 00:00:00,H1,0.25\n",
    )

    frame = next(iter_meter_csv(path, timezone="Asia/Kolkata"))

    assert str(frame["timestamp"].dt.tz) == "UTC"
    assert frame.loc[0, "timestamp"] == pd.Timestamp("2023-12-31 18:30:00", tz="UTC")


def test_rejects_non_positive_chunksize(tmp_path):
    path = write_csv(
        tmp_path,
        "timestamp,household_id,energy_kwh\n"
        "2024-01-01 00:00:00,H1,0.25\n",
    )

    with pytest.raises(ValueError, match="chunksize"):
        list(iter_meter_csv(path, chunksize=0))
