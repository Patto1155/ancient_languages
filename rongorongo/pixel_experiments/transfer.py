from base import *
(D/'transfer').mkdir(exist_ok=True)
s=(D/'model.py').read_text()
s=s[:s.index('def train')]+'''def train(v):return v['item'] in 'BEGHKMNPQR'
def test(v):
 n=int(v['label'][2:])
 return v['item']=='T' or v['item']=='C' and n not in (2,3,4,6,7,8,9,10) or v['item']=='D' and n not in (3,4,5)
'''+s[s.index('y=np.array'):]
s=s.replace("D/(ed","D/'transfer'/(ed")
exec(s)
