"""Compare a pinned external catalogue with both frozen inputs by source IDs."""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'sigla_access'))
from decode_sigla import load_serialized, treeitems

parser = argparse.ArgumentParser()
parser.add_argument('corpus', type=Path, help='Navarre-AI/linear-a linear_a/data/corpus.json')
args = parser.parse_args()
raw = args.corpus.read_bytes()
if hashlib.sha256(raw).hexdigest() != '30d12780949c29d0993af66d578a6d9b7e14cd526a2da9f98ed70eb797b1d820':
    parser.error('External snapshot differs from the pinned edition')
external = json.loads(raw)
explorer = {name for row in json.loads((HERE.parent / 'corpus_snapshot.json').read_text())
            for name in [row['name'], *row['names']]}
decoded = load_serialized(ROOT / 'sigla_access/snapshot_serialized.json')
sigla = dict(treeitems(decoded['data'][1]['fields'][0]))
with (HERE / 'records.tsv').open('w') as output:
    writer = csv.writer(output, delimiter='\t', lineterminator='\n')
    writer.writerow(['external_id','explorer_id','sigla_id','explorer_id_hit','sigla_id_hit',
                     'has_words','has_glyphs','has_sign_annotations','has_rila_metadata'])
    for key, row in sorted(external.items()):
        eid, sid = row.get('lineara_id',''), row.get('sigla_id','')
        writer.writerow([key,eid,sid,int(eid in explorer),int(sid in sigla),
                         *[int(bool(row.get(k))) for k in ('words','unicode_text','signs','rila')]])
with (HERE / 'review_signs.tsv').open('w') as output:
    writer = csv.writer(output, delimiter='\t', lineterminator='\n')
    writer.writerow(['external_id','sigla_id','parent_as_catalogued','n','catalogue_type','certain'])
    for key, row in sorted(external.items()):
        if row.get('lineara_id') in explorer or row.get('sigla_id') not in sigla:
            continue
        for sign in row.get('signs', []):
            writer.writerow([key,row['sigla_id'],row.get('parent_object'),sign['n'],
                             sign.get('type'),sign['certain']])
