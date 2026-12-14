"""Compare fits without ever counting an exposure twice."""
import csv
import sys
from pathlib import Path

import numpy as np
from astropy.time import Time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from orbit.fit import fit, geometry


def read(file):
    with file.open() as f:
        return list(csv.DictReader(f))


new = {r['visit']:(r['utc'],float(r['ra']),float(r['dec'])) for r in read(HERE/'spots.csv')
       if r['image']=='difference'}
old = [(r['utc'],float(r['ra_deg']),float(r['dec_deg'])) for r in read(HERE.parent/'orbit/positions.csv')]
extra = ['23754','23854','25950','25974']
images = [r for r in old if r[0][8:10] in ['16','22']] + list(new.values())
for day in ['18','25']:
    rows = sorted(r for r in images if r[0][8:10]==day)
    t = Time([r[0] for r in rows])
    dt = (t.mjd-t.mjd[0])*24
    xy = np.array([r[1:] for r in rows])*3600
    p = np.polyfit(dt,xy,1)
    print(day,dt[-1],p[0],np.linalg.norm(p[0]),np.sqrt(np.mean(np.sum((xy-dt[:,None]*p[0]-p[1])**2,axis=1))))

with (HERE/'fits.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(['sample','n','radius_au','rms_arcsec','march22_miss_arcsec','converged'])
    for label,sample in [('original',old),('extended',old+[new[v] for v in extra]),
                         ('pixels',images),('pixels_plus_20',images+[r for r in old if r[0][8:10]=='20'])]:
        rows = sorted(sample)
        t = Time([r[0] for r in rows])
        coord = np.deg2rad([r[1:] for r in rows])
        geom = geometry(t,*coord.T)
        use = np.array([r[0][8:10]!='22' for r in rows])
        for radius in [None,12.25,13.25,15,17,19,22,24.25]:
            result,err,_ = fit(t.tdb.mjd,*geom,use,fixed=radius)
            out.writerow([label,sum(use),round(result['radius_au'],4),round(result['rms_arcsec'],5),
                          round(err[~use][0],4),result['converged']])
