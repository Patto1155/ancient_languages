import sqlite3
import unittest
from context import study
from transfer import ATLAS_DB


class Construction(unittest.TestCase):
    def test_direct(self):
        with sqlite3.connect(f"file:{ATLAS_DB}?mode=ro", uri=True) as db:
            rows = db.execute("""select label,m.seq,m.code,n.code,o.code,p.code,q.code
   from lines l join marks m on m.line=l.id
   join marks n on n.line=m.line and n.seq=m.seq+1
   join marks o on o.line=m.line and o.seq=m.seq+2
   join marks p on p.line=m.line and p.seq=m.seq+3
   join marks q on q.line=m.line and q.seq=m.seq+4
   where l.edition='ceipp' and item!='I' and m.status='numbered'
   and n.status='numbered' and o.status='numbered' and p.status='numbered'
   and q.status='numbered' and p.code not in (0,999)
   and ((m.code=4 and n.code=522 and o.code=700 and q.code=59)
   or (m.code=59 and o.code=700 and p.code=522 and q.code=4)) order by label""").fetchall()
        self.assertEqual(
            [(r[0], r[1], r[5]) for r in rows],
            sorted((x["line"], x["seq"], x["slot"][0]) for x in study()["observed"]),
        )
        self.assertEqual(len(rows), 6)
        self.assertTrue(all(r[2] == 4 for r in rows))
