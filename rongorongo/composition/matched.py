import csv,json,numpy as np,collections as co
v=json.load(open('visual.json'))
for ed in ['barthel','fischer']:
 E=list(csv.DictReader(open(ed+'-edges.csv')))
 R=[e for e in E if e['b']=='76']
 def dif(e,f):
  return np.array(v[e['path2']][:4])/np.array(v[f['path2']][:4])
 def test(groups):
  A=[]
  for g in groups.values():
   vals=[dif(e,f) for e in g for f in g if e['joined']>f['joined']]
   if vals:A.append(np.median(vals,0))
  if A:print(len(A),np.round(np.median(A,0),3),(np.array(A)<1).sum(0))
 print(ed)
 for key in [('a',),('right',),('a','right')]:
  groups=co.defaultdict(list)
  for e in R:groups[tuple(e[k][:10] if k=='right' else e[k] for k in key)].append(e)
  test(groups)
 for e in R:
  if e['left'] in ['ceipp/Ia01/0139','ceipp/Ia04/0128','ceipp/Ia14/0081']: print(e)
 for a in ['530','532','90','76']:
  print(a,co.Counter((e['joined'],int(e['close'])>0) for e in E if e['b']==a))
