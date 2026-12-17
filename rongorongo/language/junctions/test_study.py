import json
import unittest
from math import isclose
from crops import HERE, ORDERS, WINDOWS
import study
import recurrence
import hand
import shapes


class Evidence(unittest.TestCase):
    def test_readers(self):
        for order in ORDERS:
            self.assertEqual(sorted(order),list(range(len(WINDOWS))))
        rows=study.visual()
        self.assertEqual(rows[0]['readers'],['OFJ','OFJ'])
        self.assertEqual(rows[2]['agreement'],'B?S')
        self.assertEqual(sum(r['resolved'] for r in rows if not r['repeat']),2)

    def test_barrier(self):
        example={'A':[(1,(59,)),(2,None),(3,(4,6)),(4,(132,))],
                 'B':[(1,(59,)),(2,(4,64)),(3,(132,))]}
        self.assertFalse(study.parallels(example,set(),1)['hits'])
        self.assertEqual(len(list(hand.edges(example,'unit'))),2)

    def test_null(self):
        # Either one of two positions can get the sole target.
        example={'A':[(1,(6,)),(2,(30,)),(3,(4,))]}
        r=hand.test(example,{6},'unit')
        self.assertTrue(isclose(r['p'],.5))
        self.assertEqual(r['cells'],[1,0,0,1])

    def test_masking(self):
        data={'A':[(1,(1,)),(2,(4,6)),(3,(2,))],
              'B':[(1,(1,)),(2,(451,)),(3,(2,))]}
        hits=study.parallels(data,{'A','B'},1)['hits']
        self.assertEqual(len(hits),1)
        self.assertEqual(hits[0]['other'][2],(451,))

    def test_alternate_editions(self):
        a=shapes.audit('barthel')
        self.assertIn([['Hr05',19,64],['Pr04',86,6],[12,11]],a['changes'])
        self.assertEqual(shapes.audit('ceipp')['pairs']['[6, 64]'],1)
        for e,d in recurrence.result()['editions'].items():
            self.assertEqual(len(d['formula']),6,e)
            self.assertTrue(any(k==(59,4,132,56) for k,_,_ in d['switches']),e)

    def test_outputs(self):
        for name,fn in [('results',study.study),('hand',hand.run),('recurrence',recurrence.result)]:
            self.assertEqual(json.loads((HERE/f'{name}.json').read_text()),json.loads(json.dumps(fn())))
        data=json.loads((HERE/'shapes.json').read_text())
        for edition,checks in data['shape'].items():
            for height,expected in checks.items():
                actual=shapes.classify(edition,int(height),study.load()[1])
                self.assertEqual(actual['controls'],expected['controls'])
                for addr,row in expected['focal'].items():
                    self.assertEqual(actual['focal'][addr]['pred'],row['pred'])
                    for x,y in zip(actual['focal'][addr]['cosine'],row['cosine']):
                        self.assertAlmostEqual(x,y)
