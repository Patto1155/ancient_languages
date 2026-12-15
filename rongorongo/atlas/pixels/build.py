"""Build local pixel observations from the frozen atlas."""
import csv, hashlib, json, sqlite3, subprocess
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
db = here.parent / 'local/atlas.sqlite'
out = db.parent / 'pixels'
out.mkdir(exist_ok=True)
con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
con.row_factory = sqlite3.Row
rows = list(con.execute("""SELECT m.id, l.item, l.edition, l.label, m.seq, m.unit,
 m.part,m.raw,m.code,m.joiner,m.status,m.metadata,a.ceipp,a.windows
 FROM marks m JOIN lines l ON l.id=m.line LEFT JOIN anchors a ON a.target=m.id
 WHERE drawing IS NOT NULL ORDER BY m.id"""))
n = len(rows)
assert n == 31270
with (out/'alpha.u8').open('wb') as raw, (out/'geometry.jsonl').open('w') as geo:
    with subprocess.Popen(['node',here/'render.cjs'],stdin=subprocess.PIPE, stdout=raw,
                          stderr=geo,text=True) as proc:
        for (path,) in con.execute('SELECT drawing FROM marks WHERE drawing IS NOT NULL ORDER BY id'):
            print(json.dumps(path),file=proc.stdin)
    assert proc.returncode == 0
pixels = np.memmap(out/'alpha.u8','u1','r',shape=(n,192,192))
assert pixels.size == (out/'alpha.u8').stat().st_size
with (out/'index.csv').open('w') as f, (out/'geometry.jsonl').open() as geo:
    writer = csv.writer(f)
    writer.writerow(['row',*rows[0].keys(),'left','top','right','bottom','scale','stroke','ink','sha256'])
    for i,(row,line) in enumerate(zip(rows,geo,strict=True)):
        a = pixels[i]
        assert a.any() and not (a[0].any() or a[-1].any() or a[:,0].any() or a[:,-1].any()),row['id']
        writer.writerow([i,*row,*json.loads(line),int(a.sum()),hashlib.sha256(a).hexdigest()])
with (out/'slots.csv').open('w') as f:
    cursor = con.execute("""WITH raster AS
    (SELECT id,row_number() OVER(ORDER BY id)-1 AS idx FROM marks WHERE drawing IS NOT NULL),
    links AS (SELECT ceipp, max(case when edition='barthel' then idx end) b,
    max(case when edition='fischer' then idx end) f FROM anchors JOIN raster ON id=target GROUP BY ceipp)
    SELECT m.id,l.item,m.raw,m.status,r.idx AS direct,coalesce(a.ceipp,c.ceipp) AS anchor,
    c.b AS proposed_barthel,c.f AS proposed_fischer FROM marks m JOIN lines l ON m.line=l.id
    LEFT JOIN raster r ON r.id=m.id LEFT JOIN anchors a ON a.target=m.id
    LEFT JOIN links c ON c.ceipp=coalesce(a.ceipp,m.id) ORDER BY m.id""")
    writer = csv.writer(f)
    writer.writerow([d[0] for d in cursor.description])
    writer.writerows(cursor)
(out/'source.sha256').write_text(hashlib.file_digest(db.open('rb'),'sha256').hexdigest()+'\n')
