# ULD Planner

Decision support prototype for building air cargo contours (ULDs) of flowers and blueberries and placing them in the aircraft. MIT GCLOG capstone, sponsor The Elite Flower Group, Bogotá to Miami.

* **Stage one (building the contours):** version 0 of the heuristic, greedy columns (`packing/columns.py`): boxes sorted by product priority and size, stacked in columns contour by contour, with an optional core of blueberry pallets in the middle of a contour and flowers around it. The earlier heuristics were removed on 9 November 2026 to start again from this simpler design; later versions will be measured against it.
* **Stage two:** assignment of built contours to aircraft positions by mixed integer programming (after Desai et al., 2023), with a greedy fallback.
* **Validation:** independent check of every contour (inside the contour, no overlap, support, weight, center of gravity), and an exact MIP with a knapsack bound for small instances.
* **Data:** baseline of the sponsor's records, box catalog, imputation and calibration of missing box dimensions.
* **Interfaces:** HTTP API (FastAPI), command line, HTML report with a 3D view and a build sheet per contour.

## Install

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -e ".[analysis,server,dev]"
```

On macOS and Linux the interpreter is `.venv/bin/python`. The core install (no extras) is what the HTTP API needs; `analysis` adds pandas, openpyxl and matplotlib for the sponsor data pipeline and figures. The sponsor workbooks are read from `../data/` (or the folder in `ULD_PLANNER_DATA`) and the team's test scenarios from `../data_sets/sets_prueba_heuristico_v1.xlsx` (or the file in `ULD_PLANNER_SCENARIOS`). Results are written to `outputs/`, which git ignores because its tables are derived from the sponsor's records; the commands below regenerate them.

## Deploy on Vercel

The repository deploys as one FastAPI function: root `app.py` is the entrypoint (`[tool.vercel] entrypoint = "app:app"`), `vercel.json` allows 300 seconds per request, and `.vercelignore` keeps `outputs/`, `tests/` and local environments out of the upload. Set `ULD_PLANNER_CORS_ORIGINS` to the frontend's origin if a browser app on another domain calls the API. Details in the documentation, Section 12.

## Use

```bash
.venv/Scripts/python -m uld_planner baseline
```

```bash
.venv/Scripts/python -m uld_planner scenarios
```

```bash
.venv/Scripts/python -m uld_planner serve
```

```bash
.venv/Scripts/python -m pytest
```

Full documentation, including the models, the assumptions register and the results: [docs/DOCUMENTATION.md](docs/DOCUMENTATION.md).

**Important.** The 767 layout, contours, limits and balance data come from public sources, not from the weight and balance manual of the carrier that flies the sponsor's cargo; box dimensions for two thirds of the boxes and the blueberry cartons are assumptions. Every value, its status and its source are in [docs/ASSUMPTIONS.md](docs/ASSUMPTIONS.md), and every response lists the warnings that apply.
