import numpy as np,csv,json,collections as co
rng=np.random.default_rng(313)
v=json.load(open('visual.json'))
for ed in ['barthel','fischer']:
 P=list(csv.DictReader(open(ed+'-pairs.csv')))
 codes=np.array([int(e[k]) for e in P for k in ('b','c')]);ink=np.array([v[e[k]][2] for e in P for k in ('pathB','pathC')])
 keys=[np.flatnonzero(codes==c) for c in set(codes)]
 A=np.tile(ink,(10001,1))
 for k in keys:
  A[1:,k]=rng.permuted(A[1:,k],axis=1)
 S=A[:,::2]>A[:,1::2]
 T=np.isin(codes.reshape(-1,2),[530,532,90]).any(1)
 for mask in [np.ones(len(P),bool),T,~T]:
  x=S[:,mask].sum(1);print(ed,len(x),mask.sum(),x[0],x[1:].mean(),np.percentile(x[1:],[2.5,97.5]),(x[1:]>=x[0]).mean())
 for e in csv.DictReader(open(ed+'-edges.csv')):
  if e['path2'].split('/')[1]=='Ia02' and e['path2'][-4:] in ['0021','0128','0041','0109']:print(e)
print('singleton eligible',sum(len(p[2])==len(p[3])==1 for p in json.load(open('sequence.json'))[1]))
