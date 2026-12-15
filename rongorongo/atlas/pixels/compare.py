"""Build cross-object neighbours and a passage sheet for visual inspection."""
import csv, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).resolve().parents[1]/'local/pixels'
rows = list(csv.DictReader((out/'index.csv').open()))
a = np.memmap(out/'alpha.u8','u1','r',shape=(len(rows),192,192))

def sheet(line, start, count):
    im = Image.new('RGB',(120+count*112,390),'#faf8f2')
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype('DejaVuSans.ttf',15)
    def label(x,y,s):
        draw.text((x,y),s,font=font,fill='#203437')
    label(16,12,f'{line}   /   source positions, independently scaled   ·   Spaelti tracings')
    for j,edition in enumerate(['barthel','fischer']):
        y = 50+155*j
        label(16,y+42,edition.title())
        for r in rows:
            k = int(r['seq'])-start
            if r['id'].split('/')[1]!=line or r['edition']!=edition or not 0<=k<count:
                continue
            x = 110+112*k
            if r['status']!='numbered':
                draw.rectangle((x,y,x+107,y+139),fill='#ffdfbd')
            mask = Image.fromarray(a[int(r['row'])]).resize((108,108),Image.Resampling.LANCZOS)
            im.paste('#162d30',(x,y,x+108,y+108),mask)
            label(x+6,y+112,f"{k+start:02}   {r['raw']}")
    label(16,362,'Orange indicates uncertainty. Matching positions alone do not establish correspondence.')
    im.save(out/f'{line}-{start}.png')

def compare():
    x = np.empty((len(rows),576),np.float32)
    for i in range(0,len(rows),256):
        x[i:i+256] = a[i:i+256].reshape(-1,24,8,24,8).mean((2,4)).reshape(-1,576)
    x /= np.linalg.norm(x,axis=1,keepdims=True)
    np.save(out/'features.npy',x)
    obj = np.array([r['item'] for r in rows])
    with (out/'neighbors.csv').open('w') as f:
        w = csv.writer(f)
        w.writerow(['query','rank','neighbor','cosine','neighbor_code','same_numeric_code'])
        for ed in ['barthel','fischer']:
            pool = np.array([i for i,r in enumerate(rows) if r['edition']==ed and r['status']=='numbered'])
            bank = x[pool]
            hits = total = 0
            for i in range(0,len(pool),256):
                q = pool[i:i+256]
                sim = x[q] @ bank.T
                sim[obj[q,None]==obj[pool]] = -1
                for idx,s in zip(q,sim):
                    top = np.argpartition(-s,4)[:5]
                    for rank,k in enumerate(sorted(top,key=lambda k:(-s[k],pool[k])),1):
                        r,t = rows[idx],rows[pool[k]]
                        match = r['code']==t['code']
                        w.writerow([r['id'],rank,t['id'],round(float(s[k]),6),t['code'],int(match)])
                        if rank==1:
                            hits += match
                            total += 1
            print(ed,hits,total)
if __name__=='__main__':
    if len(sys.argv)>1:
        sheet(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
    else:
        sheet('Gv06',3,10)
        compare()
