# Kathmandu Valley particulate pollution
Study temporal particulate patterns, compare clustering methods and assess meteorological associations at OpenAQ site 2848864.

## Data workflow
Original downloads live in `data/raw/` by provider. See [sources](docs/data_sources.md). The paper in `paper/conference.txt` is an earlier synthetic draft.

1. Notebook 01 checks the raw inventory and explores each provider separately.
2. Notebook 02 uses `src/data/` to clean each source, join weather to station hours in UTC and verify a temporary CSV before replacing `data/processed/hourly_station_weather.csv`.
3. Notebook 03 reads the verified table with `load_hourly()`. Use `local_time` for Nepal calendar summaries.
4. Notebook 04 will save selected model inputs to `data/features/`.

Raw and processed data are Git-ignored. The tests require the local raw snapshot. Run Notebook 02 to regenerate the processed file.

## VS Code
Open this folder with Python and Jupyter extensions. Run in PowerShell

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m src.pipeline
    .\.venv\Scripts\python.exe -m pytest

Select .venv as notebook kernel. Open notebooks in numerical order. The pipeline checks original bytes only.
Keep source utilities in src, settings in config, tests in tests, methodology in docs, later fitted models in models and future figures and tables in reports.
