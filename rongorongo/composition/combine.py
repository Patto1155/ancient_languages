import json,numpy as np,csv,collections as co
from pathlib import Path
p=Path(__file__).resolve().parent.parent/'atlas'/'local'/'pixels'
edges,pairs,units=json.load(open('sequence.json'));v=json.load(open('visual.json'))
r=list(csv.DictReader(open(p/'index.csv')))
slots={t['id']:t for t in csv.DictReader(open(p/'slots.csv')) if t['item']=='I' and t['id'].startswith('ceipp')}
near={t['query']:t['neighbor_code'] for t in csv.DictReader(open(p/'neighbors.csv')) if t['rank']=='1'}
def votes(A):
 A=np.array(A);return (np.sign(A)*.5+.5).sum(0)
def summary(rows):
 a=np.array(rows);return len(a),a.sum(0),np.round(a.mean(0),3)
def macro(rows):
 d=co.defaultdict(list)
 for k,x in rows:d[k].append(x)
 return summary([np.mean(a,0) for a in d.values()])
for ed in ['barthel','fischer']:
 print(ed)
 def get(i):
  n=slots[i]['proposed_'+ed]
  if n and r[int(n)]['status']=='numbered' and r[int(n)]['code']==nextcode[i]:return r[int(n)]['id']
 nextcode={i:str(c) for i,c,*_ in units}
 F=open(ed+'-edges.csv','w');w=csv.writer(F);w.writerow('left right path1 path2 a b joined sequence close relaxed'.split())
 E=[]
 for l,i,j,a,b,t,s in edges:
  x,y=get(i),get(j)
  if not x or not y or x[:-4]!=y[:-4] or int(x[-4:])+1!=int(y[-4:]):continue
  z,q=v[y][-2:];w.writerow([i,j,x,y,a,b,t,s,z,q])
  E.append((a,b,t,[1-t,int((s>=.5)==t),int((z>0)==t),int((q>0)==t),int(((s+int(z>0)+int(q>0))>=1.5)==t)]))
 F.close()
 for name,B in [('all',E),('no76',[e for e in E if 76 not in e[:2]]),('end76',[e for e in E if e[1]==76])]:
  print(name,summary([x for a,b,t,x in B]),macro([((a,b),x) for a,b,t,x in B]))
  counts=co.defaultdict(set)
  for a,b,t,x in B:counts[a,b].add(t)
  mix=[(a,b,t,x) for a,b,t,x in B if len(counts[a,b])==2]
  print('mixed',len(set((a,b) for a,b,t,x in mix)),summary([x for a,b,t,x in mix]),macro([((a,b,t),x) for a,b,t,x in mix]))
 for c in [76,530,532,90]:
  for joined in [False,True]:
   A=[get(i) for i,k,raw,n,h in units if k==c and (n>1)==joined];B=[x for x in A if x]
   if B:print(c,joined,len(A),len(B),np.round(np.median([v[x][:4] for x in B],0),3),sum(near[x]==str(c) for x in B))
 F=open(ed+'-pairs.csv','w');w=csv.writer(F);w.writerow('line opening b c pathB pathC seq freq width height ink'.split())
 P=[];U=co.defaultdict(list)
 for l,u,b,c,B,C,s,f in pairs:
  if len(B)!=1 or len(C)!=1:continue
  x,y=get(B[0]),get(C[0])
  if not x or not y:continue
  a,d=b[0],c[0];delta=np.array(v[x][:3])-v[y][:3];w.writerow([l,u,a,d,x,y,s,f,*delta])
  for code,addr,role in [(a,x,1),(d,y,-1)]:U[code].append((addr,role))
  val=[d-a,f,s,*delta,s if s else delta[0]]
  P.append((tuple(sorted((a,d))),np.sign(val)*.5+.5))
 F.close()
 for group in [P,[z for z in P if set(z[0])&{530,532,90}],[z for z in P if not set(z[0])&{530,532,90}]]:
  print('pairs',summary([x for k,x in group]),macro(group))
 for code in [530,532,90]:print(code,co.Counter(y for x,y in U[code]))
 # within-code comparison of early vs late widths, one vote per code
 A=[]
 for code,L in U.items():
  if len(set(y for x,y in L))<2:continue
  diff=[np.subtract(v[x][:4],v[z][:4]) for x,y in L for z,t in L if y>t]
  A.append(votes(diff)/len(diff))
 print('within',summary(A))
 G=list(csv.DictReader(open(ed+'.csv')))
 for d in ['0','1']:
  for m in ['base','partial']:
   for pos in [True,False]:
    a=[t for t in G if t['damage']==d and t['method']==m and (t['code']=='2')==pos and t['code'] not in ['','0']]
    print(d,m,pos,len(a),sum(t['top']=='2' for t in a),sum(int(t['rank2'])<=10 for t in a),np.median([int(t['rank2']) for t in a]))
