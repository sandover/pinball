"""Test where the four-night profiles cross HSC visit 27030."""

import csv, io, sys, tarfile
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.signal import fftconvolve

root = Path(__file__).resolve().parent


def read(filename):
    with tarfile.open(filename) as archive:
        for m in archive:
            if "4-warps-" not in m.name or not m.name.endswith(".fits"):
                continue
            with fits.open(io.BytesIO(archive.extractfile(m).read())) as h:
                flags = sum(
                    1 << n
                    for k, n in h[2].header.items()
                    if k.startswith("MP_") and "DETECTED" not in k
                )
                img = h[1].data.astype(float) * 1e10 / h[0].header["FLUXMAG0"]
                img[(h[2].data.astype(int) & flags != 0) | ~(h[3].data > 0)] = np.nan
                yield (
                    int(Path(m.name).stem.split("-")[-1]),
                    WCS(h[1].header),
                    img,
                    h[0].header["EXPTIME"],
                )


frames = {v: (w, img, exp) for v, w, img, exp in read(sys.argv[1])}
w, img, exp = frames[27030]
rows = list(csv.DictReader((root / "directions.csv").open()))
xy = w.all_world2pix(
    [[float(r["2015-03-29_" + col]) for col in ("ra", "dec")] for r in rows], 0
)
control = np.array(
    [
        (x, y)
        for x in range(-240, 31, 12)
        for y in range(-190, 110, 12)
        if np.hypot(x, y) > 45
    ]
)
sample = xy[:, None, :] + np.vstack(([0, 0], control))[None, :, :]
sigma = 0.57747686 / 2.355 / 0.168
y, x = np.mgrid[-12:13, -12:13]
motion = np.array([7.5, 2.6]) * exp / 3600 / 0.168


def kernel(smear):
    g = np.mean(
        [
            np.exp(
                -0.5 * ((x - u * motion[0]) ** 2 + (y - u * motion[1]) ** 2) / sigma**2
            )
            for u in np.linspace(-0.45, 0.45, 10) * smear
        ],
        axis=0,
    )
    return g / g.sum()


psf = kernel(1)
filt = psf.copy()
b = np.exp(-0.5 * (x * x + y * y) / 6**2)
filt -= b / b.sum()
filt /= np.sum(psf * filt)


def measure(arr):
    z = fftconvolve(np.nan_to_num(arr), filt, mode="same")
    good = fftconvolve(np.isfinite(arr).astype(float), psf, mode="same") > 0.98
    z[~good] = np.nan
    a = map_coordinates(z, np.moveaxis(sample, -1, 0)[::-1], order=1, cval=np.nan)
    sky = a[:, 1:]
    med = np.nanmedian(sky, axis=1)
    scatter = 1.4826 * np.nanmedian(abs(sky - med[:, None]), axis=1)
    return (a - med[:, None]) / scatter[:, None], scatter


scores, scat = measure(img)
refs = []
for v, (refw, ref, _) in frames.items():
    if v == 27030:
        continue
    assert np.max(abs(refw.all_world2pix(w.all_pix2world(xy, 0), 0) - xy)) < 0.01
    refs.append(ref)
sky = np.nanmedian(refs, axis=0)
sky[np.isfinite(refs).sum(axis=0) < 2] = np.nan
diff, noise = measure(img - sky)
with (root / "march29.csv").open("w") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(
        [
            "trial_au",
            "raw_score",
            "difference_score",
            "approx_raw_5scatter_mag",
            "raw_controls",
            "difference_controls",
        ]
    )
    for r, a, d, s in zip(rows, scores, diff, scat):
        out.writerow(
            [
                r["radius_au"],
                a[0],
                d[0],
                25 - 2.5 * np.log10(5 * s),
                np.isfinite(a[1:]).sum(),
                np.isfinite(d[1:]).sum(),
            ]
        )
for a in [scores, diff]:
    complete = np.all(np.isfinite(a), axis=0)
    print(
        complete.sum(),
        np.isfinite(a[:, 0]).sum(),
        np.nanmax(a[:, 0]),
        np.nanmax(a[:, complete], axis=0).tolist()[:3],
    )
    if complete[0]:
        print("as high", sum(a[:, complete].max(0) >= a[:, 0].max()) - 1)
# Score the strongest location in other exposures of the same sky.
best = int(np.nanargmax(scores[:, 0]))
with (root / "stationary.csv").open("w") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["visit", "score_at_fixed_march29_peak", "controls"])
    for v, (_, frame, _) in frames.items():
        if np.isfinite(frame).sum() < 1000:
            continue
        z, _ = measure(frame)
        out.writerow([v, z[best, 0], np.isfinite(z[best, 1:]).sum()])
