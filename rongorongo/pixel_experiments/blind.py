from strict import *
for ed in ['barthel','fischer']:
 bank=np.array([i for i,v in enumerate(r) if v['item'] in 'FIJLOSUVWXY' and v['edition']==ed and v['status']=='numbered'])
 out=[]
 for v in csv.DictReader(open(D/(ed+'strict.csv'))):
  j=ids[v['right']];a,_=render([j-1,j],2);u=a.max(0)
  # Remove blank margins, seek a valley in right half, bias toward 2/3.
  ys,xs=np.nonzero(u);l,h=xs.min(),xs.max()+1
  cuts=np.arange(l+int((h-l)*.45),l+int((h-l)*.86))
  cut=cuts[np.argmin(u[:,cuts].sum(0)/255+abs((cuts-l)/(h-l)-.67)*10)]
  f=patch(u[:,cut:]);k=bank[(x[bank]@f).argmax()]
  out.append([r[j]['id'],r[k]['id'],r[j]['code'],r[k]['code'],int(cut)])
 with open(D/(ed+'blind.csv'),'w') as file:
  w=csv.writer(file);w.writerow(['query','hit','true','guess','cut']);w.writerows(out)
 print('valley',ed,Counter((a=='76',b=='76') for _,_,a,b,_ in out),sum(a==b for _,_,a,b,_ in out))
