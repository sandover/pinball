"""Forecast Pinball at FITS shutter midpoints using the released four-night fit."""

import csv
import io
import json
import sys
import tarfile
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS

sys.path.insert(0, str(Path(sys.argv[2]) / "orbit"))
import fit

solution = json.loads(Path("state.json").read_text())


def load():
    out = {}
    with tarfile.open(sys.argv[1]) as archive:
        for m in archive:
            if "/6-warps-" not in m.name or not m.name.endswith(".fits"):
                continue
            v = int(m.name.split("-")[-1].split(".")[0])
            with fits.open(io.BytesIO(archive.extractfile(m).read())) as h:
                hdr = h[0].header
                t = Time(hdr["DATE-AVG"], scale=hdr["TIMESYS"].lower()).utc
                w = WCS(h[1].header)
                scale = 1e10 / hdr["FLUXMAG0"]
                data = h[1].data.astype(float) * scale
                var = h[3].data.astype(float) * scale**2
                mask = h[2].data.astype(int)
                out[v] = dict(t=t, w=w, data=data, var=var, mask=mask)
    return out


def save(name, rows):
    with open(name, "w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def forecast(q):
    times = q["t"] + np.linspace(-100, 100, 11) * u.s
    obs, _, _ = fit.geometry(times, np.zeros(11), np.zeros(11))
    x, y, z = fit.predict(
        np.array(solution["state"]),
        times.tdb.mjd - solution["epoch_mjd_tdb"],
        obs,
        True,
    ).T
    sky = np.c_[np.degrees(np.arctan2(y, x)) % 360, np.degrees(np.arcsin(z))]
    return sky, q["w"].all_world2pix(sky, 0)
