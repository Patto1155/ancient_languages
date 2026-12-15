import sqlite3,collections as co,json
from pathlib import Path
db=sqlite3.connect(f"file:{Path(__file__).resolve().parent.parent/'atlas'/'local'/'atlas.sqlite'}?mode=ro",uri=True)
lines={}
for l,u,i,c,j,t,raw in db.execute("select label,unit,marks.id,code,joiner,status,raw from lines join marks on lines.id=marks.line where edition='ceipp' and item='I' order by label,seq"):
 lines.setdefault(l,{}).setdefault(u,[]).append((i,c,j,t,raw))
edges=[];pairs=[];units=[]
for l,U in lines.items():
 z=[];prev=None
 for u,A in U.items():
  x=tuple(a[1] for a in A)
  if any(a[3]!='numbered' or a[2]==':' for a in A) or 76 in x[:-1]:x=()
  z.append(x)
  if not x:prev=None;continue
  for k,(i,c,j,t,raw) in enumerate(A):
   if prev:edges.append([l,prev[0],i,prev[1],c,int(k>0)])
   prev=i,c
   units.append([i,c,raw,len(A),k])
 for k in range(len(z)-3):
  a,b,c,e=z[k:k+4]
  if a and e and a[-1]==e[-1]==76 and b and c and 76 not in b+c and b!=c:
   pairs.append([l,k+1,b,c,[v[0] for v in U[k+2]],[v[0] for v in U[k+3]]])
for p in pairs:
 l,u,b,c=p[:4];h=co.Counter();freq=co.Counter()
 for ll,uu,x,y,*rest in pairs:
  if ll!=l and {x,y}!={b,c}:h[x]+=1;h[y]-=1
 for ll,U in lines.items():
  if ll!=l:freq.update(tuple(v[1] for v in a) for a in U.values() if all(v[3]=='numbered' and v[2]!=':' for v in a))
 p.extend([h[b]-h[c],freq[b]-freq[c]])
for p in edges:
 l,_,_,a,b=p[:5];cnt=[1,2,1,2]
 for ll,_,_,x,y,t,*rest in edges:
  if ll==l or {x,y}=={a,b}:continue
  if a==x:cnt[0]+=t;cnt[1]+=1
  if b==y:cnt[2]+=t;cnt[3]+=1
 p.append((cnt[0]/cnt[1]+cnt[2]/cnt[3])/2)
print(len(edges),len(pairs))
json.dump([edges,pairs,units],open('sequence.json','w'))
