"""Check for persistent background light in the public DR10 stack."""

import csv
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from astropy.io import fits
from astropy.wcs import WCS

here = Path(__file__).resolve().parent
with fits.open(sys.argv[1]) as hdus:
    assert hdus[0].header["BANDS"] == "grz"
    planes = hdus[0].data
    w = WCS(hdus[0].header, naxis=2)
row = next(
    r
    for r in csv.DictReader((here / "directions.csv").open())
    if r["radius_au"] == "15.25"
)
x, y = w.all_world2pix(
    [[float(row["2015-03-29_ra"]), float(row["2015-03-29_dec"])]], 0
)[0]
dy, dx = np.mgrid[-96:97:12, -96:97:12]
away = np.hypot(dx, dy) > 20
with (here / "legacy.csv").open("w") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["filter", "score", "controls", "as_high"])
    for b, img in zip("grz", planes):
        smooth = gaussian_filter(img, 1.7) - gaussian_filter(img, 6.0)
        a = map_coordinates(smooth, [dy + y, dx + x], order=1)
        control = a[away]
        mid = np.median(control)
        val = a[8, 8]
        out.writerow(
            [
                b,
                (val - mid) / (1.4826 * np.median(abs(control - mid))),
                len(control),
                sum(control >= val),
            ]
        )
