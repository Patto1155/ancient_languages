"""Read one direct observation and retrieve numbered cross-object comparisons."""
import sys
from compare import a, rows, out, np, Image

key = sys.argv[1]
i = {r['id']:j for j,r in enumerate(rows)}[key]
r = rows[i]
x = np.load(out/'features.npy', mmap_mode='r')
scores = x @ x[i]
pool = [j for j,t in enumerate(rows) if t['status']=='numbered'
        and t['edition']==r['edition'] and t['item']!=r['item']]
pool.sort(key=lambda j:-scores[j])
print(key,r['raw'],r['status'],'— visual comparisons only')
Image.fromarray(a[i]).save(out/(key.replace('/','-')+'.png'))
for rank,j in enumerate(pool,1):
    if rank<=5 or (len(sys.argv)>2 and rows[j]['code']==str(int(sys.argv[2]))):
        print(rank,rows[j]['id'],rows[j]['raw'],round(float(scores[j]),4))
        if rank>5:
            break
