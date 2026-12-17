"""Suppress the two measured halftone screen axes and their first cross-products."""
import numpy as np
from scipy.ndimage import gaussian_filter


def descreen(gray, width=.014):
    x=np.asarray(gray,dtype=float)
    u,v=np.meshgrid(np.fft.fftfreq(x.shape[1]),np.fft.fftfreq(x.shape[0]))
    response=np.ones_like(u)
    for a,b in [(.218,.208),(.208,-.215),(.426,-.007),(.010,.423)]:
        for sign in (-1,1):
            d2=(u-sign*a)**2+(v-sign*b)**2
            response *= 1-np.exp(-d2/(2*width**2))
    return np.fft.ifft2(np.fft.fft2(x)*response).real


def local_contrast(gray):
    residual=gray-gaussian_filter(gray,8)
    return residual/np.sqrt(gaussian_filter(residual**2,8)+4)
