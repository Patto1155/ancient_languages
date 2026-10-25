#!/usr/bin/env python3
"""Descriptive transcription audit, not a second confirmatory test."""
import collections, csv, hashlib, json, pathlib
import experiment as e
HERE=pathlib.Path(__file__).resolve().parent
out={'warning':'Counting labels in this incomplete derivative corpus is not counting visible lunar crescents in a current critical edition. In particular the Horley map merges 40/41/42/43, which would erase orientation distinctions relevant to the calendar hypothesis.', 'lines':[], 'whole_corpus':[]}
with (HERE/'normalized_lines.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['encoding','strict_damage','tablet','line','tokens_question_mark_is_boundary'])
 for enc in ['barthel_molecules','barthel_numeric_components','horley']:
  for strict in [True,False]:
   lines=e.corpus(enc,strict)
   count=collections.Counter(t[0] for _,_,ts in lines for t in ts if t[0] is not None)
   out['whole_corpus'].append({'encoding':enc,'strict_damage':strict,'tokens':sum(count.values()),'inventory':len(count),'200':count['200']})
   for tab,line,ts in lines:
    w.writerow([enc,strict,tab,line,' '.join(t[0] or '?' for t in ts)])
    if line in {'Ca6','Ca7','Ca8','Ca9'}:
     c=collections.Counter(t[0] for t in ts)
     out['lines'].append({'encoding':enc,'strict_damage':strict,'line':line,'literal40':c['40'],'literal41':c['41']})
(HERE/'audit.json').write_text(json.dumps(out,indent=2))
files=[]
for p in sorted((HERE/'snapshot').rglob('*')):
 if p.is_file(): files.append({'path':str(p.relative_to(HERE)), 'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
manifest={'source_repository':'https://github.com/jgregoriods/rongopy','commit':'f7f6e80de273d756f68215b351c05df986e1fa70','retrieved':'2026-10-24','artifacts':list(e.raw),'lines':sum(map(len,e.raw.values())), 'license':'Upstream repository GPL-3.0; upstream LICENSE retained. This is not an independently licensed corpus edition. Rights and exact critical-edition provenance of underlying transcriptions are not independently resolved. No scans/reproductions redistributed.','provenance':'tablets.json is supplied by Jonas Gregorio de Souza; README describes Barthel catalogue source and revisions. Treat as derivative computational snapshot, not complete critical edition. horley_parallels.csv provides exemplars, not a table aligning every parallel variant.','files':files}
(HERE/'provenance.json').write_text(json.dumps(manifest,indent=2))
