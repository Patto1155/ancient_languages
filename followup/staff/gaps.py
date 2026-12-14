"""Measure blank columns in three manually identified published tracing windows."""
from pathlib import Path
import sys, hashlib
from PIL import Image
for segment,left,right,digest in [
    ('0108',114,150,'9beec60cf2155a2fcc587ef176d5ecc9a86de1fc5a3e593604eaa7c5342f5f05'),
    ('0407',382,420,'872ee463066df79c3a4b14818285e10133f2f8b276ea0c9a3209ef1b1af131b4'),
    ('1405',270,313,'d21363d99e953ac535d496bc97afcd9593b777e12fbfe8131a6a0449e36810cf')]:
    path=Path(sys.argv[1])/('i'+segment+'.gif')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    im=Image.open(path).convert('L')
    ink={(x,y) for x in range(left,right) for y in range(10,71) if im.getpixel((x,y))<=128}
    blank=[x for x in range(left,right) if all((x,y) not in ink for y in range(10,71))]
    start,end=min(x for x,y in ink),max(x for x,y in ink)
    todo=[p for p in ink if p[0]==start]
    seen=set(todo)
    while todo:
        x,y=todo.pop()
        for a in range(x-1,x+2):
            for b in range(y-1,y+2):
                if (a,b) in ink and (a,b) not in seen:
                    todo.append((a,b))
                    seen.add((a,b))
    print(segment,blank,'connected',any(x==end for x,y in seen))
