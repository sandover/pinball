"""How often does the March 22 field mimic an extra sighting?"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'photometry'))
from crossnight import images

frames,target = images(sys.argv[1])
pred = json.loads((HERE.parent/'orbit/summary.json').read_text())['march22']
xy = target['wcs'].all_world2pix([[pred['predicted_ra_deg'],pred['predicted_dec_deg']]],0)[0]
refs = np.array([d for v,d,h in frames[:-1]])
im = frames[-1][1]
b,a = np.mgrid[-8:9,-8:9]
# Subaru moves the image of the object by about 2.5 pixels in 200 s.
u = np.linspace(-.45,.45,10)[:,None,None]
k = np.exp(-((a-2.54*u)**2+(b-.87*u)**2)/(2*1.34**2)).mean(0)
k /= k.sum()
k -= k.mean()
grid = np.array([(i,j) for i in range(-168,169,8) for j in range(-168,169,8)
                 if np.hypot(i,j)>16])
centers = xy + np.vstack([[0,0],grid])
disk = np.array([(i,j) for i in range(-3,4) for j in range(-3,4) if i*i+j*j<=9])
uv = np.moveaxis(centers[:,None,:]+disk,-1,0)[::-1]
good = np.isfinite(im)&np.all(np.isfinite(refs),axis=0)
valid = fftconvolve(good.astype(float),np.ones_like(k),mode='same')>k.size-.5
use = (map_coordinates(valid.astype(float),uv,order=1)>.999).all(axis=1)
assert use[0]
print('controls',sum(use)-1)
with (HERE/'fifth.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['image','dx','dy','score','as_high','negative_as_high','controls'])
    for name,data in [('original',im),('mean',im-refs.mean(0)),('median',im-np.median(refs,axis=0))]+[(v,im-d) for v,d,h in frames[:-1]]:
        response = fftconvolve(np.nan_to_num(data),k,mode='same')
        vals = map_coordinates(response,uv,order=1)[use]
        med = np.median(vals[1:])
        z = (vals-med)/(1.4826*np.median(abs(vals[1:]-med)))
        peak = z[0].max()
        out.writerow([name,*disk[z[0].argmax()],round(peak,3),sum(z[1:].max(1)>=peak),
                      sum(z[1:].min(1)<=-peak),len(z)-1])
