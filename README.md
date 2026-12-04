# Power BI sector benchmarking

I built a yearly benchmarking report that compares a home institution with a synthetic group of higher education providers. No figure in this repository is real: the data is either generated or an anonymised, shifted copy, and the pipeline rebuilds the warehouse locally. The overview highlights UG progression and grade distribution. The rankings page shows the six outcome league table and nine provider comparisons.

*I built the original report in 2025-26 as a data analyst at a higher-education provider. The data is confidential. The Overview and Metric rankings images are exported from my real Power BI report after I pointed it at an anonymised copy of the submissions: institutions are coded, our own institution is shown as Our institute and every number is shifted, so no figure is real. Everything else in the repo is generated.*

## The question

How can a provider compare its annual student, grade, and staffing measures fairly with a sector group while keeping submissions anonymous?

## What I built

A seeded dataset for ten providers and Our institute across 2023 to 2025, a validated SQLite warehouse, Python measure logic, Power BI DAX and Power Query references, direct test functions, the two report pages exported from Power BI, and a data collection page drawn from the mid-review `submissions_2025.csv` snapshot. `src/render_pages.py` can also draw all three pages from the synthetic data into `output/rendered_pages/`.

## Decisions that mattered

- **Simple vs pooled:** the report averages institution ratios equally. The pooled ratio divides all EFTSL by all academic FTE and therefore weights larger providers. I show the simple average in the report and document the pooled value for a tooltip.
- **Missing data:** blank staff and PG values stay blank, and are excluded from averages and ranks. They are never converted to zero.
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

![Overview: 2025 UG progression benchmark, grade distributions, and indicator comparison](screenshots/01_overview.png)

| Metric rankings | Data collection |
|---|---|
| ![Metric rankings: six outcome league table and nine metric ranking charts](screenshots/02_metric_rankings.png) | ![Data collection: submission flow, statuses, validation checks, and rules](screenshots/03_data_collection.png) |

Overview and Metric rankings are the real report pages on anonymised data; layout, visuals and DAX are unchanged. The data collection page is drawn from the synthetic data and shows the annual intake flow, current submission statuses, validation checks, and the rules that keep identity mapping private and unapproved rows out of the report.

## Run it

Python 3.12 or later is required. Playwright is used for PNG rendering. The test functions can run directly without pytest.

```bash
python src/generate_data.py
python src/warehouse.py
python src/render_pages.py
python -c "import sys; sys.path.insert(0, 'tests'); import test_metrics, test_warehouse; [f() for m in (test_metrics, test_warehouse) for f in vars(m).values() if callable(f) and f.__name__.startswith('test_')]; print('Direct test functions passed.')"
```

## Repo layout

`sample-data/` contains synthetic annual submissions and the institution code map. `src/` contains generation, metrics, warehouse, page kit, and rendering. `sql/` contains the SQLite schema and a T-SQL reference marked not run. `dax/` contains the full measure set and calculated columns; `powerquery/` contains the source queries. `docs/` records the method, field definitions, and DAX walkthrough. `screenshots/` holds rendered pages.

## Model and DAX

I documented the full measure logic in [`dax/measures.dax`](dax/measures.dax), calculated grade fields in [`dax/calculated_columns.dax`](dax/calculated_columns.dax), and the anonymised Power Query steps in [`powerquery/`](powerquery/). The measure purposes and report visual mapping are in [`docs/dax-walkthrough.md`](docs/dax-walkthrough.md).

## Tools

Python, pandas-compatible CSV data, SQLite, pytest, Playwright, Chromium, HTML/SVG page components, Power BI DAX, and Power Query M.
