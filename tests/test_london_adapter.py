import pandas as pd
import pytest

from fufu.data import iter_london_csv


def test_reads_original_london_datastore_column_names(tmp_path):
    path = tmp_path / "london.csv"
    path.write_text(
        "LCLid,stdorToU,DateTime,kWh/hh,Acorn,Acorn_grouped\n"
        "MAC000002,Std,01/11/2012 00:30:00,0.123,A,A\n"
        "MAC000002,Std,01/11/2012 01:00:00,0.145,A,A\n",
        encoding="utf-8",
    )

    chunks = list(iter_london_csv(path, chunksize=1))

    assert [len(chunk) for chunk in chunks] == [1, 1]
    assert list(chunks[0].columns) == [
        "timestamp",
        "household_id",
        "energy_kwh",
    ]
    assert chunks[0].loc[0, "household_id"] == "MAC000002"
    assert chunks[0].loc[0, "energy_kwh"] == pytest.approx(0.123)


def test_reads_processed_london_sample_column_names(tmp_path):
    path = tmp_path / "london_sample.csv"
    path.write_text(
        "id,time_of_use,datetime,kwh_hh,acorn,acorn_group\n"
        "MAC000002,Std,01/11/2012 00:30:00,0.123,A,A\n",
        encoding="utf-8",
    )

    frame = next(
        iter_london_csv(
            path,
            household_col="id",
            timestamp_col="datetime",
            energy_col="kwh_hh",
        )
    )

    assert frame.loc[0, "household_id"] == "MAC000002"
    assert frame.loc[0, "energy_kwh"] == pytest.approx(0.123)


def test_london_adapter_does_not_convert_interval_energy_to_power(tmp_path):
    path = tmp_path / "london.csv"
    path.write_text(
        "LCLid,stdorToU,DateTime,kWh/hh,Acorn,Acorn_grouped\n"
        "MAC000002,Std,01/11/2012 00:30:00,0.5,A,A\n",
        encoding="utf-8",
    )

    frame = next(iter_london_csv(path))

    # The source value is kWh per half-hour interval, not average kW.
    assert frame.loc[0, "energy_kwh"] == pytest.approx(0.5)
