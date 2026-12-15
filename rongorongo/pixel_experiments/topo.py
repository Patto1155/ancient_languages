from base import *
from skimage.morphology import skeletonize
from scipy.ndimage import label,convolve,binary_fill_holes,gaussian_filter
def feat(a):
 b=a.reshape(96,2,96,2).mean((1,3))>=128
 k=skeletonize(b)
 n=convolve(k.astype('i2'),np.ones((3,3),'i2'))-k
 def groups(v):return label(v,np.ones((3,3)))[1]
 ep=k&(n==1);br=k&(n>=3)
 def bins(z):return z.reshape(4,24,4,24).sum((1,3)).ravel()
 return [ep.sum(),groups(br),label(binary_fill_holes(b)^b)[1],groups(b),k.sum(),*bins(ep),*bins(br),*bins(k)]
if __name__=='__main__':
 for name in ['full','loss']:
  def gen():
   for i,a in enumerate(m):
    if name=='loss':
     if r[i]['item'] not in 'BCDEGHKMNPQRT':yield [0]*53;continue
     a=a.copy();a[64:112]=0
    yield feat(a)
  np.save(D/(name+'.npy'),np.array(list(gen())))
