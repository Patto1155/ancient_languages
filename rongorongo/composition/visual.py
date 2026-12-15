import numpy as np,csv,json
from PIL import Image,ImageFilter
from pathlib import Path
p=Path(__file__).resolve().parent.parent/'atlas'/'local'/'pixels'
r=list(csv.DictReader(open(p/'index.csv')))
a=np.memmap(p/'alpha.u8','u1','r',shape=(len(r),192,192))
X=np.load(p/'features.npy',mmap_mode='r')
def box(i):return np.array([float(r[i][k]) for k in ('left','top','right','bottom')])
def contact(i,j):
 b,c=box(i),box(j)
 lo=np.minimum(b[:2],c[:2]); hi=np.maximum(b[2:],c[2:])
 if max(np.maximum(b[:2],c[:2])-np.minimum(b[2:],c[2:]))>3:return 0,0
 def draw(k,q):
  s=float(r[k]['scale'])
  off=(lo-(q[:2]+q[2:])/2)*s+96
  im=Image.fromarray(a[k]).transform(tuple(np.ceil((hi-lo)*4).astype(int)),Image.Transform.AFFINE,(s/4,0,off[0],0,s/4,off[1]),Image.Resampling.BILINEAR)
  return im.point(lambda x:255 if x>=128 else 0)
 u,v=draw(i,b),draw(j,c)
 return [int(np.sum((np.asarray(u.filter(ImageFilter.MaxFilter(n)))>0)&(np.asarray(v)>0))) for n in (3,9)]
out={}
for i,t in enumerate(r):
 if t['item']!='I':continue
 b=box(i);w,h=b[2:]-b[:2];ink=float(t['ink'])/255/float(t['scale'])**2
 touch=contact(i-1,i) if t['seq']!='1' else (0,0)
 out[t['id']]=[w,h,ink,ink/w/h,*touch]
json.dump(out,open('visual.json','w'))
# visual order vote wider first. contact vote >=1 pixel within radius 0.25. 
# damage: best cosine over intact or one edge missing 1/3, shifts +/-2 grid pixels
for ed in ['barthel','fischer']:
 pool=np.array([i for i,t in enumerate(r) if t['edition']==ed and t['status']=='numbered' and t['item'] not in 'GK' and t['label'] not in ['Aa01','Aa02']])
 bank=X[pool];codes=np.array([int(r[i]['code']) for i in pool])
 qs=[i for i,t in enumerate(r) if t['edition']==ed and t['item']=='G' and (t['status']=='numbered' and t['code']=='2' or t['label']=='Gv06' and int(t['seq']) in range(3,13))]
 # matched non2 controls, one per distinct code
 rng=np.random.default_rng(123)
 seen=set()
 for i in rng.permutation(len(r)):
  t=r[i]
  if t['edition']==ed and t['item']=='G' and t['status']=='numbered' and t['code']!='2' and t['code'] not in seen:
   seen.add(t['code']);qs.append(i)
   if len(seen)==60:break
 qs=list(dict.fromkeys(qs));Q=X[qs].reshape(-1,24,24)
 m=np.ones((24,24),np.float32);m[:8]=0
 masks=[np.ones_like(m)]+[np.rot90(m,k) for k in range(4)]
 with open(ed+'.csv','w') as f:
  w=csv.writer(f);w.writerow(['id','code','damage','method','nearest','top','rank2','best2','sim2','sim'])
  for d in [0,1]:
   Y=Q.copy()
   if d:
    for k in range(len(Y)):Y[k]*=masks[1+k%4]
   base=Y.reshape(-1,576)@bank.T
   best=np.zeros_like(base)
   for mask in masks:
    bnorm=np.sqrt((bank**2)@mask.flatten())
    P=np.pad(Y,((0,0),(2,2),(2,2)))
    Z=np.concatenate([(P[:,u:u+24,v:v+24]*mask).reshape(-1,576) for u in [0,2,4] for v in [0,2,4]])
    norm=np.linalg.norm(Z,axis=1)
    Z/=np.maximum(norm[:,None],1e-7)
    Z[norm<.61]=0
    scores=(Z@bank.T).reshape(9,len(qs),-1).max(0)/np.maximum(bnorm,.61)
    best=np.maximum(best,scores)
   for method,S in [('base',base),('partial',best)]:
    for i,s in zip(qs,S):
     j=s.argmax();k=np.where(codes==2,s,-1).argmax()
     w.writerow([r[i]['id'],r[i]['code'],d,method,r[pool[j]]['id'],codes[j],1+sum(s>s[k]),r[pool[k]]['id'],s[k],s[j]])
