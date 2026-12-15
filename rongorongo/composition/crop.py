exec(open('visual.py').read().split('out={}')[0])
for ed in ['barthel','fischer']:
 for seq,target in [('0008','Ia14/0111' if ed=='barthel' else 'Ia03/0154'),('0005','Hv04/0059' if ed=='barthel' else 'Aa08/0114')]:
  y,b=[X[next(i for i,t in enumerate(r) if t['id']==ed+'/'+key)].reshape(24,24) for key in ['Gv06/'+seq,target]]
  m=np.ones_like(y);m[:8]=0
  for name,mask in zip(['full','top','left','bottom','right'],[np.ones_like(y)]+[np.rot90(m,k) for k in range(4)]):
   scores=[]
   for u in [0,2,4]:
    for w in [0,2,4]:
     q=np.pad(y,2)[u:u+24,w:w+24]*mask
     if np.linalg.norm(q)>=.61:scores.append((float((q*b).sum()/np.linalg.norm(q)/max(.61,np.linalg.norm(b*mask))),2-u,2-w))
   print(ed,seq,target,name,max(scores))
