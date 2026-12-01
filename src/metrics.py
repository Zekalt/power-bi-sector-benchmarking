from math import isnan

def valid_number(v): return v is not None and v!='' and not (isinstance(v,float) and isnan(v))
def validate(row):
 errors=[]
 for level in ('UG','PG'):
  vals=[row.get(level+x+'Pct') for x in ('Fail','Pass','Credit','Distinction','HD')]
  if all(valid_number(x) for x in vals) and abs(sum(float(x) for x in vals)-100)>.5: errors.append(f'{level} grade shares do not sum to 100')
 for k,v in row.items():
  if k.endswith('Pct') and valid_number(v) and not 0<=float(v)<=100: errors.append(f'{k} outside 0 to 100')
 return errors

def rank(values,direction='high'):
 present=[float(v) for v in values.values() if valid_number(v)]
 return {k:(1+sum((x>v if direction=='high' else x<v) for x in present)) if valid_number(v) else None for k,v in values.items()}
def group_average(values):
 x=[float(v) for v in values.values() if valid_number(v)]
 return sum(x)/len(x) if x else None
def pooled_ratio(numerators,denominators):
 pairs=[(float(a),float(b)) for a,b in zip(numerators,denominators) if valid_number(a) and valid_number(b) and float(b)!=0]
 return sum(a for a,b in pairs)/sum(b for a,b in pairs) if pairs else None
def league_score(rank_rows):
 return {i:sum(vals)/len(vals) for i,vals in rank_rows.items() if vals}
