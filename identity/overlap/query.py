"""Prepare read-only MPC proximity queries from public records."""
import csv
import json
from pathlib import Path
from astropy.coordinates import SkyCoord
from astropy.time import Time

here = Path(__file__).resolve().parent
orbit = here.parents[1]/'orbit'
old = [r['obs80'] for r in json.loads((orbit/'original.json').read_text())]
rows = old.copy()
for path in [orbit/'positions.csv',here.parents[1]/'extension/spots.csv']:
    for r in csv.DictReader(path.open()):
        v = r.get('report_or_visit',r.get('visit'))
        if v.startswith('H') or r.get('image','difference')!='difference':
            continue
        t = Time(r['utc'])
        coords = SkyCoord(float(r.get('ra',r.get('ra_deg'))),float(r.get('dec',r.get('dec_deg'))),unit='deg')
        ra = coords.ra.to_string(unit="hourangle",sep=" ",precision=2,pad=True)
        dec = coords.dec.to_string(sep=' ',alwayssign=True,precision=1,pad=True)
        date = t.strftime('%Y %m ')+f'{t.datetime.day+t.mjd%1:08.5f}'
        line = f"     P0{v}  C{date} {ra} {dec}".ljust(77)+'T09'
        assert len(line)==80 and line[44] in '+-',line
        rows.append(line)
inputs = [r[:77]+site for r in rows for site in ('T09','568')]
print(json.dumps(dict(obs=inputs,time_separation_s=60,angle_separation_arcsec=10,omit_separation=False)))
