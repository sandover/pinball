"""Test the March 22 i-band image against i-band sky recorded March 20."""

import hashlib
import io
import sys
import tarfile

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter

from measure import controls, load, sample, scale, search, tracks, write


def images(path):
    target = next(g for g in load(path)["22"] if g["info"]["visit"] == 25046)
    x, y = np.rint(target["xy"][0]).astype(int)
    inputs = []
    with tarfile.open(path) as archive:
        for m in archive:
            if "/2-warps-" not in m.name:
                continue
            visit = int(m.name.split("-")[-1].split(".")[0])
            if visit >= 25000 and visit != 25046:
                continue
            raw = archive.extractfile(m).read()
            with fits.open(io.BytesIO(raw)) as h:
                flags = sum(
                    1 << v
                    for k, v in h[2].header.items()
                    if k.startswith("MP_")
                    and k not in ("MP_DETECTED", "MP_DETECTED_NEGATIVE")
                )
                data = h[1].data.astype(float) * 10**10 / h[0].header["FLUXMAG0"]
                good = (
                    np.isfinite(data)
                    & np.isfinite(h[3].data)
                    & (h[3].data > 0)
                    & ((h[2].data.astype(int) & flags) == 0)
                )
                if not good[y - 5 : y + 6, x - 5 : x + 6].all():
                    continue
                coord = WCS(h[1].header).all_world2pix(
                    np.array(tracks[25046])[:, 1:], 0
                )
                assert np.allclose(coord, target["xy"], atol=0.01)
                data -= np.nanmedian(data[good])
                inputs.append(
                    (
                        visit,
                        np.where(good, data, np.nan),
                        hashlib.sha256(raw).hexdigest(),
                    )
                )
    assert inputs[-1][0] == 25046
    return inputs, target


def test(data, xy):
    q = gaussian_filter(np.nan_to_num(data), 1.5)
    good = gaussian_filter(np.isfinite(data).astype(float), 1.5) > 0.99
    z = scale(np.where(good, q, np.nan))
    pos = (
        xy[None, :, None, :]
        + np.vstack([[0, 0], controls])[:, None, None, :]
        + search[None, None, :, :]
    )
    v = sample(z[None], pos[None])[0]
    peaks = np.nanmax(v, axis=(1, 2))
    return dict(
        center=round(v[0, 0, len(search) // 2], 3),
        peak=round(peaks[0], 3),
        as_high=int(np.sum(peaks[1:] >= peaks[0])),
        controls=int(np.sum(np.isfinite(peaks[1:]))),
    )


if __name__ == "__main__":
    frames, target = images(sys.argv[1])
    results = []
    for v, d, h in frames:
        results.append(dict(visit=v, sha256=h, **test(d, target["xy"])))
    avg = np.nanmean([d for _, d, _ in frames[:-1]], axis=0)
    for label, d in [("reference", avg), ("difference", frames[-1][1] - avg)]:
        results.append(dict(visit=label, sha256="", **test(d, target["xy"])))
    write("crossnight.csv", results)
