from base import *
for ed in ['barthel','fischer']:
 rows=list(csv.DictReader(open(D/'transfer'/(ed+'.clusters.csv'))))
 b=np.array([ids[v['id']] for v in rows if v['role']=='train' and r[ids[v['id']]]['status']=='numbered'])
 q=np.load(D/'transfer'/(ed+'full.npz'))['rows']
 y=np.array([v['code'] for v in r])
 for name in ['full','loss']:
  def get(n,ix):
   a=np.load(D/(n+'.npy'))[ix].astype('f')
   def norm(u):return u/np.maximum(1e-7,np.linalg.norm(u,axis=1,keepdims=True))
   return np.hstack([np.log1p(a[:,:4]),np.log1p(a[:,4:5])/2,norm(a[:,5:21]),norm(a[:,21:37]),2*norm(a[:,37:])])
  Q=get(name,q);B=get('full',b)
  z=x[q].copy()
  if name=='loss':z[:,192:336]=0;z/=np.linalg.norm(z,axis=1,keepdims=True)
  P=z@x[b].T
  for ix in [slice(0,4),slice(37,None),slice(None)]:
   u=Q[:,ix];v=B[:,ix]
   S=np.exp(-np.maximum(0,(u**2).sum(1)[:,None]+(v**2).sum(1)-2*u@v.T)/8)
   print(ed,name,ix,sum(y[b[(.8*P+.2*S).argmax(1)]]==y[q]))
for ed in ['barthel','fischer']:
 for j in [5,8]:
  i=ids[f'{ed}/Gv06/{j:04}'];print(ed,j,np.load(D/'full.npy')[i,:5])
