import csv,sqlite3,json
from pathlib import Path
from metrics import validate
ROOT=Path(__file__).resolve().parents[1]; SCHEMA=ROOT/'sql/schema_sqlite.sql'
FIELDS=['UGHeadcount','PGHeadcount','UGEFTSL','PGEFTSL','UGAttritionPct','PGAttritionPct','UGProgressionPct','PGProgressionPct']+[f'{l}{g}Pct' for l in ('UG','PG') for g in ('Fail','Pass','Credit','Distinction','HD')]+['AcademicStaffFTE','PermanentFTE','CasualFTE','TotalStaffHeadcount']
def metadata(code):
 if code.endswith('Pct'): return '%','high',True,True
 if code in ('UGHeadcount','PGHeadcount','UGEFTSL','PGEFTSL','AcademicStaffFTE','PermanentFTE','CasualFTE','TotalStaffHeadcount'): return 'count','high',True,False
 return 'ratio','low',True,True
def connect(path=':memory:'):
 c=sqlite3.connect(path); c.executescript(SCHEMA.read_text()); return c
def load(conn,folder=ROOT/'sample-data'):
 folder=Path(folder)
 files=[f for f in sorted(folder.glob('submissions_*.csv')) if f.name!='submissions_2025.csv']
 final=folder/'final_approved_2025.csv'
 if final.exists(): files.append(final)
 for file in files:
  rows=list(csv.DictReader(file.open(encoding='utf-8-sig'))); cur=conn.execute('INSERT INTO load_log(FileName,RowsRead,RowsLoaded,RowsRejected) VALUES(?,?,0,0)',(file.name,len(rows))); lid=cur.lastrowid; loaded=rejected=0
  for row in rows:
   conn.execute('INSERT INTO stg_submission VALUES(?,?,?,?)',(lid,row['InstitutionCode'],int(row['Year']),json.dumps(row,sort_keys=True)))
   errs=validate(row)
   if errs: conn.execute('INSERT INTO rejected_rows VALUES(?,?,?,?)',(lid,row['InstitutionCode'],row['Year'],'; '.join(errs))); rejected+=1; continue
   if row.get('Status')!='Approved': continue
   institution=row['InstitutionCode']
   def push(code,value,unit,direction,rank,league):
    if value=='': value=None
    conn.execute('INSERT OR REPLACE INTO fact_metric VALUES(?,?,?,?,?,?,?,?,?)',(institution,int(row['Year']),code,code,value,unit,direction,int(rank),int(league)))
   vals={k:row.get(k,'') for k in FIELDS}
   for code,value in vals.items():
    unit,direction,rank,league=metadata(code); push(code,value,unit,direction,rank,league)
   for key,value in [('StaffToStudentRatio',float(vals['UGEFTSL'] or 0)+float(vals['PGEFTSL'] or 0)),('UGHeadcountPerEFTSL',None),('PermanentFteShare',None)]:
    if key=='StaffToStudentRatio':
     staff=vals['AcademicStaffFTE']; value=value/float(staff) if staff not in ('',None) and float(staff)>0 else None
    elif key=='UGHeadcountPerEFTSL': value=float(vals['UGHeadcount'])/float(vals['UGEFTSL']) if vals['UGHeadcount'] and vals['UGEFTSL'] else None
    else: value=float(vals['PermanentFTE'])/float(vals['AcademicStaffFTE']) if vals['PermanentFTE'] and vals['AcademicStaffFTE'] else None
    push(key,value,'ratio','low' if key=='StaffToStudentRatio' else 'high',True,True)
   loaded+=len(FIELDS)+3
  conn.execute('UPDATE load_log SET RowsLoaded=?,RowsRejected=? WHERE LoadId=?',(loaded,rejected,lid)); conn.commit()
 return conn
def build(): return load(connect())
if __name__=='__main__':
 c=build(); print('metrics',c.execute('select count(*) from vw_metric').fetchone()[0],'rejected',c.execute('select count(*) from rejected_rows').fetchone()[0])
