# Kathmandu Valley particulate pollution
Study temporal particulate patterns, compare clustering methods and assess meteorological associations at OpenAQ site 2848864.

## Collection only
Original downloads live in data/raw by provider. See [sources](docs/data_sources.md). The interim, processed and feature directories begin empty. Only your future notebook code should write derived datasets. The paper in paper/conference.txt is an earlier synthetic draft.

## VS Code
Open this folder with Python and Jupyter extensions. Run in PowerShell

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m src.pipeline
    .\.venv\Scripts\python.exe -m pytest

Select .venv as notebook kernel. Open notebooks in numerical order. The templates contain setup and planning notes only. Notebook 01 also verifies the inventory. The pipeline checks original bytes only.
Keep source utilities in src, settings in config, tests in tests, methodology in docs, later fitted models in models and future figures and tables in reports.
