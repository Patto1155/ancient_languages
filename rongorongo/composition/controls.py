import csv
from pathlib import Path
R={t['id']:t for t in csv.DictReader(open(Path(__file__).resolve().parent.parent/'atlas'/'local'/'pixels'/'index.csv'))}
for ed in ['barthel','fischer']:
 A=list(csv.DictReader(open(ed+'.csv')))
 for d in ['0','1']:
  for m in ['base','partial']:
   X=[t for t in A if t['damage']==d and t['method']==m and R[t['id']]['status']=='numbered' and R[t['id']]['label']!='Gv06']
   for pos in [True,False]:
    Z=[t for t in X if (t['code']=='2')==pos]
    print(ed,d,m,pos,len(Z),sum(t['top']=='2' for t in Z),sum(int(t['rank2'])<=10 for t in Z),max([int(t['rank2']) for t in Z] or [0]))
