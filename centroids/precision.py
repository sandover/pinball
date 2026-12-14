"""Plant trailed sources in nearby difference patches and repeat the center fit."""

import csv
import sys
import numpy as np
from measure import HERE, centers, load, fit_center

group = load(sys.argv[1], "16")
dt = np.array([(g[0] - group[0][0]).sec for g in group])
xy = group[0][2].all_world2pix(np.array(centers["march16"]), 0)
speed = np.polyfit(dt, xy, 1)[0]
with (HERE / "measured.csv").open() as f:
    flux = {int(r["visit"]): float(r["flux_mag25_units"]) for r in csv.DictReader(f)}
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(
    [
        "visit",
        "attempts",
        "interior",
        "rms_east_arcsec",
        "rms_north_arcsec",
        "median_radial_arcsec",
    ]
)
for k, (_, visit, w, img, sig, exp) in enumerate(group):
    if visit not in flux:
        continue
    errors = []
    attempts = 0
    for dx in (-48, -24, 0, 24, 48):
        for dy in (-85, -60, -35, 35, 60, 85):
            x, y = xy[k] + [dx, dy]
            sl = np.s_[round(y) - 10 : round(y) + 11, round(x) - 10 : round(x) + 11]
            yy, xx = np.mgrid[sl]
            refs = [g[3][sl] for j, g in enumerate(group) if abs(dt[k] - dt[j]) > 1200]
            d = img[sl] - np.nanmedian(refs, axis=0)
            if not np.isfinite(d[8:13, 8:13]).all():
                continue
            trail = np.linspace(-0.45, 0.45, 10)[:, None, None] * exp
            psf = np.exp(
                -((xx - x - trail * speed[0]) ** 2 + (yy - y - trail * speed[1]) ** 2)
                / (2 * sig**2)
            ).mean(0)
            d += psf * flux[visit] / psf.sum()
            attempts += 1
            q = fit_center(d, xx, yy, x, y, exp, speed, sig)
            if abs(q[:2]).max() <= 4.99:
                a, b = w.all_pix2world([[x, y], [x + q[0], y + q[1]]], 0)
                errors.append((b - a) * 3600)
    out.writerow(
        [
            visit,
            attempts,
            len(errors),
            *np.sqrt(np.mean(np.square(errors), axis=0)).round(4),
            round(np.median(np.linalg.norm(errors, axis=1)), 4),
        ]
    )
