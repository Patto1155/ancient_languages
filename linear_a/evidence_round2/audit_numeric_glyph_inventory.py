#!/usr/bin/env python3
import json,unicodedata
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent
corpus=json.loads((P.parent/'corpus_snapshot.json').read_text());bad=[]
for d in corpus:
    a=Counter(c for t in d.get('words',[]) for c in t if 0x10107<=ord(c)<=0x10133)
    b=Counter(c for c in d.get('transcription','') if 0x10107<=ord(c)<=0x10133)
    if a!=b:
        bad.append({'id':d['name'],'only_in_words':dict(a-b),'only_in_continuous_transcription':dict(b-a),'words_numeric_sum':sum(int(unicodedata.numeric(c))*n for c,n in a.items()),'continuous_numeric_sum':sum(int(unicodedata.numeric(c))*n for c,n in b.items()),'words':d.get('words',[]),'continuous_transcription':d.get('transcription',''),'facsimile_paths':d.get('facsimileImages',[]),'edition_page':d.get('imageRightsURL')})
out={'records':len(corpus),'mismatch_records':len(bad),'audit':bad};(P/'numeric_glyph_inventory_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps({'records':len(corpus),'mismatch_records':len(bad),'mismatches':[{k:v for k,v in r.items() if k not in ['words','continuous_transcription']} for r in bad]},ensure_ascii=False,indent=2))
