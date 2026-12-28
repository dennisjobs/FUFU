# FUFU

**Forecasting with Unified Flexibility for Utilities**

An open-source research and engineering project exploring privacy-preserving
energy forecasting and flexible energy management for utilities.

## Initial research question

How does protecting household energy-consumption data through
differential privacy affect the utility of feeder-level demand forecasting?

## Initial development scope

1. Ingest and validate household smart-meter time series.
2. Aggregate households into synthetic feeders.
3. Establish transparent forecasting baselines.
4. Apply a rigorously specified differential-privacy mechanism to released
   aggregates.
5. Measure the privacy-utility trade-off.

## Project status

Early development. This repository is a research prototype scaffold.
It does not currently provide validated privacy guarantees, grid-control
capabilities, or demonstrated forecasting performance.

## Development setup

Python 3.11 or newer is recommended.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
python -m pytest -v
```

## Structure

```text
FUFU/
├── src/fufu/
│   ├── data/
│   ├── aggregation/
│   ├── forecasting/
│   ├── privacy/
│   └── evaluation/
├── tests/
├── data/
│   └── README.md
├── .gitignore
├── pyproject.toml
└── README.md
```

## Research and data principles

- Never commit raw household or otherwise sensitive data.
- Check dataset licences and terms before redistribution.
- Preserve missing readings as missing; do not silently convert them to zero.
- Use chronological train/validation/test splits for time-series work.
- Before claiming differential privacy, document the privacy unit,
  adjacency definition, sensitivity, mechanism, parameters, and composition.
- Compare complex methods against simple, reproducible baselines.
