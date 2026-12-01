import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import warehouse

def test_bad_row_rejected_and_repeat_build_no_duplicates():
 c=warehouse.build(); assert c.execute('select count(*) from rejected_rows').fetchone()[0]>=1
 n=c.execute('select count(*) from fact_metric').fetchone()[0]
 warehouse.load(c); assert c.execute('select count(*) from fact_metric').fetchone()[0]==n

def test_missing_staff_is_null():
 c=warehouse.build(); x=c.execute("select Value from fact_metric where Institution='I10' and Year=2025 and MetricCode='StaffToStudentRatio'").fetchone()[0]
 assert x is None
