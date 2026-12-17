import json
import sqlite3
import unittest
from collections import Counter
from transfer import ATLAS_DB, LANG_DIR, GRAPHEME_MAP, predict, runs
import phrase_grammar as phrase
import morpheme_structure as morph
import corpus_genres as genres
from geometry import tables, probabilities
from joined import sample


class ResearchTests(unittest.TestCase):
    def test_contiguity(self):
        mapping = {e['code']:e['graphemes'] for e in json.loads(GRAPHEME_MAP.read_text())['tier1']}
        expected = Counter()
        for item,_,run in runs():
            self.assertEqual(run[-1][2]-run[0][2]+1,len(run))
            expected[item,tuple(g for c,_,_ in run for g in mapping.get(c,[f'b{c}']))]+=1
        self.assertEqual(expected,Counter((x['item'],tuple(x['t1'])) for x in phrase.load_corpus()[0]))
        self.assertEqual(expected,Counter((t,tuple(r)) for t,r in morph.load_rongorongo_tier1()[0]))
        self.assertEqual(expected,Counter((t,tuple(r)) for t,lines in genres.load_corpus()[0].items()
                                          for line in lines for r in line['runs']))

    def test_independent_sql(self):
        with sqlite3.connect(f'file:{ATLAS_DB}?mode=ro',uri=True) as db:
            rows = db.execute("""SELECT a.code,b.code,count(*) FROM marks a
              JOIN marks b ON a.line=b.line AND a.seq+1=b.seq JOIN lines l ON l.id=a.line
              WHERE l.edition='ceipp' AND l.item!='I' AND a.status='numbered'
              AND b.status='numbered' AND b.joiner='.' AND a.code IN (4,73)
              AND b.code IN (6,64) GROUP BY 1,2 ORDER BY 1,2 DESC""")
            self.assertEqual([n for _,_,n in rows],tables()['total'])
        self.assertEqual(probabilities(1,0,0,1),[.5,.5])
        self.assertEqual(len(sample()),96)

    def test_3d_counterexamples(self):
        d = json.loads((LANG_DIR.parent/'rapanui/local/tablets_echancree.json').read_text())['D']
        self.assertIn('-73.64-',d['Da4'])
        self.assertIn('-4.6-',d['Db3'])

    def test_novel_filter_and_conditionals(self):
        def row(t,s):
            return t,'line',[(x,k,k) for k,x in enumerate(s)]
        data = [row('A',[1,2,3]),row('C',[1,2,3]),row('D',[1,2,4])]
        result = predict(data,{'A'})
        self.assertEqual(result['n'],{'C':0,'D':1})
        self.assertGreater(result['left']['mean'],0)
        self.assertEqual(result['right']['mean'],0)

    def test_two_implementations_of_frame_filter(self):
        from order_null import blocks,count
        from ablation import variants
        data = list(variants())
        for name,n in zip(('tier','raw'),count(list(blocks()))):
            lines = [dict(item=t,t1=v[name]) for t,v,_ in data]
            self.assertEqual(len(phrase.filter_eligible(phrase.extract_frames(lines,'ABXC'))),n)

    def test_tracing_inventory(self):
        import csv
        with sqlite3.connect(f'file:{ATLAS_DB}?mode=ro',uri=True) as db:
            marks = {i:(s,str(k) if k is not None else '',raw)
                     for i,s,k,raw in db.execute('select id,status,code,raw from marks where drawing is not null')}
        with (ATLAS_DB.parent/'pixels/index.csv').open() as f:
            self.assertEqual(marks,{r['id']:(r['status'],r['code'],r['raw']) for r in csv.DictReader(f)})

    def test_boundary_oracle(self):
        import boundaries as b
        ref,tests = b.load_splits()
        result = b.experiment(tests['kieviet_held_chapters'],b.profiles(ref)[1],b.stages()['word_cipher'],11)
        self.assertEqual(result['oracle'],result['single'])
        self.assertEqual(result['oracle']['token_f1'],1)
