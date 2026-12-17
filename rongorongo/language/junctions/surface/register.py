"""Full-frame P comparison. No vector data or sign templates."""
import numpy as np
from scipy.ndimage import zoom
from scipy.signal import fftconvolve
from PIL import Image


def ncc(scene, patch, mask):
    # Correlation on the unmasked subset only, centering each scene window.
    def slide(arr,kernel):
        return fftconvolve(arr,kernel[::-1,::-1],mode='valid')
    n=mask.sum()
    kernel=(patch-(patch*mask).sum()/n)*mask
    power=slide(scene**2,mask)-slide(scene,mask)**2/n
    return slide(scene,kernel)/np.sqrt(np.maximum(1e-8,power)*np.sum(kernel**2))


def locate(plate,scene,mode):
    y=454 if mode=='lower' else 440
    patch=plate[y:468,922:1100]
    mask=np.ones_like(patch)
    for x in [1004,1058]:
        w=15 if mode=='wide' else 9
        mask[:max(0,454-y),x-922-w:x-922+w+1]=0
    candidates=[]
    negative=[]
    for scale in np.linspace(1.35,1.65,7):
        z=zoom(patch,scale,order=1)
        valid=(zoom(mask,scale,order=1) > .999999).astype(float)
        scores=ncc(scene,z,valid)
        y0,x0=np.unravel_index(scores.argmin(),scores.shape)
        negative.append(dict(r=float(scores[y0,x0]),scale=round(float(scale),2),
                             start=[int(x0),int(y0)]))
        yy,xx=np.unravel_index(abs(scores).argmax(),scores.shape)
        candidates.append(dict(r=float(scores[yy,xx]),scale=round(float(scale),2),
                               start=[int(xx),int(yy)],target=[round(float(xx+82*scale),1),
                               round(float(yy+(447-y)*scale),1)]))
    best=max(candidates,key=lambda a:abs(a['r']))
    best['negative_only']=min(negative,key=lambda a:a['r'])
    return best


def read(path):
    return np.asarray(Image.open(path).convert('L'),float)
