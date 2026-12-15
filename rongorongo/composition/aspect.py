import json,csv,collections as co,numpy as np
v=json.load(open('visual.json')); _,_,units=json.load(open('sequence.json'))
raw={i:r for i,c,r,n,k in units}; size={i:n for i,c,r,n,k in units}
for ed in ['barthel','fischer']:
 E=list(csv.DictReader(open(ed+'-edges.csv')))
 out=csv.writer(open(ed+'-aspect.csv','w'));out.writerow(['code','group','joined','free','ratio','joined_paths','free_paths'])
 for c in ['76','90']:
  for mode in range(4):
   G=co.defaultdict(lambda:[[],[]])
   for e in E:
    i,j=(e['right'],e['left']) if c=='76' else (e['left'],e['right'])
    if (e['b'] if c=='76' else e['a'])!=c:continue
    if size[i]!=1+int(e['joined']):continue
    keys=[(),(raw[i],),(raw[i],i[:10]),(raw[i],i[:10],raw[j])]
    G[keys[mode]][int(e['joined'])].append(e['path2' if c=='76' else 'path1'])
   A=[]
   for k,(free,joined) in G.items():
    if not free or not joined:continue
    ratios=[v[x][0]*v[y][1]/v[x][1]/v[y][0] for x in joined for y in free]
    A.append([np.median(ratios),np.mean(np.array(ratios)>1)])
    out.writerow([c,k,len(joined),len(free),A[-1][0],joined,free])
   if A:print(ed,c,mode,len(A),np.median(A,0),np.mean(A,0),sum(x[0]>1 for x in A))
