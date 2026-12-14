"""Measure the frozen 81 Pinball trajectories in HSC PDR3 warp cutouts."""

import csv
import hashlib
import io
import sys
import tarfile
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.signal import fftconvolve

HERE = Path(__file__).resolve().parent
PIX = 0.168
DAYS = ["22", "16", "29", "18", "20", "25"]
controls = np.array(
    [
        (x, y)
        for x in range(-90, 91, 15)
        for y in range(-90, 91, 15)
        if 25 < np.hypot(x, y) < 101
    ]
)
search = np.array(
    [(x, y) for x in range(-2, 3) for y in range(-2, 3) if x * x + y * y <= 4]
)
tracks = defaultdict(list)
with (HERE / "tracks.csv").open() as f:
    for r in csv.DictReader(f):
        tracks[int(r["visit"])].append(
            [float(r["radius_au"]), float(r["ra"]), float(r["dec"])]
        )
with (HERE / "detectors.csv").open() as f:
    meta = {int(r["visit"]): r for r in csv.DictReader(f)}


def write(name, rows):
    if not rows:
        return
    with (HERE / name).open("w") as out:
        w = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def load(path):
    result = defaultdict(list)
    with tarfile.open(path) as archive:
        for member in archive:
            if not member.name.endswith(".fits"):
                continue
            visit = int(Path(member.name).stem.split("-")[-1])
            if visit not in meta:
                continue
            day = meta[visit]["utc"][8:10]
            if int(member.name.split("/")[-2].split("-")[0]) != 2 + DAYS.index(day):
                continue
            raw = archive.extractfile(member).read()
            with fits.open(io.BytesIO(raw)) as h:
                hdr = h[0].header
                stamp = Time(hdr["DATE-AVG"], scale=hdr["TIMESYS"].lower()).utc
                dt = (stamp - Time(meta[visit]["utc"])).sec
                assert abs(dt) < 10
                wcs = WCS(h[1].header)
                xy = wcs.all_world2pix(np.array(tracks[visit])[:, 1:], 0)
                data = h[1].data.astype(float) * 10**10 / hdr["FLUXMAG0"]
                flags = sum(
                    1 << v
                    for k, v in h[2].header.items()
                    if k.startswith("MP_")
                    and k not in ("MP_DETECTED", "MP_DETECTED_NEGATIVE")
                )
                good = (
                    np.isfinite(data)
                    & np.isfinite(h[3].data)
                    & (h[3].data > 0)
                    & ((h[2].data.astype(int) & flags) == 0)
                )
                info = dict(
                    day=day,
                    visit=visit,
                    sha256=hashlib.sha256(raw).hexdigest(),
                    utc=stamp.isot,
                    delta_sec=round(dt, 3),
                    seeing=float(meta[visit]["seeing"]),
                    known=int(float(meta[visit]["nearest_obs_sec"]) <= 3),
                    x=round(xy[0, 0], 3),
                    y=round(xy[0, 1], 3),
                    fraction=round(good.mean(), 3),
                )
                result[day].append(
                    dict(
                        info=info,
                        xy=xy,
                        data=data,
                        good=good,
                        wcs=wcs,
                        exp=hdr["EXPTIME"],
                    )
                )
    return result


def scale(z):
    med = np.nanmedian(z)
    return (z - med) / (1.4826 * np.nanmedian(abs(z - med)))


def filtered(group):
    common = (max(g["info"]["seeing"] for g in group) + 0.05) / (PIX * 2.355)
    images = []
    for g in group:
        w = group[0]["wcs"].all_world2pix(
            g["wcs"].all_pix2world([[50.0, 50.0], [240.0, 240.0]], 0), 0
        )
        assert np.max(abs(w - [[50.0, 50.0], [240.0, 240.0]])) < 0.01
        smooth = np.sqrt(common**2 - (g["info"]["seeing"] / (PIX * 2.355)) ** 2)
        good = g["good"]
        sky = np.median(g["data"][good])
        image = gaussian_filter(np.where(good, g["data"] - sky, 0.0), smooth)
        images.append(
            np.where(gaussian_filter(good.astype(float), smooth) > 0.99, image, np.nan)
        )
    images = np.array(images)
    times = Time([g["info"]["utc"] for g in group]).mjd
    velocity = np.polyfit(
        (times - times.mean()) * 86400, np.array([g["xy"][0] for g in group]), 1
    )[0]
    template = np.nanmean(images, axis=0)
    scores = []
    for g, image in zip(group, images):
        d = image - template
        h, k = np.mgrid[-12:13, -12:13]
        x, y = velocity * g["exp"]
        psf = np.mean(
            [
                np.exp(-0.5 * ((k - x * q) ** 2 + (h - y * q) ** 2) / common**2)
                for q in np.linspace(-0.45, 0.45, 10)
            ],
            axis=0,
        )
        psf /= psf.sum()
        weight = fftconvolve(np.isfinite(d).astype(float), psf, mode="same")
        mask = (weight > 0.90) & (np.isfinite(images).sum(axis=0) > 1)
        f = fftconvolve(np.nan_to_num(d), psf, mode="same") / np.sum(psf**2)
        scores.append(scale(np.where(mask, f, np.nan)))
    return np.array(scores)


def sample(scores, pos):
    rows = []
    for image, xy in zip(scores, pos):
        coords = np.moveaxis(xy, -1, 0)[::-1]
        valid = (
            map_coordinates(
                np.isfinite(image).astype(float), coords, order=1, mode="constant"
            )
            > 0.98
        )
        rows.append(
            np.where(
                valid,
                map_coordinates(np.nan_to_num(image), coords, order=1, mode="constant"),
                np.nan,
            )
        )
    return np.array(rows)


def combine(v):
    n = np.isfinite(v).sum(0)
    return np.where(n >= 2, np.nansum(v, axis=0) / np.sqrt(np.maximum(1, n)), np.nan)


def analyze(day, group):
    good = [g for g in group if g["good"].mean() > 0.01]
    if len(good) < 2:
        return
    z = filtered(good)
    xy = np.array([g["xy"] for g in good])
    offset = np.vstack([[0, 0], controls])
    positions = (
        xy[:, None, :, None, :]
        + offset[None, :, None, None, :]
        + search[None, None, None, :, :]
    )
    v = sample(z, positions)
    combined = combine(v)
    q = combined[1:, 0, len(search) // 2]
    base = np.nanmedian(q)
    sd = 1.4826 * np.nanmedian(abs(q - base))
    combined = (combined - base) / sd
    nominal = combined[0, 0, len(search) // 2]
    ctrlmax = np.nanmax(combined[1:], axis=(1, 2))
    if not np.isfinite(combined[0]).any():
        print(day, "no paired measurements")
        return
    peak = np.unravel_index(np.nanargmax(combined[0]), combined[0].shape)
    best = combined[0][peak]
    nbetter = np.sum(ctrlmax >= best)
    row = dict(
        day=day,
        frames=len(group),
        center=round(nominal, 3),
        peak=round(best, 3),
        au=tracks[good[0]["info"]["visit"]][peak[0]][0],
        dx=search[peak[1], 0],
        dy=search[peak[1], 1],
        better=nbetter,
        controls=np.isfinite(ctrlmax).sum(),
        scale=round(sd, 3),
    )
    print(day, "center", nominal, "peak", best, "beat", nbetter, "/", row["controls"])
    for i, g in enumerate(good):
        g["info"]["center"] = round(v[i, 0, 0, len(search) // 2], 3)
        g["info"]["peak"] = round(v[i, 0, peak[0], peak[1]], 3)
        print(
            g["info"]["visit"],
            g["info"]["known"],
            g["info"]["center"],
            g["info"]["peak"],
        )
    return row


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    groups = load(sys.argv[1])
    print("visits", [(day, len(group)) for day, group in groups.items()])
    summary = []
    for day, group in sorted(groups.items()):
        row = analyze(day, group)
        if row:
            summary.append(row)
    write("summary.csv", summary)
    write(
        "frames.csv",
        [
            dict(g["info"], center=g["info"].get("center"), peak=g["info"].get("peak"))
            for group in groups.values()
            for g in group
        ],
    )
