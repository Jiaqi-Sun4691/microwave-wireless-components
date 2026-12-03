import csv,json,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out={}
for file in sorted((root/'simulation').rglob('*_final.csv')):
 rows=list(csv.reader(file.open(encoding='utf-8-sig')))
 if not rows:continue
 headers=rows[0]
 data=[[float(v) for v in row] for row in rows[1:] if row]
 name=file.stem; is_c='Branchline' in name
 nominal=1.45 if is_c else (2.45 if '2450' in name else 1.)
 def col(key):return next(i for i,h in enumerate(headers) if key in h)
 fi=col('Freq'); si=[col('dB(S(%d,1))'%i) for i in [1,2,3]]
 pi=[col('ang_deg(S(%d,1))'%i) for i in [2,3]]
 ii=col('dB(S(4,1))' if is_c else 'dB(S(3,2))')
 def metrics(row):
  phase=(row[pi[0]]-row[pi[1]]+180)%360-180
  vals={'f_GHz':row[fi],'S11_dB':row[si[0]],'S21_dB':row[si[1]],'S31_dB':row[si[2]],'isolation_dB':row[ii],'imbalance_dB':abs(row[si[1]]-row[si[2]]),'phase_difference_deg':phase}
  margins=[-15-vals['S11_dB'],vals['S21_dB']+4,vals['S31_dB']+4,-20-vals['isolation_dB'],(1 if is_c else .2)-vals['imbalance_dB'],(3-abs(abs(phase)-90)) if is_c else (1-abs(phase))]
  if not is_c:
   vals['S22_dB']=row[col('dB(S(2,2))')];margins.append(-15-vals['S22_dB'])
  return vals,min(margins)
 evaluated=[metrics(r) for r in data]
 segments=[];first=None
 for i,(vals,m) in enumerate(evaluated):
  if m>0 and first is None:first=i
  if first is not None and (m<=0 or i==len(evaluated)-1):
   last=i-1 if m<=0 else i
   low=evaluated[first][0]['f_GHz'];high=evaluated[last][0]['f_GHz']
   if first>0:
    f0=evaluated[first-1][0]['f_GHz'];m0=evaluated[first-1][1];m1=evaluated[first][1]
    low=f0+(low-f0)*(-m0)/(m1-m0)
   if last+1<len(evaluated):
    f1=evaluated[last+1][0]['f_GHz'];m0=evaluated[last][1];m1=evaluated[last+1][1]
    high=high+(f1-high)*m0/(m0-m1)
   segments.append({'lower_GHz':low,'upper_GHz':high,'bandwidth_MHz':(high-low)*1000,'contains_nominal':low<=nominal<=high})
   first=None
 idx=min(range(len(data)),key=lambda i:abs(data[i][fi]-nominal))
 out[name]={'nominal_GHz':nominal,'at_nearest_sample':evaluated[idx][0],'all_criteria_at_sample':evaluated[idx][1]>0,'simultaneous_pass_bands':segments,'note':'Simulation only; verify matching convergence record. Band edges estimated from samples; an edge at sweep limit is truncated. No measured data.'}
expected=json.loads((root/'docs/simulation_acceptance.json').read_text(encoding='utf-8'))
assert set(out)==set(expected), 'Missing or extra final simulation CSV'
for name,m in out.items():
 assert m['all_criteria_at_sample'],name
 bands=[b for b in m['simultaneous_pass_bands'] if b['contains_nominal']]
 assert bands and bands[0]['bandwidth_MHz']>30,name
 for key,value in m['at_nearest_sample'].items():
  assert abs(value-expected[name]['at_nearest_sample'][key])<1e-9,(name,key)
 original=next(b for b in expected[name]['simultaneous_pass_bands'] if b['contains_nominal'])
 assert abs(bands[0]['bandwidth_MHz']-original['bandwidth_MHz'])<1e-7,name
 print(name+': PASS, simultaneous bandwidth %.3f MHz'%bands[0]['bandwidth_MHz'])
import hashlib
checksums=json.loads((root/'docs/SHA256SUMS.json').read_text(encoding='utf-8'))
for relative,expected_hash in checksums.items():
 assert hashlib.sha256((root/relative).read_bytes()).hexdigest()==expected_hash,relative
print('All published SHA-256 values match.')
