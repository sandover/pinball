"""Compare Subaru observations within two seconds using the MPC 80-column format."""
import csv
import json
from datetime import datetime
from math import asin, cos, degrees, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(line):
    assert len(line) == 80 and line[77:] == 'T09' and line[15:22] == '2015 03'
    h, m, s = map(float, line[32:44].split())
    d, a, b = map(float, line[45:56].split())
    dec = (d + a/60 + b/3600) * (-1 if line[44] == '-' else 1)
    return float(line[23:32]), 15*(h + m/60 + s/3600), dec


def separation(first, second):
    _, ra, dec = map(radians, first)
    _, a, d = map(radians, second)
    q = sin((dec - d)/2)**2 + cos(d)*cos(dec)*sin((ra - a)/2)**2
    return 7200*degrees(asin(sqrt(q)))


def main():
    rows = json.loads((HERE/'status.json').read_text())
    original = json.loads((HERE/'../orbit/original.json').read_text())
    assert {r['obs80'] for r in original} == {r['obs80'] for block in rows.values() for r in block}
    pinball = [read(r['obs80']) for r in original]
    with (HERE/'../orbit/march22.csv').open() as f:
        r = next(csv.DictReader(f))
        t = datetime.fromisoformat(r['utc'])
        tentative = ((t-datetime(2015,3,1)).total_seconds()/86400+1, float(r['ra']), float(r['dec']))
    for name, lines in json.loads((HERE/'published.json').read_text()).items():
        print(name)
        for label, points in [('Original', pinball), ('Tentative', [tentative])]:
            offsets = [separation(p, q) for p in points for q in map(read, lines)
                       if abs(p[0] - q[0])*86400 <= 2]
            closest = f'{min(offsets):.2f} arcsec' if offsets else 'no comparison'
            print(f'  {label}: {len(offsets)} pairs, {closest}')


if __name__ == '__main__':
    main()
