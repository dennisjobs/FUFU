# Data directory

Keep downloaded datasets in local subdirectories:

- raw/: original source files (ignored by Git)
- processed/: cleaned intermediate files (ignored by Git)

Do not commit private, personal, or restricted household energy data.
Record each dataset's source, version, licence, timezone and preprocessing
steps.

## Generic meter CSV ingestion

FUFU's generic loader is fufu.data.iter_meter_csv. It reads a CSV
incrementally and yields pandas DataFrames with this canonical schema:

| Column | Meaning |
| --- | --- |
| timestamp | Parsed meter-reading timestamp |
| household_id | Non-empty household identifier |
| energy_kwh | Numeric energy reading in kWh; missing readings remain NaN |

The default input column names are timestamp, household_id and energy_kwh.
Pass timestamp_col, household_col and energy_col to map a source dataset's
column names.

## London Datastore adapter

Use fufu.data.iter_london_csv for the original UK Power Networks Low Carbon
London smart-meter files. Its default source columns are:

| Source column | Meaning |
| --- | --- |
| LCLid | Household identifier |
| DateTime | Reading timestamp |
| kWh/hh | Energy consumed during the half-hour interval |

The adapter also supports the processed sample's column names by passing
household_col="id", timestamp_col="datetime" and energy_col="kwh_hh".

Example for the original source format:

    from fufu.data import iter_london_csv

    for chunk in iter_london_csv(
        "data/raw/london.csv",
        chunksize=100_000,
    ):
        print(chunk.head())

The source energy value is kWh per half-hour interval. FUFU retains it as
interval energy. It does not silently relabel it as kW. Average interval
power, if required for a later analysis, is derived as energy_kwh / 0.5.

Timestamps are timezone-naive by default. Supply timezone explicitly only
when the source file's time basis is known. Do not assume that every mirror
or processed derivative uses the same timezone convention. If localization
is requested, ambiguous or nonexistent daylight-saving timestamps are
rejected rather than guessed.

Malformed timestamps, blank household IDs, malformed non-missing energy
values and infinite readings raise ValueError. Missing energy readings are
preserved as missing; they are never silently converted to zero.

## Dataset provenance

The London Datastore describes the Low Carbon London sample as 5,567
households with half-hourly readings from November 2011 to February 2014.
The original download is large. Keep raw files outside Git and record the
download URL, retrieval date, file checksum, licence and preprocessing
configuration before analysis.
