# Power BI sector benchmarking

I built a yearly benchmarking report that compares a home institution with a synthetic group of higher education providers. I generated every figure in this repository, and the pipeline rebuilds the warehouse and report pages locally.

*I built the original report in 2025-26 as a data analyst at a Sydney higher-education provider. The data is confidential, so everything here is generated.*

## The question

How can a provider compare its annual student, grade, and staffing measures fairly with a sector group while keeping submissions anonymous?

## What I built

A seeded dataset for eleven institutions across 2023 to 2025, a validated SQLite warehouse, Python measure logic, Power BI DAX and Power Query references, direct test functions, and three 1600 pixel report pages.

## Decisions that mattered

- **Simple vs pooled:** the report averages institution ratios equally. The pooled ratio divides all EFTSL by all academic FTE and therefore weights larger providers. I show the simple average in the report and document the pooled value for a tooltip.
- **Missing data:** a blank staff value stays blank, and is excluded from averages and ranks. It is never converted to zero.
- **Anonymity:** analysis uses institution codes. The report maps the ten providers to Provider A through Provider J and labels the home institution Our institute.
- **Minimum data:** group comparisons are intended for at least eight valid providers. Smaller groups should not show a benchmark.

## How the data gets in

```mermaid
flowchart LR
  A[SharePoint Submissions list] --> B[Status: Draft, Submitted, Approved]
  B --> C[Validation and rejected rows]
  C --> D[Staging wide row]
  D --> E[Unpivot to long Metrics]
  E --> F[Power BI refresh]
```

## Report pages

![Overview page](screenshots/01_overview.png)

| Rankings | Data collection |
|---|---|
| ![Rankings page](screenshots/02_metric_rankings.png) | ![Data collection page](screenshots/03_data_collection.png) |

The data collection page shows the annual intake flow, current submission statuses, validation checks, and the rules that keep identity mapping private and unapproved rows out of the report.

## Run it

Python 3.12 or later is required. Playwright is used for PNG rendering. The test functions can run directly without pytest.

```bash
python src/generate_data.py
python src/warehouse.py
python src/render_pages.py
python -c "import sys; sys.path.insert(0, 'tests'); import test_metrics, test_warehouse; [f() for m in (test_metrics, test_warehouse) for f in vars(m).values() if callable(f) and f.__name__.startswith('test_')]; print('Direct test functions passed.')"
```

## Repo layout

`sample-data/` contains synthetic annual submissions and the institution code map. `src/` contains generation, metrics, warehouse, page kit, and rendering. `sql/` contains the SQLite schema and a T-SQL reference marked not run. `dax/` and `powerquery/` hold model logic. `docs/` records the method and field definitions. `screenshots/` holds rendered pages.

## Tools

Python, pandas-compatible CSV data, SQLite, pytest, Playwright, Chromium, HTML/SVG page components, Power BI DAX, and Power Query M.
