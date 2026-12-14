"""From the repository root run with Python and the orbit/ package."""

import csv, sys
from pathlib import Path
import numpy as np
from astropy.time import Time

sys.path.insert(0, str(Path("orbit").resolve()))
from fit import fit, geometry, predict, ARCSEC

here = Path(__file__).resolve().parent
rows = list(csv.DictReader(open("orbit/positions.csv")))
times = Time([r["utc"] for r in rows])
obs, sky, axes = geometry(
    times, *np.deg2rad([[float(r[k]) for r in rows] for k in ["ra_deg", "dec_deg"]])
)
use = np.array([r["use"] == "fit" for r in rows])
check = Time(
    ["2015-03-29T10:10:10.045", "2015-04-11T03:04:08.773", "2015-05-01", "2016-03-16"]
)
observer = geometry(check, np.zeros(len(check)), np.zeros(len(check)))[0]
pole = np.array([0, -np.sin(np.deg2rad(23.439291)), np.cos(np.deg2rad(23.439291))])
with (here / "directions.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "radius_au",
            "rms_arcsec",
            "march22_error",
            "inclination_deg",
            "direction",
            "vr_kms",
        ]
        + [t[:10] + coord for t in check.isot for coord in ["_ra", "_dec"]]
    )
    for d in np.arange(12.25, 24.26, 0.25):
        m, e, _ = fit(times.tdb.mjd, obs, sky, axes, use, fixed=d)
        assert m["converged"]
        state = np.array(m["state"])
        r, v = state[:3], state[3:]
        h = np.cross(r, v)
        inc = np.degrees(np.arccos(h @ pole / np.linalg.norm(h)))
        x, y, z = predict(state, check.tdb.mjd - times.tdb.mjd[0], observer, True).T
        coords = np.degrees(np.c_[np.arctan2(y, x), np.arcsin(z)])
        coords[:, 0] %= 360
        w.writerow(
            [
                d,
                m["rms_arcsec"],
                e[~use][0],
                inc,
                "prograde" if inc < 90 else "retrograde",
                r @ v / d * 149597870.7 / 86400,
                *coords.ravel(),
            ]
        )
