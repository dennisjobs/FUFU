# Data directory

Keep downloaded datasets in local subdirectories:

- raw/: original source files (ignored by Git)
- processed/: cleaned intermediate files (ignored by Git)

Do not commit private, personal, or restricted household energy data.
Record each dataset's source, version, licence, timezone and preprocessing
steps.

## Meter CSV ingestion

FUFU's first ingestion utility is fufu.data.iter_meter_csv. It reads a CSV
incrementally and yields pandas DataFrames with this canonical schema:

| Column | Meaning |
| --- | --- |
| timestamp | Parsed meter-reading timestamp |
| household_id | Non-empty household identifier |
| energy_kwh | Numeric energy reading in kWh; missing readings remain NaN |

The default input column names are timestamp, household_id and energy_kwh.
Pass timestamp_col, household_col and energy_col to map a source dataset's
column names.

Timestamps remain timezone-naive by default. Pass an IANA timezone such as
Europe/London or Asia/Kolkata to localize naive timestamps and convert them
to UTC. Ambiguous or nonexistent daylight-saving timestamps are rejected
instead of silently guessed.

Example:

    from fufu.data import iter_meter_csv

    for chunk in iter_meter_csv(
        "data/raw/meter_readings.csv",
        chunksize=100_000,
    ):
        print(chunk.head())

Malformed timestamps, blank household IDs, malformed non-missing energy
values and infinite readings raise ValueError. Missing energy readings are
preserved as missing; they are never silently converted to zero.
