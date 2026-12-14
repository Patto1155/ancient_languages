"""Build a self-contained local viewer with lazy decompression by object."""
from pathlib import Path
import sqlite3,json,base64,gzip
from catalogue import render as render_catalogue
root=Path(__file__).resolve().parent
db=sqlite3.connect(root/'local/atlas.sqlite')
def js(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def pack(data):
    return base64.b64encode(gzip.compress(js(data).encode(),compresslevel=5,mtime=0)).decode()
items=dict(db.execute('select code,name from items order by code'))
urls=dict(db.execute('select id,url from sources'))
lines={key:[t,e,label,urls[src],[]] for key,t,e,label,src in db.execute('select id,item,edition,label,source from lines order by id')}
ids={}
paths={t:{} for t in items}
for key,line,seq,u,p,raw,code,joiner,state,drawing,meta in db.execute('select * from marks order by line,seq'):
    record=[raw,code,joiner,state,u,p,{},None]
    if drawing:
        record[7]=json.loads(meta)['native']
        paths[lines[line][0]][key]=drawing
    lines[line][4].append(record)
    ids[key]=record
for a,b,ed,n in db.execute('select * from anchors'):
    ids[a][6][ed]=b
    ids[b][6]['ceipp']=a
out=root/'local/Atlas.html'
template=(root/'viewer.html').read_text()
out.write_text(template.replace('/*PAYLOAD*/','const candidates='+js(json.loads((root/'candidates.json').read_text()))+',names='+js(items)+',data='+js(pack(lines))+',paths='+js({k:pack(v) for k,v in paths.items()})))
render_catalogue(db, root/'local/Catalogue.html')
print(len(ids),'entries;',out.stat().st_size,'bytes')

import csv
with (root/'staff-lines.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['ceipp_line','source_line','matched_components'])
    w.writerows(db.execute("""SELECT c.line,t.line,count(*) FROM anchors a
        JOIN marks c ON c.id=a.ceipp JOIN marks t ON t.id=a.target
        WHERE c.line LIKE 'ceipp/I%' GROUP BY c.line,t.line ORDER BY c.line,t.line"""))
with (root/'local/review.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['address','source_label','status','unit','component'])
    w.writerows(db.execute("""SELECT id,raw,status,unit,part FROM marks
        WHERE line LIKE 'ceipp/%' AND id NOT IN
        (SELECT ceipp FROM anchors WHERE edition IN ('barthel','fischer')) ORDER BY id"""))
