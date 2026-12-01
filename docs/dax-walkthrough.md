# DAX walkthrough

This walkthrough maps each measure to its purpose and the report visual where it belongs. The visual names refer to the overview and metric rankings pages in the sample report.

| Number | Measure | Purpose | Used in |
|---|---|---|---|
| 01 | `01_Value` | Average the current metric value in its filter context. | Metric bars, cards, table values |
| 02 | `02_Group Avg` | Average the institution values equally after removing the institution filter. | Average reference lines, comparison table |
| 04 | `04_Rank` | Direction-aware institution rank; blank values do not enter the ranking. | Comparison position, metric ranking charts |
| 05 | `05_Home Value` | Value for the home institution. | Overview KPI cards, comparison table, grade chart |
| 06 | `06_Home Gap` | Home value minus group average. | Overview gap KPI, status logic |
| 07 | `07_Home Rank` | Rank for the home institution. | Overview position KPI |
| 08 | `08_N Reporting` | Number of reporting institutions with data. | Position text denominator |
| 09 | `09_League Score` | Mean rank across metrics marked for the league. | League table total row |
| 10 | `10_Bar Color` | Hex color distinguishing the home bar from other institutions. | Metric comparison bars |
| 11 | `11_Bar Title` | Selected metric name with percent unit when applicable. | Metric comparison chart title |
| 14 | `14_Home Grade` | Home institution grade value with metric-name context cleared. | Home grade distribution |
| 15 | `15_Avg Grade` | Group grade average with metric-name context cleared. | Group average grade distribution |
| 16 | `16_Position` | Direction-aware status text, with contextual measures labeled separately. | Overview comparison table |
| 17 | `17_Home Grade Title` | Title for the home grade chart. | Home grade distribution |
| 18 | `18_Avg Grade Title` | Title for the group grade chart. | Group average grade distribution |
| 19 | `19_Status Color` | Hex status color based on gap and metric direction. | Comparison status formatting |
| 20 | `20_Home Position Text` | Home rank and reporting count as compact text. | Overview KPI position |
| 21 | `21_League Cell` | Per-metric rank on detail rows and league score on the total row. | League table |
| 22 | `22_League Title` | League table title with selected reporting year. | League table title |
| 23 | `23_Page Title` | Page title with selected reporting year. | Overview and rankings page titles |
| 24 | `24_Home Row Color` | Hex fill for the home institution row. | Comparison table row formatting |
| 26 | `26_Avg Subtitle` | Average line label with formatted value. | Metric comparison chart subtitle |

## Why these choices

- **Simple vs pooled average:** the measure averages institution ratios equally. A pooled ratio combines numerators and denominators first, so larger institutions have more influence. The simple average is the report comparison; the pooled result can be supporting context.
- **Blank means no data in ranks:** `04_Rank` filters out blank institution values, and returns blank for a blank current value. This keeps unavailable observations out of the ordering instead of treating them as zero.
- **One flat fact table:** `Metrics` carries institution, metric, year, and value fields together. In this model, filters from fact columns did not clear reliably when `REMOVEFILTERS` targeted a separate dimension, so the two lookup queries are used during Power Query shaping and are not loaded into the model.

## Measure formatting note

`21_League Cell` returns a numeric rank at metric level or the numeric league score at the total level. A dynamic format string can keep both results numeric while showing the precision appropriate to each context. The supplied model extract includes the measure expression but not a separate format-string expression.
