from base import *
import hashlib
f=D/'private/G.jpg'
assert hashlib.sha256(f.read_bytes()).hexdigest()=='2be0ef448e2ea8295932cfbc75ae0183e24310a983e32abb30b58c025f158e74'
# Manually estimated bounding envelopes on rotated crop, y-origin 485. Entire signs withheld.
marks={2:(116,9,169,86),3:(168,20,218,96),4:(213,22,273,97),5:(273,20,305,96),7:(340,25,390,102),9:(459,29,526,110),11:(556,33,615,122),12:(619,36,679,123),15:(777,35,831,119),16:(834,39,886,115),17:(882,24,936,112),19:(962,29,1021,112),20:(1029,26,1076,102)}
test=[3,5,7,12,16,19]
for ed in ['barthel','fischer']:
 def points(b):
  l,t,h,j=b
  return [[(l+h)/2,t,1],[(l+h)/2,j,1]]
 def native(i):return box[ids[f'{ed}/Gv06/{i:04}']]
 X,Y=[np.array([points(fn(i)) for i in marks]) for fn in (native,marks.get)]
 Y=Y[:,:,:2]+[0,485]; sel=np.isin(list(marks),test)
 a=X[~sel].reshape(-1,3); b=Y[~sel].reshape(-1,2)
 u,_,vt=np.linalg.svd((a[:,:2]-a[:,:2].mean(0)).T@(b-b.mean(0)));R=u@vt;R*=_.sum()/((a[:,:2]-a[:,:2].mean(0))**2).sum();sim=np.vstack((R,b.mean(0)-a[:,:2].mean(0)@R))
 for name,A in [('translate',np.vstack((np.eye(2),(b-a[:,:2]).mean(0)))),('similarity',sim),('affine',np.linalg.lstsq(a,b,rcond=None)[0])]:
  err=np.linalg.norm(X[sel]@A-Y[sel],axis=2)
  print(ed,name, np.sqrt((err**2).mean()),np.median(err),err.max(),err.round(1).tolist())
 print(A)
 l,t,h,j=native(8);v=np.array([[l,t,1],[l,j,1],[h,t,1],[h,j,1]])@A
 print(v.min(0),v.max(0),[1983,823]-v.max(0),[1983,823]-v.min(0))
