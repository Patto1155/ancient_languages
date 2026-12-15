from base import *
for ed in ['barthel','fischer']:
 for condition in ['full','loss']:
  a=np.load(D/'transfer'/(ed+condition+'.npz'))
  V,G,c,q=[a[k] for k in ['visual','grammar','classes','rows']]
  y=np.array([int(r[i]['code']) for i in q])
  prior=np.array([sum(v['edition']==ed and v['item'] in 'BEGHKMNPQR' and v['status']=='numbered' and v['code']==str(k) for v in r) for k in c])
  V=V/.04;v=c[V.argmax(1)];g=c[G.argmax(1)];h=c[(V+.5*G).argmax(1)]
  print(ed,condition,'prior-only fusion, prior stripped fusion, agree n correct',sum(c[(V+.5*np.log(prior)).argmax(1)]==y),sum(c[(V+.5*(G-np.log(prior))).argmax(1)]==y),sum(v==g),sum((v==g)&(v==y)))
  for ob in 'CDT':
   keep=np.array([r[i]['item']==ob for i in q]);print(ob,keep.sum(),*[sum(keep&(y==a)) for a in [v,g,h]])
  for ix in [(v!=y)&(h==y),(v==y)&(h!=y)]:
   print([(r[q[i]]['id'],int(y[i]),int(v[i]),int(g[i]),int(h[i])) for i in np.flatnonzero(ix)[:2]])
