import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from metrics import rank,group_average,pooled_ratio,league_score,validate

def test_ranks_direction_and_blanks():
 assert rank({'a':4,'b':2,'c':None},'low')=={'a':2,'b':1,'c':None}
 assert rank({'a':4,'b':2},'high')=={'a':1,'b':2}
def test_blank_average(): assert group_average({'a':4,'b':None,'c':2})==3
def test_pooled_differs_from_simple():
 vals=[10,20]; simple=sum(vals)/2; pooled=300/30
 assert simple==15 and pooled==10
 assert pooled_ratio([100,200],[10,20])==10
def test_league_score(): assert league_score({'a':[1,3],'b':[2]})=={'a':2,'b':2}
def test_grade_validation():
 row={f'UG{x}Pct':v for x,v in zip(('Fail','Pass','Credit','Distinction','HD'),(30,20,20,20,10))}
 row.update({f'PG{x}Pct':v for x,v in zip(('Fail','Pass','Credit','Distinction','HD'),(10,20,30,20,20))})
 assert not validate(row); row['UGFailPct']=50; assert validate(row)
