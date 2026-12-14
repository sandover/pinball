"""Fit the three image nights and predict the two i-band nights."""
import csv
import sys
from pathlib import Path

import numpy as np
from astropy.time import Time

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from orbit.fit import fit, geometry

rows = []
for r in csv.DictReader((here.parent/'orbit/positions.csv').open()):
    if r['utc'][8:10] in ['16','20','22']:
        rows.append((r['utc'],r['report_or_visit'],float(r['ra_deg']),float(r['dec_deg'])))
for r in csv.DictReader((here/'spots.csv').open()):
    if r['image']=='difference':
        rows.append((r['utc'],r['visit'],float(r['ra']),float(r['dec'])))
rows.sort()
times = Time([r[0] for r in rows])
days = np.array([int(r[0][8:10]) for r in rows])
geom = geometry(times,*np.deg2rad([r[2:] for r in rows]).T)
use = np.isin(days,[16,18,25])
with (here/'bridge.csv').open('w') as stream:
    w = csv.writer(stream,lineterminator='\n')
    w.writerow(['radius_au','fit_rms_arcsec']+[r[0] for j,r in enumerate(rows) if not use[j]])
    for d in [None,*np.arange(12.25,24.26,.25)]:
        m,err,_ = fit(times.tdb.mjd,*geom,use,fixed=d)
        assert m['converged']
        w.writerow([round(m['radius_au'],5),round(m['rms_arcsec'],5),*np.round(err[~use],5)])
