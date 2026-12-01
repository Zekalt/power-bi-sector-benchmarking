let
  // Connect to the anonymised SharePoint site endpoint.
  Source = SharePoint.Tables("https://<tenant>.sharepoint.com/sites/<benchmarking-site>", [Implementation = "2.0", ViewMode = "All"]),
  // Select the submissions list using a placeholder list identifier.
  #"Navigation 1" = Source{[Id = "<submissions-list-guid>"]}[Items],
  // Keep only model input fields needed for calculations and filtering.
  Kept = Table.SelectColumns(#"Navigation 1", {"Title","ComparatorCode","ReportingYear","UG_Headcount","UG_EFTSL","PG_Headcount","PG_EFTSL","UG_Attrition","UG_Progression","PG_Attrition","PG_Progression","Perm_Headcount","Perm_FTE","Casual_Headcount","Casual_FTE","UG_Fail","UG_Pass","UG_Credit","UG_Distinction","UG_HD","UG_AbsentFail","PG_Fail","PG_Pass","PG_Credit","PG_Distinction","PG_HD","PG_AbsentFail","Status","Source","Notes"}),
  // Give the source item title a clear submission identifier name.
  Renamed = Table.RenameColumns(Kept, {{"Title","SubmissionID"}}),
  // Keep approved submissions only.
  Approved = Table.SelectRows(Renamed, each [Status] = "Approved")
in
  Approved
