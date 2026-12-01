-- Reference only, not run. SQL Server table definitions.
CREATE TABLE dbo.stg_submission (Institution varchar(20), [Year] int, MetricCode varchar(50), MetricName varchar(100), [Value] decimal(18,4) NULL, Unit varchar(20), Direction varchar(4), InRanking bit, InLeague bit, [Status] varchar(20), [Source] varchar(20));
CREATE TABLE dbo.fact_metric (Institution varchar(20), [Year] int, MetricCode varchar(50), MetricName varchar(100), [Value] decimal(18,4) NULL, Unit varchar(20), Direction varchar(4), InRanking bit, InLeague bit, CONSTRAINT PK_fact_metric PRIMARY KEY(Institution,[Year],MetricCode));
CREATE VIEW dbo.vw_metric AS SELECT * FROM dbo.fact_metric;
CREATE VIEW dbo.vw_league AS SELECT [Year],MetricCode,AVG([Value]) GroupAvg,COUNT([Value]) InstitutionCount FROM dbo.fact_metric WHERE InLeague=1 GROUP BY [Year],MetricCode;
