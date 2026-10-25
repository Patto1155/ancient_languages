#!/usr/bin/env python3
import json,hashlib,re,unicodedata
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent
src=P.parent/'corpus_snapshot.json';corpus=json.loads(src.read_text());checked=[];bad=[];unaligned=[]
for d in corpus:
    ws=d.get('words',[]);ts=d.get('transliteratedWords',[])
    if len(ws)!=len(ts):unaligned.append(d['name']);continue
    for i,(w,t) in enumerate(zip(ws,ts)):
        if not re.fullmatch(r'[0-9]+',t) or not w or not all(0x10107<=ord(c)<=0x10133 for c in w):continue
        raw=sum(int(unicodedata.numeric(c)) for c in w)
        row={'id':d['name'],'site':d.get('site'),'index':i,'raw_glyphs':w,'raw_codepoints':[f'U+{ord(c):05X}' for c in w],'raw_integer':raw,'arabic_integer':int(t),'image_paths':d.get('images',[]),'facsimile_paths':d.get('facsimileImages',[]),'image_rights':d.get('imageRights'),'edition_page':d.get('imageRightsURL')}
        checked.append(row)
        if raw!=int(t):bad.append(row)
out={'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'checked_pairs':len(checked),'checked_records':len(set(r['id'] for r in checked)),'mismatches':bad,'unaligned_records_excluded':unaligned}
(P/'numeral_audit_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps(out,ensure_ascii=False,indent=2))
