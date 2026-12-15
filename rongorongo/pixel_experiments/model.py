from base import *
from sklearn.cluster import KMeans
from collections import Counter
def norm(a):return a/np.maximum(1e-7,np.linalg.norm(a,axis=1,keepdims=True))
def topo(a):
 return np.hstack([np.log1p(a[:,:4]),np.log1p(a[:,4:5])/2,norm(a[:,5:21]),norm(a[:,21:37]),2*norm(a[:,37:])]).astype('f')
def train(v):
 return v['item'] in 'FJLOUV WXY'.replace(' ','') or v['item']=='I' and int(v['label'][2:]) not in [3,4,5,7,8,9] or v['item']=='S' and int(v['label'][2:])<=1
def test(v):return v['item'] in 'BCDEGHKMNPQRT'
y=np.array([int(v['code']) if v['status']=='numbered' else -1 for v in r])
def trip(i):return 0<i<len(r)-1 and r[i-1]['label']==r[i+1]['label']==r[i]['label'] and min(y[i-1:i+2])>=0
def scores(yy,pred):
 ok=yy==pred
 return (len(yy),int(ok.sum()),round(ok.mean()*100,2),round(np.mean([ok[yy==c].mean() for c in np.unique(yy)])*100,2))
def loss(q):
 a=x[q].reshape(-1,24,24).copy();a[:,8:14]=0
 return norm(a.reshape(-1,576))
for ed in ('barthel','fischer'):
 bank=np.array([i for i,v in enumerate(r) if v['edition']==ed and train(v)])
 ev=np.array([i for i,v in enumerate(r) if v['edition']==ed and test(v)])
 model=KMeans(n_clusters=128,n_init=3,random_state=42).fit(x[bank])
 z=model.predict(x)
 b=bank[y[bank]>=0];q=np.array([i for i in ev if trip(i)])
 print(ed,len(bank),len(b),len(ev),len(q),len(set(y[q])),Counter(r[i]['item'] for i in b))
 c=np.unique(y[b]); print('reachable',np.isin(y[q],c).sum())
 mode=lambda a:Counter(a).most_common(1)[0][0] if len(a) else -1
 lookup=np.array([mode(y[b][z[b]==j]) for j in range(128)])
 prior=np.array([(y[b]==k).mean() for k in c])
 print('mode,clusters',scores(y[q],mode(y[b])),scores(y[q],lookup[z[q]]))
 with open(D/(ed+'.clusters.csv'),'w') as f:
  w=csv.writer(f);w.writerow(['id','cluster','mode','raw','role'])
  for i in np.r_[bank,ev]:w.writerow([r[i]['id'],z[i],lookup[z[i]],r[i]['raw'],'train' if train(r[i]) else 'test'])
 for j in np.argsort(-np.bincount(z[q],minlength=128))[:5]:
  u=q[z[q]==j];print(j,lookup[j],Counter(y[u].tolist()).most_common(4),[r[i]['id']+':'+r[i]['raw'] for i in u if y[i]!=lookup[j]][:2])
 t=np.array([i for i in b if trip(i)])
 gram=-np.log(prior)
 for d in [-1,1]:
  co=np.zeros((max(y)+1,len(c)))
  np.add.at(co,(y[t+d],np.searchsorted(c,y[t])),1)
  gram=gram+np.log(co[y[q+d]]+20*prior)
 print('grammar',scores(y[q],c[gram.argmax(1)]))
 order=np.argsort(y[b]);b=b[order];starts=np.searchsorted(y[b],c)
 for condition in ['full','loss']:
  B=topo(np.load(D/'full.npy')[b]);Q=topo(np.load(D/(condition+'.npy'))[q])
  visual=[];shape=[];blend=[];nn=[]
  for j in range(0,len(q),256):
   u=q[j:j+256];U=Q[j:j+256]
   pix=(x[u] if condition=='full' else loss(u))@x[b].T
   sk=np.exp(-np.maximum(0,(U**2).sum(1)[:,None]+(B**2).sum(1)-2*U@B.T)/8)
   shape.extend(y[b[sk.argmax(1)]])
   blend.extend(y[b[(.8*pix+.2*sk).argmax(1)]])
   nn.extend(b[pix.argmax(1)])
   visual.append(np.maximum.reduceat(pix,starts,axis=1))
  visual=np.vstack(visual);v=c[visual.argmax(1)];g=c[gram.argmax(1)]
  keep=visual.max(1)>=.75
  print(condition,'pixel,sk,blend,accepted',*[scores(y[q],a) for a in (v,shape,blend)],scores(y[q][keep],v[keep]),flush=True)
  np.savez(D/(ed+condition+'.npz'),visual=visual,grammar=gram,classes=c,rows=q)
  joint=c[(visual/.04+.5*gram).argmax(1)]
  print('joint',scores(y[q],joint),'fix/hurt',sum((joint==y[q])&(v!=y[q])),sum((joint!=y[q])&(v==y[q])))
  with open(D/(ed+condition+'.csv'),'w') as f:
   w=csv.writer(f);w.writerow(['id','truth','pixel','sk','blend','grammar','joint','accepted','nn','clusterMode'])
   for k,i in enumerate(q):w.writerow([r[i]['id'],y[i],v[k],shape[k],blend[k],g[k],joint[k],int(keep[k]),r[nn[k]]['id'],lookup[z[i]]])
