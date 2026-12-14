"""Measure additional exposures without using their reported coordinates as centers."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from astropy.time import Time
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from scipy.signal import fftconvolve

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from centroids.measure import load
from orbit.fit import fit, geometry, predict

base = json.loads((HERE.parent / 'orbit/summary.json').read_text())
controls = np.array([(i,j) for i in range(-120,121,12) for j in range(-120,121,12)
                     if abs(j) >= 18 or abs(i) >= 84])


def measure(image, xy, sigma, drift):
    x,y = xy
    b,a = np.mgrid[-10:11,-10:11]
    offsets = np.linspace(-.45,.45,10)[:,None] * drift

    def profile(u,v):
        d = np.stack([u,v],-1)[...,None,:] - offsets
        g = np.exp(-np.sum(d*d,axis=-1)/(2*sigma**2)).mean(-1)
        return g/g.sum()

    g = profile(a,b)
    kernel = g - g.mean()
    kernel /= (g*kernel).sum()
    clean = np.isfinite(image)
    # Estimate a local pedestal even with missing pixels in the outer square.
    def blur(m,k):
        return fftconvolve(m,k,mode='same')
    m = clean.astype(float)
    f = np.nan_to_num(image)
    window = np.ones_like(g)
    count = np.maximum(1,blur(m,window))
    amp = blur(f,kernel) - blur(f,window)/count*blur(m,kernel)
    amp[(blur(m,g)<.98)|(count<300)] = np.nan
    points = xy + np.vstack([[0,0],controls])
    samples = map_coordinates(amp,points.T[::-1],order=1,cval=np.nan)
    null = samples[1:]
    z = (samples-np.nanmedian(null))/(1.4826*np.nanmedian(abs(null-np.nanmedian(null))))
    if not np.isfinite(z[0]):
        return None
    data = image[b+round(y),a+round(x)]
    ok = np.isfinite(data)

    def residual(q):
        p = profile(a+round(x)-x-q[0], b+round(y)-y-q[1])
        return (data-q[2]*p-q[3])[ok]

    q = least_squares(residual,[0,0,1,0],bounds=([-4,-4,0,-10],[4,4,20,10]),
                      loss='soft_l1',f_scale=np.nanstd(data)).x
    return q,z


def frames(day):
    group = load(sys.argv[1],day)
    t = Time([r[0] for r in group])
    obs,_,_ = geometry(t,np.zeros(len(t)),np.zeros(len(t)))
    vec = predict(np.array(base['state']),t.tdb.mjd-base['epoch_mjd_tdb'],obs,True)
    sky = np.rad2deg(np.c_[np.arctan2(vec[:,1],vec[:,0])%(2*np.pi),np.arcsin(vec[:,2])])
    xy = group[0][2].all_world2pix(sky,0)
    rate = np.polyfit((t.mjd-t.mjd[0])*86400,xy,1)[0]
    for i,(time,v,w,img,sig,exp) in enumerate(group):
        assert np.linalg.norm(w.all_world2pix([sky[i]],0)[0]-xy[i])<.001
        refs = [r[3] for r in group if abs((r[0]-time).sec)>1200]
        sub = img-np.nanmedian(refs,axis=0)
        for label,im in [('raw',img),('difference',sub)]:
            result = measure(im,xy[i],sig,rate*exp)
            if result is None:
                continue
            q,z = result
            pos = w.all_pix2world([xy[i]+q[:2]],0)[0]
            yield [v,time.isot,label,*pos,round(np.linalg.norm(pos-sky[i])*3600,4),
                   round(z[0],2),sum(z[1:]>=z[0]),sum(np.isfinite(z[1:])),round(q[2],3)]


with (HERE/'spots.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['visit','utc','image','ra','dec','miss_arcsec','score','as_high','controls','flux'])
    for day in ['18','25']:
        out.writerows(frames(day))
