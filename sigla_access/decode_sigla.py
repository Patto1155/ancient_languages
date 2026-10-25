#!/usr/bin/env python3
"""Minimal data-only OCaml Marshal decoder for the downloaded SigLA snapshot.
Official format constants checked against ocaml/ocaml runtime/caml/intext.h.
Does not execute the serialized data. Unsupported codes fail closed.
"""
import json,re,struct,sys,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
class Decoder:
 def __init__(self,b):
  assert b[:4]==bytes.fromhex('8495a6be');self.b=b;self.i=20;self.objects=[]
  self.expected=struct.unpack('>I',b[8:12])[0];assert len(b)==20+struct.unpack('>I',b[4:8])[0]
 def take(self,n):
  z=self.b[self.i:self.i+n];assert len(z)==n;self.i+=n;return z
 def uint(self,n,signed=False):return int.from_bytes(self.take(n),'big',signed=signed)
 def remember(self,v):self.objects.append(v);return v
 def block(self,tag,n):
  d={'tag':tag,'fields':[]}
  if n:self.remember(d)
  d['fields'].extend(self.value() for _ in range(n));return d
 def string(self,n):return self.remember(self.take(n).decode('utf-8'))
 def value(self):
  c=self.uint(1)
  if c>=128:return self.block(c&15,(c>>4)&7)
  if c>=64:return c&63
  if c>=32:return self.string(c&31)
  if c in [0,1,2,3]:return self.uint([1,2,4,8][c],True)
  if c in [4,5,6,20]:return self.objects[len(self.objects)-self.uint({4:1,5:2,6:4,20:8}[c])]
  if c in [8,19]:
   h=self.uint(4 if c==8 else 8);return self.block(h&255,h>>10)
  if c in [9,10,21]:return self.string(self.uint({9:1,10:4,21:8}[c]))
  if c in [11,12]:return self.remember(struct.unpack('>d' if c==11 else '<d',self.take(8))[0])
  if c in [13,14,15,7,22,23]:
   n=self.uint({13:1,14:1,15:4,7:4,22:8,23:8}[c]);fmt=('>' if c in [13,15,22] else '<')+'d'*n
   return self.remember(list(struct.unpack(fmt,self.take(n*8))))
  raise ValueError(f'Unsupported marshal code {c} at byte {self.i-1}')
 def decode(self):
  v=self.value();assert self.i==len(self.b),(self.i,len(self.b));assert len(self.objects)==self.expected,(len(self.objects),self.expected);return v

def treeitems(x):
 if x==0:return []
 f=x['fields'];assert len(f)==5
 return treeitems(f[0])+[(f[1],f[2])]+treeitems(f[3])

def load_serialized(path):
 serialized=json.loads(pathlib.Path(path).read_text())
 decoded={}
 for k,s in serialized.items():
  assert s.startswith('"') and s.endswith('"')
  pieces=s[1:-1].split(chr(92))
  assert pieces[0]=='' and all(len(x)==3 and x.isdigit() for x in pieces[1:])
  b=bytes(int(x) for x in pieces[1:])
  d=Decoder(b);decoded[k]=(d,d.decode())
 return decoded

if __name__=='__main__':
 # Keep the source string rather than expanding shared/cyclic OCaml references.
 source=pathlib.Path(__file__).resolve().parent/'snapshot_serialized.json'
 decoded=load_serialized(source)
 d,root=decoded['data'];items=dict(treeitems(root['fields'][0]))
 chosen={}
 for name in ['HT 104','HT 13','HT 119']:
  doc=items[name]['fields'][0];metadata=doc['fields'][0]['fields'];rows=[]
  for a in doc['fields'][4]['fields']:
   f=a['fields'];sign=f[1]['fields'][0]['fields'][0]['fields']
   assert sign[0] in ['A','AB'] and isinstance(sign[1],int)
   rows.append({'occurrence':f[2],'catalogue_id':sign[0]+str(sign[1])})
  chosen[name]={'support':metadata[0],'title':metadata[1],'site':metadata[2],
                'catalogue_id_sequence':rows,
                'A707_count':sum(r['catalogue_id']=='A707' for r in rows),
                'limitation':'Integer numerals are not represented in this extracted annotation list. No integer balance is validated by this list.'}
 out={'documents_in_decoded_map':len(items),
      'shared_objects_decoded':d.expected,
      'byte_and_object_counts_match_marshal_header':True,
      'source':'https://sigla.phis.me/database.js',
      'dataset_attribution':'Ester Salgarella and Simon Castellan; CC BY-NC-SA 4.0',
      'selected_record_checks':chosen,
      'scope':'Data access/schema audit; provisional field interpretation checked on three records. No phonetic or numeral-value inference.'}
 (source.parent/'schema_audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
 print(json.dumps(out,ensure_ascii=False,indent=2))
