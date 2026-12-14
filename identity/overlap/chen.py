"""Screen Chen et al. Table 2 by apparent motion at Pinball's location."""
import csv
import sys
from pathlib import Path
import numpy as np
from astropy.time import Time

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from orbit.fit import geometry, ARCSEC, MU

rows = [r for r in csv.DictReader((here.parents[1]/'extension/spots.csv').open())
        if r['image']=='difference' and r['utc'][8:10]=='18']
times = Time([r['utc'] for r in rows])
angles = np.deg2rad([[float(r['ra']),float(r['dec'])] for r in rows])
epoch = times.mjd.mean()
rate, center = np.polyfit((times.mjd-epoch)*24, angles, 1)
rate *= ARCSEC
rate[0] *= np.cos(center[1])
t = Time(epoch+np.array([-.0001,0,.0001]),format='mjd')
obs,sky,axes = geometry(t,*np.tile(center,(3,1)).T)
vsite = (obs[2]-obs[0])/.0002
ray = sky[1]
pole = np.array([0,-np.sin(np.deg2rad(23.439291)),np.cos(np.deg2rad(23.439291))])
f = np.arange(7200)*np.pi/3600

def compare(a,e,inc):
    p = a*(1-e**2)
    radius = p/(1+e*np.cos(f))
    dot = obs[1]@ray
    dist = np.sqrt(radius**2-obs[1]@obs[1]+dot**2)-dot
    radial = (obs[1]+dist[:,None]*ray)/radius[:,None]
    east = np.cross(pole,radial)
    lat_cos = np.linalg.norm(east,axis=1)
    east /= lat_cos[:,None]
    north = np.cross(radial,east)
    along = np.cos(np.deg2rad(inc))/lat_cos
    valid = (abs(along)<=1)&(dist>0)
    if not valid.any():
        return None
    transverse = np.sqrt(MU*p)/radius
    rv = np.sqrt(MU/p)*e*np.sin(f)
    best = []
    for sign in [-1,1]:
        v = radial*rv[:,None]+transverse[:,None]*(along[:,None]*east+
            sign*np.sqrt(np.maximum(0,1-along**2))[:,None]*north)
        vel = ((v-vsite)@axes[1].T)*ARCSEC/(24*dist[:,None])
        delta = np.linalg.norm(vel-rate,axis=1)
        j = np.argmin(np.where(valid,delta,np.inf))
        best.append([delta[j],radius[j],*vel[j]])
    return min(best)

out = []
for line in Path(sys.argv[1]).read_text().splitlines():
    if not line.strip().startswith('20150312-0330.cand'):
        continue
    name,*fields = line.split()
    result = compare(*(float(k.split('±')[0]) for k in fields[:3]))
    out.append([name[-3:],*(np.round(result,5) if result else ['']*4)])
assert len(out)==101
print(rate,sorted((r for r in out if r[1]!=''),key=lambda r:r[1])[:4])
with (here/'rates.csv').open('w') as stream:
    w = csv.writer(stream,lineterminator='\n')
    w.writerow(['candidate','closest_difference_arcsec_hr','radius_au','east_arcsec_hr','north_arcsec_hr'])
    w.writerows(out)
