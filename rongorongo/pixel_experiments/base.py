import numpy as np, csv,sqlite3
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent
p=D.parent/'atlas'/'local'/'pixels'
db=sqlite3.connect('file:'+str(p.parent/'atlas.sqlite')+'?mode=ro',uri=True)
r=list(csv.DictReader(open(p/'index.csv')))
ids={v['id']:i for i,v in enumerate(r)}
m=np.memmap(p/'alpha.u8','u1','r',shape=(len(r),192,192))
x=np.load(p/'features.npy',mmap_mode='r')
box=np.array([[float(v[k]) for k in ('left','top','right','bottom')] for v in r])
def render(ix,zoom=1):
 l,t=np.floor(box[ix,:2].min(0)-3); b,h=np.ceil(box[ix,2:].max(0)+3)
 y,u=np.indices((round((h-t)*zoom),round((b-l)*zoom)))
 masks=[]
 for i in ix:
  cx,cy=box[i].reshape(2,2).mean(0);s=float(r[i]['scale'])
  a=np.floor(96+(u/zoom+l-cx)*s).astype(int);c=np.floor(96+(y/zoom+t-cy)*s).astype(int)
  masks.append(m[i,c.clip(0,191),a.clip(0,191)])
 return np.array(masks),(l,t)
if __name__=='__main__':
 for ed in ['barthel','fischer']:
  a,off=render([ids[f'{ed}/Gv06/{i:04}'] for i in range(1,25)])
  print(off);Image.fromarray(255-a.max(0)).save(D/'private'/f'{ed}.png')
 im=Image.open(D/'private/G.jpg').rotate(180)
 im.crop((0,160,1200,340)).save(D/'private/crop.png')
 print(db.execute("select count(*) from marks").fetchone())
