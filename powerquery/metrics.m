let
    Source = Submissions,
    Selected = Table.SelectColumns(Source, {"Institution", "Year", "UGHeadcount", "PGHeadcount", "UGEFTSL", "PGEFTSL", "UGAttritionPct", "PGAttritionPct", "UGProgressionPct", "PGProgressionPct", "UGFailPct", "UGPassPct", "UGCreditPct", "UGDistinctionPct", "UGHDPct", "PGFailPct", "PGPassPct", "PGCreditPct", "PGDistinctionPct", "PGHDPct", "AcademicStaffFTE", "PermanentFTE", "CasualFTE", "TotalStaffHeadcount"}),
    Unpivoted = Table.UnpivotOtherColumns(Selected, {"Institution", "Year"}, "MetricCode", "Value"),
    Typed = Table.TransformColumnTypes(Unpivoted, {{"Year", Int64.Type}, {"Value", type number}}),
    WithName = Table.AddColumn(Typed, "MetricName", each [MetricCode], type text),
    WithUnit = Table.AddColumn(WithName, "Unit", each if Text.EndsWith([MetricCode], "Pct") then "%" else "count", type text),
    WithDirection = Table.AddColumn(WithUnit, "Direction", each if [MetricCode] = "StaffToStudentRatio" then "low" else "high", type text),
    WithRanking = Table.AddColumn(WithDirection, "InRanking", each true, type logical),
    WithLeague = Table.AddColumn(WithRanking, "InLeague", each true, type logical)
in
    WithLeague
