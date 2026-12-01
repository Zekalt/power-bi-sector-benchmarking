# Data dictionary

Each source row is one institution and year. The raw wide submission has 24 fields, plus institution code, year, status, and source.

| Field | Meaning | Unit |
|---|---|---|
| UGHeadcount, PGHeadcount | Undergraduate and postgraduate student headcount | people |
| UGEFTSL, PGEFTSL | Undergraduate and postgraduate equivalent full-time student load | EFTSL |
| UGAttritionPct, PGAttritionPct | Attrition rate by study level | percent |
| UGProgressionPct, PGProgressionPct | Progression rate by study level | percent |
| UGFailPct, UGPassPct, UGCreditPct, UGDistinctionPct, UGHDPct | Undergraduate grade shares | percent |
| PGFailPct, PGPassPct, PGCreditPct, PGDistinctionPct, PGHDPct | Postgraduate grade shares | percent |
| AcademicStaffFTE | Academic staff full-time equivalent | FTE |
| PermanentFTE, CasualFTE | Permanent and casual staff FTE | FTE |
| TotalStaffHeadcount | Total staff headcount | people |

Derived metrics are staff to student ratio (total EFTSL / academic FTE), UG headcount per EFTSL, and permanent FTE share (permanent FTE / academic FTE). The long fact table includes metric code/name, value, unit, direction, ranking and league flags.
