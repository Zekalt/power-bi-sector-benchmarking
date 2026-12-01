// DimMetric is a separate, non-loaded Enter Data lookup; its 29 rows were not present in the supplied query extract. Its columns are MetricCode, MetricName, Level, Direction, Unit, InLeague, InRanking, RankOrder, and SortOrder.
// DimInstitution is also a non-loaded lookup; this query uses ComparatorCode and expands DisplayName only.
let
  // Start from the approved submissions query.
  Source = Submissions,
  // Derive student load per staff FTE from the two study levels and staff types.
  #"Added custom" = Table.AddColumn(Source, "StaffStudentRatio", each List.Sum({[UG_EFTSL],[PG_EFTSL]}) / List.Sum({[Perm_FTE],[Casual_FTE]})),
  // Combine undergraduate distinction and high distinction shares.
  #"Added custom 1" = Table.AddColumn(#"Added custom", "UG_DHD", each [UG_Distinction] + [UG_HD]),
  // Calculate permanent FTE as a percentage of total staff FTE.
  #"Added custom 2" = Table.AddColumn(#"Added custom 1", "PermFTEShare", each [Perm_FTE] / List.Sum({[Perm_FTE],[Casual_FTE]}) * 100),
  // Remove submission metadata that is not part of the analytic fact rows.
  #"Removed columns" = Table.RemoveColumns(#"Added custom 2", {"SubmissionID", "Notes", "Source", "Status"}),
  // Keep institution and year fixed while converting measure columns to rows.
  #"Unpivoted other columns" = Table.UnpivotOtherColumns(#"Removed columns", {"ComparatorCode", "ReportingYear"}, "Attribute", "Value"),
  // Rename the unpivoted attribute as the stable metric key.
  #"Renamed columns" = Table.RenameColumns(#"Unpivoted other columns", {{"Attribute", "MetricCode"}}),
  // Store metric values as numbers for aggregation.
  #"Changed column type" = Table.TransformColumnTypes(#"Renamed columns", {{"Value", type number}}),
  // Match the institution code to the institution lookup.
  #"Merged queries" = Table.NestedJoin(#"Changed column type", {"ComparatorCode"}, DimInstitution, {"ComparatorCode"}, "DimInstitution", JoinKind.LeftOuter),
  // Bring in only the anonymised display label from the institution lookup.
  #"Expanded DimInstitution" = Table.ExpandTableColumn(#"Merged queries", "DimInstitution", {"DisplayName"}, {"DisplayName"}),
  // Drop the private comparator key after the display label has been attached.
  #"Removed columns 1" = Table.RemoveColumns(#"Expanded DimInstitution", {"ComparatorCode"}),
  // Put the main fact columns first for readability.
  #"Reordered columns" = Table.ReorderColumns(#"Removed columns 1", {"DisplayName", "ReportingYear", "MetricCode", "Value"}),
  // Match metric codes to their descriptive metadata.
  #"Merged queries 1" = Table.NestedJoin(#"Reordered columns", {"MetricCode"}, DimMetric, {"MetricCode"}, "DimMetric", JoinKind.LeftOuter),
  // Expand metric descriptors and flags into the flat Metrics table.
  #"Expanded DimMetric" = Table.ExpandTableColumn(#"Merged queries 1", "DimMetric", {"MetricName", "Level", "Direction", "Unit", "InLeague", "InRanking", "RankOrder", "SortOrder"}, {"MetricName", "Level", "Direction", "Unit", "InLeague", "InRanking", "RankOrder", "SortOrder"})
in
  #"Expanded DimMetric"
