"""Can the raw March 25 frames recover their time order?"""
import csv
import itertools
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.time import Time
from scipy.ndimage import gaussian_filter, map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from centroids.measure import load
from orbit.fit import geometry, predict

group = load(sys.argv[1], '25')
base = json.loads((HERE.parent/'orbit/summary.json').read_text())
t = Time([g[0] for g in group])
obs,_,_ = geometry(t,np.zeros(len(t)),np.zeros(len(t)))
vec = predict(np.array(base['state']),t.tdb.mjd-base['epoch_mjd_tdb'],obs,True)
sky = np.rad2deg(np.c_[np.arctan2(vec[:,1],vec[:,0])%(2*np.pi),np.arcsin(vec[:,2])])
xy = group[0][2].all_world2pix(sky,0)
assert len(group)==4
b,a = np.mgrid[-8:9,-8:9]
r = np.hypot(a,b)
k = np.exp(-r**2/8)
k /= k.sum()
k -= (r>6)/(r>6).sum()
fig,axes = plt.subplots(4,2,figsize=(10,7),facecolor='#091522')
matrix = []
for pair,(time,v,w,img,sig,exp),point in zip(axes,group,xy):
    coords = xy[:,None,None,:] + np.stack([a,b],-1)
    pix = map_coordinates(img,np.moveaxis(coords,-1,0)[::-1],order=1)
    assert np.isfinite(pix).all()
    matrix.append((pix*k).sum((1,2)))
    x,y = xy.T
    refs = [g[3] for g in group if abs((g[0]-time).sec)>1200]
    for ax,data in zip(pair,[img,gaussian_filter(img-np.nanmedian(refs,axis=0),1)]):
        ax.imshow(data,origin='lower',cmap='gray',vmin=-.023,vmax=.052)
        ax.set_xlim(x.min()-17,x.max()+17)
        ax.set_ylim(y.min()-9,y.max()+9)
        ax.add_patch(plt.Circle(point,6.5,fill=False,color='#ffd466',lw=1.3))
        ax.set_axis_off()
    pair[0].text(-.03,.5,time.isot[11:19],ha='right',va='center',transform=pair[0].transAxes,color='white')
axes[0,0].set_title('Original images',color='white')
axes[0,1].set_title('Background removed, lightly smoothed',color='white')
fig.suptitle('Pinball   /   25 March 2015     •     Subaru, green filter',color='white',fontsize=16)
fig.text(.5,.035,'UTC at left     •     Rings mark orbit predictions     •     Subaru Telescope / NAOJ, HSC-SSP PDR3 Wide',ha='center',color='white',fontsize=10)
fig.subplots_adjust(left=.15,right=.98,bottom=.09,top=.87,hspace=.07,wspace=.04)
fig.savefig(HERE/'march25.png',dpi=170,facecolor=fig.get_facecolor())
scores = sorted([(sum(row[j] for row,j in zip(matrix,p)),p) for p in itertools.permutations(range(4))],reverse=True)
print(scores[:3])
with (HERE/'clock.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['visit']+[g[1] for g in group])
    for g,row in zip(group,matrix):
        out.writerow([g[1],*row])
