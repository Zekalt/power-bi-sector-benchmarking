import csv, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
rng=random.Random(426)
INST=[f"Provider {chr(65+i)}" for i in range(10)]+["Our institute"]
FIELDS=['UGHeadcount','PGHeadcount','UGEFTSL','PGEFTSL','UGAttritionPct','PGAttritionPct','UGProgressionPct','PGProgressionPct']
for level in ['UG','PG']:
 for grade in ['Fail','Pass','Credit','Distinction','HD']: FIELDS.append(f'{level}{grade}Pct')
FIELDS += ['AcademicStaffFTE','PermanentFTE','CasualFTE','TotalStaffHeadcount']
ROOT.joinpath('sample-data').mkdir(exist_ok=True)
with (ROOT/'sample-data/institutions_codes.csv').open('w',newline='') as f:
 c=csv.writer(f); c.writerow(['InstitutionCode','DisplayName']); c.writerows((f'I{i+1:02}',x) for i,x in enumerate(INST))
for year in (2023,2024,2025):
 rows=[]
 for i,name in enumerate(INST):
  ug=900+i*173+rng.randint(-70,70); pg=180+i*41+rng.randint(-25,25); uge=ug*rng.uniform(.72,.91); pge=pg*rng.uniform(.65,.88)
  grades=[]
  for _ in range(2):
   a=[rng.uniform(4,10),rng.uniform(30,42),rng.uniform(25,34),rng.uniform(12,20),rng.uniform(3,10)]; z=sum(a); grades.append([round(v/z*100,1) for v in a])
  academic=round((uge+pge)/rng.uniform(19,28),1); perm=round(academic*rng.uniform(.68,.9),1); casual=round(academic-perm,1)
  vals=[ug,pg,round(uge,1),round(pge,1),round(rng.uniform(8,18),1),round(rng.uniform(7,17),1),round(rng.uniform(72,91),1),round(rng.uniform(70,90),1),*grades[0],*grades[1],academic,perm,casual,round((ug+pg)*rng.uniform(.09,.15))]
  if i==9: vals[18]='' # missing staff ratio case
  if i==8 and year in (2024,2025): vals[8]=30 # intentionally invalid grade sum
  if i==6 and year==2023: vals[1]=''
  status='Approved' if i%4==0 else 'Submitted'
  if year==2025 and i==9: status='Approved'
  if year==2025 and i==10: status='Approved'
  if year==2025 and i==1: status='Draft'
  if year==2025 and i==8: status='Returned'
  rows.append([f'I{i+1:02}',year,*vals,status,'Template' if i%3 else 'Manual'])
 with (ROOT/f'sample-data/submissions_{year}.csv').open('w',newline='') as f:
  c=csv.writer(f); c.writerow(['InstitutionCode','Year',*FIELDS,'Status','Source']); c.writerows(rows)
 if year == 2025:
  # Keep the mid-review snapshot intact; reports use the final approved extract.
  final = [row[:] for row in rows]
  for row in final:
   row[-2] = 'Approved'
   if row[0] == 'I09': row[10] = 8.0  # corrected UG grade share; totals 100%
   if row[0] in ('I03', 'I08'):
    for index in (3, 5, 7, 9): row[index] = ''
    row[15:20] = [''] * 5
  with (ROOT/'sample-data'/'final_approved_2025.csv').open('w',newline='') as f:
   c=csv.writer(f); c.writerow(['InstitutionCode','Year',*FIELDS,'Status','Source']); c.writerows(final)
