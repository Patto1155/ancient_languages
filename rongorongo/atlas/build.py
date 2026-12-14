"""Create a local, edition-specific sign index. No inferred identity across witnesses."""
from pathlib import Path
import collections, csv, hashlib, html, json, re, sqlite3, string
import xml.etree.ElementTree as ET

from catalogue import install as install_catalogue

ROOT = Path(__file__).resolve().parent
L = ROOT/'local'
db = sqlite3.connect(L/'working.sqlite')
db.executescript("""
DROP VIEW IF EXISTS nonempty_marks;
DROP TABLE IF EXISTS candidate_marks;
DROP TABLE IF EXISTS candidates;
DROP TABLE IF EXISTS anchors;
DROP TABLE IF EXISTS sources;
DROP TABLE IF EXISTS lines;
DROP TABLE IF EXISTS marks;
DROP TABLE IF EXISTS items;
DROP TABLE IF EXISTS exemplars;
CREATE TABLE sources(id TEXT PRIMARY KEY, url TEXT, file TEXT, sha256 TEXT);
CREATE TABLE items(code TEXT PRIMARY KEY, name TEXT, photos TEXT);
CREATE TABLE lines(id TEXT PRIMARY KEY, source TEXT REFERENCES sources, edition TEXT, item TEXT, label TEXT, original TEXT);
CREATE TABLE marks(id TEXT PRIMARY KEY, line TEXT REFERENCES lines, seq INTEGER, unit INTEGER, part INTEGER,
    raw TEXT, code INTEGER, joiner TEXT, status TEXT, drawing TEXT, metadata TEXT, UNIQUE(line,seq));
CREATE TABLE exemplars(id INTEGER PRIMARY KEY, label TEXT, original TEXT);
CREATE INDEX by_code ON marks(code);
CREATE INDEX by_line ON lines(item,edition);
CREATE VIEW nonempty_marks AS SELECT * FROM marks WHERE raw<>'';
CREATE TABLE candidates(id TEXT PRIMARY KEY,name TEXT,url TEXT,citation TEXT,note TEXT);
CREATE TABLE candidate_marks(candidate TEXT REFERENCES candidates,unit INTEGER,part INTEGER,raw TEXT,
    PRIMARY KEY(candidate,unit,part));
PRAGMA foreign_keys=ON;
""")
def source(key,file,url):
    blob=file.read_bytes()
    db.execute('INSERT INTO sources VALUES (?,?,?,?)',(key,url,str(file.relative_to(ROOT.parent.parent)),hashlib.sha256(blob).hexdigest()))
    return blob

def line(edition,item,label,src,original=None):
    key=edition+'/'+label
    db.execute('INSERT INTO lines VALUES (?,?,?,?,?,?)',(key,src,edition,item,label,original))
    return key

def mark(key,seq,unit,part,raw,joiner='',drawing=None,extra=None):
    num=re.match(r'^(\d+)',raw)
    code=int(num[1]) if num else None
    state=('gap' if raw.startswith('(') else 'unknown' if code in (None,0)
           else 'divider' if code==999 and key.startswith('ceipp/I') else
           'flagged' if '?' in raw or '!' in raw else 'numbered')
    if raw=='':
        state='empty'
    if key.startswith('rongopy/') and raw in ('??200','59f4'):
        state='flagged'
        code=None
    uid=f'{key}/{seq:04}'
    db.execute('INSERT INTO marks VALUES (?,?,?,?,?,?,?,?,?,?,?)',
               (uid,key,seq,unit,part,raw,code,joiner,state,drawing,json.dumps(extra,ensure_ascii=False) if extra else None))

def transcript(edition,item,label,src,body):
    key=line(edition,item,label,src,body)
    seq=0
    clean=re.sub(r'\s','',body).removesuffix('*')
    rebuilt=''
    for u,chunk in enumerate(re.split(r'-(?!\d+\))',clean),1):
        parts=re.split(r"([.:;'])",chunk)
        for offset in range(0,len(parts),2):
            raw=parts[offset]
            sep=parts[offset-1] if offset else '-' if u>1 else ''
            seq+=1
            mark(key,seq,u,offset//2+1,raw,sep)
            rebuilt+=sep+raw
    assert rebuilt==clean

repo='https://github.com/jgregoriods/rongopy/blob/f7f6e80de273d756f68215b351c05df986e1fa70/'
snap=ROOT.parent/'snapshot'
pinned=json.loads(source('rongopy',snap/'ga_lstm/tablets/tablets.json',repo+'ga_lstm/tablets/tablets.json'))
for t,lines in pinned.items():
    for label,body in lines.items():
        transcript('rongopy',t,label,'rongopy',body)
source('parallels',snap/'horley_parallels.csv',repo+'horley_parallels.csv')
with (snap/'horley_parallels.csv').open(newline='') as f:
    rows=csv.reader(f)
    next(rows)
    db.executemany('INSERT INTO exemplars VALUES (?,?,?)',rows)

api=json.loads(source('rrtop',L/'corpus.json','https://rongorongo.top/api/v1/corpus'))
for item in api['tablets']:
    t=item['code']
    db.execute('INSERT INTO items VALUES (?,?,?)',(t,item['name_en'],json.dumps(item['photos'])))
    for row in item['lines']:
        label=t+row['side']+str(row['line']).zfill(2)
        key=line('rrtop',t,label,'rrtop',json.dumps(row,ensure_ascii=False))
        seq=0
        for x in row['occurrences']:
            for n,raw in enumerate(x['ligature_glyphs'] or [x['rendering'] or x['glyph']],1):
                seq+=1
                mark(key,seq,x['position'],n,raw or '_','.' if n>1 else '',extra=x)

for t in string.ascii_uppercase:
    fn=('mamari' if t=='C' else t.lower())+'.html'
    src='ceipp-'+t
    h=source(src,L/fn,'https://kohaumotu.org/rongorongo_org/translit/'+fn)
    text=html.unescape(re.sub('<[^>]+>',' ',h.decode('latin1')))
    matches=re.findall(r'\b([A-Z][abrv]\d{2})\s+([^*]*?\*)',text)
    assert matches and all(label.startswith(t) for label,_ in matches)
    for label,body in matches:
        transcript('ceipp',t,label,src,body)

for fn in (L/'svg.list').read_text().splitlines():
    t=fn[0]
    edition='barthel' if fn.endswith('_b.html') else 'fischer'
    src=edition+'-'+t
    xml=ET.fromstring(source(src,L/fn,'https://www.kohaumotu.org/Rongorongo/svg/'+fn))
    for svg in xml.findall('.//{*}svg'):
        paths=svg.findall('.//{*}path')
        labels=svg.findall('.//{*}text')
        assert len(paths)==len(labels)
        for i,(p,txt) in enumerate(zip(paths,labels),1):
            ident=p.attrib['id']
            m=re.fullmatch(r'glyph([A-Za-z]+\d+)-(\d+)-([bf])',ident)
            assert m and m[1][0]==t and m[3]==edition[0] and 'transform' not in p.attrib,ident
            if i==1:
                tag=m[1]
                key=line(edition,t,tag,src)
            assert tag==m[1]
            mark(key,i,int(m[2]),1,''.join(txt.itertext()).strip(),drawing=p.attrib['d'],
                 extra={'native':ident,'x':txt.get('x'),'y':txt.get('y')})

assert db.execute("SELECT count(*) FROM lines WHERE edition='ceipp'").fetchone()[0]==301
assert db.execute("SELECT count(*) FROM marks WHERE line LIKE 'ceipp/%'").fetchone()[0]==15013
assert db.execute("SELECT count(*) FROM marks WHERE line LIKE 'ceipp/%' AND status='gap'").fetchone()[0]==66
assert db.execute("SELECT count(*) FROM marks WHERE line LIKE 'rrtop/%' AND part=1").fetchone()[0]==11003
assert db.execute("PRAGMA integrity_check").fetchone()==('ok',)
# Unique five-sign windows within each object in both sources. Require
# reciprocal, non-conflicting proposals. Repeated or damaged spans may abstain.
db.execute("CREATE TABLE anchors(ceipp TEXT REFERENCES marks, target TEXT UNIQUE REFERENCES marks, edition TEXT, windows INTEGER, PRIMARY KEY(ceipp,edition))")
def windows(t,ed):
    index=collections.defaultdict(list)
    for key, in db.execute('SELECT id FROM lines WHERE item=? AND edition=?',(t,ed)):
        seq=list(db.execute("SELECT id,code,status FROM marks WHERE line=? ORDER BY seq",(key,)))
        for i in range(len(seq)-4):
            chunk=seq[i:i+5]
            if all(state=='numbered' and c!=999 for _,c,state in chunk):
                index[tuple(c for _,c,_ in chunk)].append([a for a,_,_ in chunk])
    return index

for t in string.ascii_uppercase:
    a=windows(t,'ceipp')
    for ed in ['barthel','fischer','rrtop','rongopy']:
        b=windows(t,ed)
        votes=collections.Counter()
        for k in sorted(a.keys() & b.keys()):
            if len(a[k])==len(b[k])==1:
                votes.update(zip(a[k][0],b[k][0]))
        left=collections.Counter(x for x,y in votes)
        right=collections.Counter(y for x,y in votes)
        db.executemany('INSERT INTO anchors VALUES (?,?,?,?)',[(x,y,ed,n) for (x,y),n in votes.items()
                           if left[x]==right[y]==1])
for c in json.loads((ROOT/'candidates.json').read_text()):
    db.execute('INSERT INTO candidates VALUES (?,?,?,?,?)',
               (c['id'],c['name'],c['url'],c['reference'],c['note']))
    for i,group in enumerate(c['groups'],1):
        db.executemany('INSERT INTO candidate_marks VALUES (?,?,?,?)',
                       [(c['id'],i,j,raw) for j,raw in enumerate(group,1)])
install_catalogue(db)
assert db.execute('SELECT count(*) FROM nonempty_marks').fetchone()[0]==73259
db.commit()
for row in db.execute('SELECT edition,count(distinct lines.id),count(*),count(drawing),sum(status="unknown") FROM lines JOIN marks ON line=lines.id GROUP BY edition'):
    print(row)
with (ROOT/'coverage.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['object','name','edition','lines','entries','paths','unidentified','gaps'])
    w.writerows(db.execute("""SELECT z.code,z.name,z.ed,count(distinct l.id),count(m.id),count(m.drawing),
        coalesce(sum(m.status='unknown'),0),coalesce(sum(m.status='gap'),0)
        FROM (SELECT code,name,edition AS ed FROM items CROSS JOIN (SELECT DISTINCT edition FROM lines)) z
        LEFT JOIN lines l ON l.edition=z.ed AND l.item=z.code
        LEFT JOIN marks m ON m.line=l.id GROUP BY z.code,z.ed ORDER BY z.code,z.ed"""))
(ROOT/'sources.json').write_text(json.dumps([dict(zip(('id','url','file','sha256'),r)) for r in db.execute('SELECT * FROM sources')],indent=2)+'\n')
db.close()
(L/'working.sqlite').replace(L/'atlas.sqlite')
