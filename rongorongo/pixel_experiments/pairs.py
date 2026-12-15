from base import *
from scipy.ndimage import distance_transform_edt,label
from collections import Counter
anchor={v['id']:(v['anchor'],v['direct']) for v in csv.DictReader(open(p/'slots.csv')) if v['direct']!=''}
ce={i:(u,j) for i,u,j in db.execute("select id,unit,joiner from marks where id like 'ceipp/%'")}
for i,v in enumerate(r):assert anchor[v['id']]==(v['ceipp'],str(i))
print('supplied 1NN',Counter((v['query'].split('/')[0],v['same_numeric_code']) for v in csv.DictReader(open(p/'neighbors.csv')) if v['rank']=='1'))
def gap(i,z):
 a,_=render([i,i+1],z);l,h=a>=128
 return round(distance_transform_edt(~l)[h].min()/z,3),label(l|h,np.ones((3,3)))[1]
def patch(a):
 y,u=np.nonzero(a);im=Image.fromarray(a[y.min():y.max()+1,u.min():u.max()+1]);s=180/max(im.size)
 im=im.resize(tuple(max(1,round(k*s)) for k in im.size),Image.Resampling.BILINEAR)
 q=Image.new('L',(192,192));q.paste(im,((192-im.width)//2,(192-im.height)//2))
 f=np.array(q).reshape(24,8,24,8).mean((1,3)).ravel();return f/np.linalg.norm(f)
for ed in ['barthel','fischer']:
 idx={v['ceipp']:i for i,v in enumerate(r) if v['edition']==ed and v['ceipp']}
 for line,n in [('Bv12',18),('Gr02',30),('Kr03',12),('Hv12',48),('Ra05',13),('Ev06',16),('Ia01',139),('Ia04',128),('Ia14',81)]:
  i=idx[f'ceipp/{line}/{n:04}']; assert idx[f'ceipp/{line}/{n+1:04}']==i+1
  print(r[i]['id'],r[i+1]['id'],ce[r[i+1]['ceipp']][1],gap(i,2),gap(i,4))
  if line.startswith('I'):continue
  a,_=render([i,i+1],3);u=a.max(0);rem=np.where(a[0]>=128,0,u)
  bank=np.array([k for k,v in enumerate(r) if v['item'] not in 'BEGHKMNPQR' and v['label'] not in ['Aa01','Aa02'] and v['edition']==ed and v['status']=='numbered'])
  out=[]
  for img in [u,rem]:
   sim=x[bank]@patch(img)
   for c in [None,'400','600']:
    ii=np.array([k for k,j in enumerate(bank) if c==None or r[j]['code']==c]);j=ii[sim[ii].argmax()];v=r[bank[j]]
    out.append((v['id'],v['raw'],round(float(sim[j]),3)))
  print(out)
 with open(D/(ed+'76.csv'),'w') as f:
  w=csv.writer(f);w.writerow(['left','right','edge','gap','components'])
  stats=Counter()
  for key,j in idx.items():
   if r[j]['code']!='76':continue
   prev=key[:-4]+f'{int(key[-4:])-1:04}'
   if idx.get(prev)!=j-1 or r[j-1]['label']!=r[j]['label']:continue
   g,k=gap(j-1,2);edge=ce[key][1]
   w.writerow([r[j-1]['id'],r[j]['id'],edge,g,k]);stats[edge,g<=1]+=1
  print(stats)
