"""Check the proposed Raŋitoki parallel, keeping the join and line boundaries."""
import json
import sqlite3
from pathlib import Path
db = sqlite3.connect((Path(__file__).resolve().parent/'local/atlas.sqlite').as_uri()+'?mode=ro',uri=True)
records = json.loads(Path(__file__).with_name('candidates.json').read_text())
assert sorted(r['id'] for r in records) == [r[0] for r in db.execute('SELECT id FROM candidates ORDER BY id')]
assert [r[0] for r in db.execute("SELECT raw FROM candidate_marks WHERE candidate='RANGITOKI' ORDER BY unit,part")]==['50','95h','600','46','76','700','V76','7?','200','87/88?/127?']
matches=db.execute("""
SELECT a.id,p.raw,a.raw,b.raw,n.raw FROM marks a
JOIN marks b ON b.line=a.line AND b.seq=a.seq+1
LEFT JOIN marks p ON p.line=a.line AND p.seq=a.seq-1
LEFT JOIN marks n ON n.line=a.line AND n.seq=a.seq+2
WHERE a.line LIKE 'ceipp/%' AND a.status='numbered' AND b.status='numbered'
AND a.code=46 AND b.code=76 AND b.joiner='.'
""").fetchall()
assert matches==[('ceipp/Ia01/0107','600V','046','076','089')], matches
print(matches)
