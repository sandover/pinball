"""Remeasure individual positions from the Subaru Wide warp bundle."""

import csv
import io
import json
import sys
import tarfile
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
centers = json.loads((HERE / "centers.json").read_text())
meta = {
    int(r["visit"]): r
    for r in csv.DictReader((HERE.parent / "photometry/detectors.csv").open())
}


def load(filename, day):
    group = []
    with tarfile.open(filename) as tar:
        for m in tar:
            if not m.name.endswith(".fits"):
                continue
            if int(m.name.split("/")[-2].split("-")[0]) != 2 + [
                "22",
                "16",
                "29",
                "18",
                "20",
                "25",
            ].index(day):
                continue
            v = int(Path(m.name).stem.split("-")[-1])
            if v not in meta or meta[v]["utc"][8:10] != day:
                continue
            with fits.open(io.BytesIO(tar.extractfile(m).read())) as h:
                head = h[0].header
                time = Time(head["DATE-AVG"], scale=head["TIMESYS"].lower()).utc
                w = WCS(h[1].header)
                im = h[1].data.astype(float) * 1e10 / head["FLUXMAG0"]
                flags = sum(
                    1 << n
                    for k, n in h[2].header.items()
                    if k.startswith("MP_") and "DETECTED" not in k
                )
                im[(h[2].data.astype(int) & flags != 0) | ~(h[3].data > 0)] = np.nan
                group.append(
                    (
                        time,
                        v,
                        w,
                        im,
                        float(meta[v]["seeing"]) / 0.168 / 2.355,
                        head["EXPTIME"],
                    )
                )
    return sorted(group)


def march22(filename):
    time, v, w, img, sig, exp = load(filename, "22")[-1]
    assert v == 25046
    coord = np.array(centers["march22"])
    xy = w.all_world2pix(coord, 0)
    x, y = xy[1]
    yy, xx = np.mgrid[round(y) - 11 : round(y) + 12, round(x) - 11 : round(x) + 12]
    pix = np.stack([xx, yy], -1)
    sky = w.all_pix2world(pix.reshape(-1, 2), 0)
    data = img[yy, xx]
    refs = []
    for _, num, ww, frame, _, _ in load(filename, "22")[:-1]:
        print("other coverage", num, np.isfinite(frame[yy, xx]).mean())
    with tarfile.open(filename) as tar:
        for m in tar:
            if "2-warps-" not in m.name or not m.name.endswith(".fits"):
                continue
            with fits.open(io.BytesIO(tar.extractfile(m).read())) as h:
                if "2015-03-20" not in h[0].header["DATE-AVG"]:
                    continue
                ref = h[1].data.astype(float) * 1e10 / h[0].header["FLUXMAG0"]
                flags = sum(
                    1 << n
                    for k, n in h[2].header.items()
                    if k.startswith("MP_") and "DETECTED" not in k
                )
                ref[(h[2].data.astype(int) & flags != 0) | ~(h[3].data > 0)] = np.nan
                uv = WCS(h[1].header).all_world2pix(sky, 0)
                ref = map_coordinates(ref, uv.T[::-1], order=1, cval=np.nan).reshape(
                    data.shape
                )
                if np.isfinite(ref).mean() > 0.8:
                    refs.append(ref)
    print("refs", len(refs))
    motion = np.linspace(-0.45, 0.45, 10)[:, None] * (xy[2] - xy[0])
    fits22 = []
    for ref in [np.zeros_like(data), np.nanmedian(refs, axis=0)] + refs:
        d = data - ref
        good = np.isfinite(d)

        def res(q):
            psf = np.exp(
                -np.sum((pix[good][:, None, :] - [x, y] - motion - q[:2]) ** 2, axis=2)
                / (2 * sig**2)
            ).mean(1)
            return q[2] * psf / psf.sum() + q[3] - d[good]

        q = least_squares(
            res,
            [0, 0, 1, 0],
            bounds=([-3, -3, 0, -10], [3, 3, 15, 10]),
            loss="soft_l1",
            f_scale=0.02,
        ).x
        print("22", q, "distance", np.linalg.norm(q[:2]) * 0.168)
        fits22.append(q.tolist())
    measured = w.all_pix2world([xy[1] + fits22[1][:2]], 0)[0]
    return dict(
        utc=time.isot,
        forecast=coord[1].tolist(),
        solutions=fits22,
        station="T09",
        observations=[[time.mjd, *measured]],
    )


def main():
    group = load(sys.argv[1], "16")
    times = Time([g[0] for g in group])
    dt = (times.mjd - times.mjd[0]) * 86400
    xy = group[0][2].all_world2pix(np.array(centers["march16"]), 0)
    speed = np.polyfit(dt, xy, 1)[0]
    with open(HERE / "measured.csv", "w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "visit",
                "utc",
                "ra",
                "dec",
                "shift_east_arcsec",
                "shift_north_arcsec",
                "flux_mag25_units",
                "edge_of_fit",
            ]
        )
        for k, (t, v, w, img, sig, exp) in enumerate(group):
            x, y = xy[k]
            sl = np.s_[round(y) - 10 : round(y) + 11, round(x) - 10 : round(x) + 11]
            yy, xx = np.mgrid[sl]
            refs = [g[3][sl] for j, g in enumerate(group) if abs(dt[k] - dt[j]) > 1200]
            data = img[sl] - np.nanmedian(refs, axis=0)
            if not np.isfinite(data[8:13, 8:13]).all():
                continue
            ok = np.isfinite(data)
            vec = (
                np.c_[xx[ok] - x, yy[ok] - y][:, None, :]
                - np.linspace(-0.45, 0.45, 10)[None, :, None] * exp * speed
            )

            def residual(q):
                psf = np.exp(-np.sum((vec - q[:2]) ** 2, axis=2) / (2 * sig**2)).mean(1)
                return psf / psf.sum() * q[2] + q[3] - data[ok]

            fit = min(
                [
                    least_squares(
                        residual,
                        [a, b, 1, 0],
                        bounds=([-5, -5, 0, -20], [5, 5, 20, 20]),
                        loss="soft_l1",
                        f_scale=np.nanstd(data),
                    )
                    for a in (-3, 0, 3)
                    for b in (-3, 0, 3)
                ],
                key=lambda r: r.cost,
            )
            q = fit.x
            pos = w.all_pix2world([xy[k] + q[:2]], 0)[0]
            writer.writerow(
                [
                    v,
                    t.isot,
                    *pos,
                    *((pos - centers["march16"][k]) * 3600),
                    q[2],
                    abs(q[:2]).max() > 4.99,
                ]
            )


    result = march22(sys.argv[1])
    (HERE / "check22.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
