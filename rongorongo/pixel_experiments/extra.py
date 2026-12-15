from pairs import *
rng=np.random.default_rng(42)
for ed in ['barthel','fischer']:
 idx={v['ceipp']:i for i,v in enumerate(r) if v['edition']==ed and v['ceipp']}
 train=np.array([k for k,v in enumerate(r) if v['item'] in 'FIJLOSUV WXY'.replace(' ','') and v['edition']==ed and v['status']=='numbered'])
 a,b=[np.array([i for i in train if r[i]['code']==c]) for c in ('400','600')]
 print('balanced',ed,len(a),len(b))
 subs=np.stack([rng.choice(b,len(a),replace=False) for _ in range(1000)])
 for line,n in [('Bv12',18),('Gr02',30),('Kr03',12),('Hv12',48),('Ra05',13),('Ev06',16)]:
  i=idx[f'ceipp/{line}/{n:04}']
  im,_=render([i,i+1],3);f=patch(np.where(im[0]>=128,0,im.max(0)))
  s=x@f;print(line,(s[subs].max(1)>s[a].max()).mean())
 # Non-Staff residual retrieval against all numbered training examples with a matched negative for each dot 76 if available
 pos=[];neg=[]
 for key,j in idx.items():
  if r[j]['item'] not in 'BCDEGHKMNPQRT' or ce[key][1]!='.' or j-1!=idx.get(key[:-4]+f'{int(key[-4:])-1:04}') or r[j]['label']!=r[j-1]['label']:continue
  (pos if r[j]['code']=='76' else neg).append(j)
 chosen=[];rng.shuffle(pos)
 for j in pos:
  opts=[i for i in neg if r[i]['item']==r[j]['item']]
  if not opts:continue
  k=min(opts,key=lambda i:(r[i-1]['code']!=r[j-1]['code'],abs(i-j)))
  neg.remove(k);chosen.extend([j,k])
 obs=[]
 for j in chosen:
  a,_=render([j-1,j],2)
  obs.append([patch(a.max(0)),patch(np.where(a[0]>=128,0,a.max(0))),x[j]])
 pred=train[(np.array(obs)@x[train].T).argmax(2)]
 print('residual',ed,len(pos),len(chosen),sum(r[i-1]['code']==r[j-1]['code'] for i,j in zip(chosen[::2],chosen[1::2])))
 with open(D/(ed+'residual.csv'),'w') as file:
  w=csv.writer(file);w.writerow(['right','raw','union','residual','direct'])
  for i,row in zip(chosen,pred):w.writerow([r[i]['id'],r[i]['raw'],*[r[k]['id'] for k in row]])
 for col in pred.T:
  yes=np.array([r[j]['code']=='76' for j in col]);print(yes[::2].sum(),yes[1::2].sum(),sum(r[j]['code']==r[k]['code'] for j,k in zip(chosen,col)))
