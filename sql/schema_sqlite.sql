PRAGMA foreign_keys=ON;
DROP VIEW IF EXISTS vw_league; DROP VIEW IF EXISTS vw_metric;
DROP TABLE IF EXISTS fact_metric; DROP TABLE IF EXISTS stg_submission; DROP TABLE IF EXISTS load_log; DROP TABLE IF EXISTS rejected_rows;
CREATE TABLE stg_submission(LoadId INTEGER, Institution TEXT, Year INTEGER, RawData TEXT);
CREATE TABLE fact_metric(Institution TEXT, Year INTEGER, MetricCode TEXT, MetricName TEXT, Value REAL, Unit TEXT, Direction TEXT, InRanking INTEGER, InLeague INTEGER, PRIMARY KEY(Institution,Year,MetricCode));
CREATE TABLE load_log(LoadId INTEGER PRIMARY KEY, FileName TEXT, RowsRead INTEGER, RowsLoaded INTEGER, RowsRejected INTEGER, LoadedAt TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE rejected_rows(LoadId INTEGER, Institution TEXT, Year INTEGER, Reason TEXT);
CREATE VIEW vw_metric AS SELECT * FROM fact_metric;
CREATE VIEW vw_league AS SELECT Year,MetricCode,AVG(Value) GroupAvg,COUNT(Value) InstitutionCount FROM fact_metric WHERE InLeague=1 GROUP BY Year,MetricCode;
