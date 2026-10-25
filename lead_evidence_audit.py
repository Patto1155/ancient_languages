#!/usr/bin/env python3
"""Retrospective source/implementation audit; no fitting, significance or translation.

Run from any directory. Frozen upstream snapshots are never edited.
The two structural moves were selected after the exhaustive numeral audit.
The RR delimiter was selected from Horley 2007, not discovered blind.
"""
import ast
from collections import Counter
import copy
import csv
import hashlib
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'evidence_results'
OUT.mkdir(exist_ok=True)

def save(name, value):
    (OUT/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')

def numbers(text):
    return Counter(c for c in text if 0x10107 <= ord(c) <= 0x10133)

def nvalue(counts):
    return sum(int(unicodedata.numeric(c))*n for c,n in counts.items())

src = ROOT/'linear_a/corpus_snapshot.json'
data = json.loads(src.read_text())
before = []
for row in data:
    a, b = numbers(''.join(row['words'])), numbers(row['transcription'])
    if a != b:
        before.append({'id':row['name'], 'word_integer_glyph_sum':nvalue(a),
                       'continuous_integer_glyph_sum':nvalue(b),
                       'excess_in_continuous':dict(b-a), 'missing_in_continuous':dict(a-b)})
assert [r['id'] for r in before] == ['HT61','HT62+73','HT135b','HT136a']
patched = copy.deepcopy(data)
byid = {r['name']:r for r in patched}
patches = []
for donor, recipient, insert_after_first in [('HT61','HT62+73',True),('HT135b','HT136a',False)]:
    old_d = byid[donor]['transcription']
    old_r = byid[recipient]['transcription']
    keep, moved = old_d.rsplit('\n',1)
    if insert_after_first:
        first, rest = old_r.split('\n',1)
        new_r = first+'\n'+moved+'\n'+rest
    else:
        new_r = moved+'\n'+old_r
    byid[donor]['transcription'] = keep
    byid[recipient]['transcription'] = new_r
    patches.append({'donor':donor,'recipient':recipient,'moved_text':moved,
                    'moved_codepoints':['U+%04X'%ord(c) for c in moved],
                    'old_donor':old_d,'new_donor':keep,'old_recipient':old_r,
                    'new_recipient':new_r,'operation':'ownership-only move; no sign substitutions'})
after = [r['name'] for r in patched if numbers(''.join(r['words'])) != numbers(r['transcription'])]
global_old = Counter(''.join(r['transcription'].replace('\n','') for r in data))
global_new = Counter(''.join(r['transcription'].replace('\n','') for r in patched))
assert not after
assert global_old == global_new
save('linear_a_ownership_patches.json', patches)
save('linear_a_corrected_ownership.json', patched)
la = {'method':'Exact Unicode numeral inventory; no ancient account-total assumptions',
      'input_sha256':hashlib.sha256(src.read_bytes()).hexdigest(), 'records':len(data),
      'before':before,'after_mismatch_records':after,
      'global_non_newline_codepoint_inventory_conserved':global_old == global_new,
      'limitation':'Integer-glyph sums are diagnostic counts, not ancient account totals. Records include composite/duplicate representations. Physical line breaks are not restored by these ownership-only moves.',
      'unresolved_variant':{'record':'HT136a','moved_continuous':'U+10610 AB021F','words':'U+10613 AB022F','action':'preserved; no variant correction made'},
      'inspection':'GORILA I printed pp.114,116,230,232; PDF pages150,152,266,268. Photo and facsimile collated by lead.'}
save('linear_a_verification.json',la)

# Reproduce the upstream string operation directly from its inspected function AST.
u = ROOT/'rongorongo/snapshot/upstream_utils.py'
mod = ast.parse(u.read_text())
fn = next(n for n in mod.body if isinstance(n, ast.FunctionDef) and n.name == 'clean_char')
ns = {}
exec(compile(ast.Module(body=[fn],type_ignores=[]),str(u),'exec'),ns)
clean = ns['clean_char']
rrsrc = ROOT/'rongorongo/snapshot/ga_lstm/tablets/tablets.json'
rr = json.loads(rrsrc.read_text())
hits = []
before_big = Counter(); after_big = Counter()
before_uni = Counter(); after_uni = Counter()
for tab, lines in rr.items():
    for line, text in lines.items():
        seq0=[]; seq1=[]
        for idx, token in enumerate(text.split('-')):
            normalized = clean(token).split()
            revised = normalized
            # Exact source-motivated structural type, retaining all other tokens.
            if re.fullmatch(r'0*1[^.]*\.0*9[^:]*:0*5[^.]*',token):
                assert normalized == ['1','5','9'],(line,idx,token,normalized)
                revised = ['1','9','5']
                hits.append({'tablet':tab,'line':line,'zero_based_hyphen_index':idx,
                             'raw':token,'upstream_output':normalized,'source_order':revised,
                             'damaged':'?' in token or '!' in token})
            seq0 += normalized; seq1 += revised
        before_uni.update(seq0); after_uni.update(seq1)
        before_big.update(zip(seq0,seq0[1:])); after_big.update(zip(seq1,seq1[1:]))
assert before_uni == after_uni
parallel_hits=[]
for row in csv.DictReader((ROOT/'rongorongo/snapshot/horley_parallels.csv').open()):
    if any(re.fullmatch(r'0*1[^.]*\.0*9[^:]*:0*5[^.]*',t) for t in row['Sequence'].split('-')):
        parallel_hits.append(row['ID'])
delta = [{'bigram':list(k),'before':before_big[k],'after':after_big[k],
          'delta':after_big[k]-before_big[k]} for k in sorted(before_big.keys()|after_big.keys())
         if before_big[k] != after_big[k]]
rrout={'method':'Source-motivated implementation audit, retrospective, not blind',
       'upstream_commit':'f7f6e80de273d756f68215b351c05df986e1fa70',
       'input_sha256':hashlib.sha256(rrsrc.read_bytes()).hexdigest(),
       'records':len(rr),'lines':sum(map(len,rr.values())),
       'occurrences':hits,'occurrence_count':len(hits),'without_damage_mark':sum(not h['damaged'] for h in hits),
       'unigram_inventory_conserved':before_uni == after_uni,'bigram_deltas':delta,
       'matching_rows_in_upstream_parallel_csv':parallel_hits,
       'synthetic_operation_control':{'input':'001.009:005','upstream':clean('001.009:005'),
                                      'source_motivated_alternative':'1 9 5',
                                      'meaning':'Tests serialization only; no language-recovery benchmark'},
       'limits':['Horley2007 already proposed order1-9-5; this audit documents an implementation mismatch.',
                 'The sequence is a graphic delimiter; no phonetic, semantic or word-boundary value is established.',
                 'Absence in horley_parallels.csv means no demonstrated effect on its published seq2seq runs.',
                 'Retain two ordered paths until occurrence-level photographs independently verify every compact form.',
                 'All examples are source-selected; no heldout test or p-value is claimed.']}
save('rongorongo_serialization_audit.json',rrout)
print(json.dumps({'linear_a':{'records':len(data),'mismatches_before':len(before),'after':len(after)},
                  'rongorongo':{'target_occurrences':len(hits),'unmarked':rrout['without_damage_mark'],
                                'parallel_csv_hits':len(parallel_hits),'bigram_deltas':delta}},indent=2))
