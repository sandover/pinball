"""Cross-convolve each image with the other's measured stellar profile."""

import numpy as np
from scipy.ndimage import shift
from scipy.signal import fftconvolve

from read import forecast, load, save


def kernel(img):
    y, x = np.mgrid[-8:9, -8:9]
    star = img[174:191, 334:351]
    r = np.hypot(x, y)
    sky = np.median(star[r > 7])
    k = np.where(r <= 7, star - sky, 0)
    assert np.isfinite(k).all()
    k /= k.sum()
    return shift(k, [-np.sum(y * k), -np.sum(x * k)])


def valid(q):
    return (
        np.isfinite(q["data"]) & (q["var"] > 0) & (q["mask"] & ~(32 | 64 | 2048) == 0)
    )


def apply(q, k):
    v = valid(q)
    data = np.where(v, q["data"] - np.nanmedian(q["data"][v]), 0.0)
    matched = fftconvolve(data, k, mode="same")
    valid_weight = fftconvolve(v.astype(float), abs(k), mode="same") / abs(k).sum()
    return np.where(valid_weight > 0.995, matched, np.nan)


def models(q, ref, xy):
    ks, kr = kernel(q["data"]), kernel(ref["data"])
    out = apply(q, kr) - apply(ref, ks)
    psf = fftconvolve(ks, kr)

    smear = np.mean([shift(psf, (x - xy[5])[::-1]) for x in xy[1:-1]], axis=0)
    return out, smear


def core(q, xy):
    ks = kernel(q["data"])

    smear = np.mean([shift(ks, (x - xy[5])[::-1]) for x in xy[1:-1]], axis=0)
    return np.where(valid(q), q["data"], np.nan), smear


def sample(d, k, xy):
    y, x = np.mgrid[-6:7, -6:7]
    use = x * x + y * y <= 36
    y, x = y[use], x[use]
    off = xy - np.rint(xy)
    psf = shift(k, off[::-1])
    p = psf[len(k) // 2 + y, len(k) // 2 + x]
    # Fit the stellar profile and a smooth two-dimensional background.
    basis = np.stack([p, x**0, x, y, x * x, x * y, y * y], axis=-1)

    def flux(centers):
        xx, yy = np.rint(centers).astype(int).T
        z = d[yy[:, None] + y, xx[:, None] + x]
        ok = np.isfinite(z)
        valid = (ok.mean(1) > 0.70) & ok[:, x * x + y * y <= 2].all(1)
        a = ok[valid, :, None] * basis
        rhs = np.nan_to_num(z[valid])[:, :, None]
        vals = np.linalg.solve(a.transpose(0, 2, 1) @ a, a.transpose(0, 2, 1) @ rhs)[
            :, 0, 0
        ]
        out = np.full(len(z), np.nan)
        out[valid] = vals
        return out

    v, u = np.mgrid[20 : d.shape[0] - 20 : 6, 20 : d.shape[1] - 20 : 6]
    pts = np.stack([u.ravel(), v.ravel()], axis=1)
    star = [226, 169]
    near = np.linalg.norm(pts - xy, axis=1)
    pts = pts[(near > 10) & (near < 140)]
    radial = np.abs(np.linalg.norm(pts - star, axis=1) - np.linalg.norm(xy - star)) < 9
    positions = np.vstack([xy, pts])
    shifts = np.array(
        [[i, j] for i in range(-2, 3) for j in range(-2, 3) if i * i + j * j <= 4]
    )
    scores = np.array([flux(positions + delta) for delta in shifts])
    center = scores[6]
    valid = np.isfinite(center[1:])
    if not np.isfinite(center[0]):
        return {}
    ref = center[1:][valid]
    med = np.median(ref)
    scatter = np.median(abs(ref - med)) * 1.4826
    peaks = np.nanmax(scores[:, np.r_[True, valid]], axis=0)
    ann = ref[radial[valid]]
    return dict(
        center_flux=round(center[0], 4),
        score=round((center[0] - med) / scatter, 3),
        controls_ge=int((ref >= center[0]).sum()),
        controls=len(ref),
        halo_ge=int((ann >= center[0]).sum()),
        halo=len(ann),
        peak_flux=round(peaks[0],4),
        peak=round((peaks[0] - med) / scatter, 3),
        peak_dx=shifts[np.nanargmax(scores[:, 0]), 0],
        peak_dy=shifts[np.nanargmax(scores[:, 0]), 1],
        peaks_ge=int((peaks[1:] >= peaks[0]).sum()),
    )


if __name__ == "__main__":
    from matplotlib import pyplot as plt

    frames = load()
    refs = [25018, 25030, 25046]
    meta = []
    scores = []
    fig, axes = plt.subplots(4, 5, figsize=(11, 9), layout="constrained")
    for v, q in frames.items():
        if v > 25000:
            continue
        sky, xy = forecast(q)
        x, y = xy[5]
        mask = q["mask"][round(y), round(x)]
        meta.append(
            dict(
                visit=v,
                utc=q["t"].isot,
                ra=sky[5, 0],
                dec=sky[5, 1],
                x=x,
                y=y,
                mask=mask,
                finite=int(np.isfinite(q["data"]).sum()),
            )
        )
    save("forecast.csv", meta)
    for row, v in enumerate([24382, 24424, 24444, 24450]):
        q = frames[v]
        xy = forecast(q)[1]
        x, y = xy[5]
        panels = [q["data"], frames[25018]["data"]]
        for j in [v] + refs:
            raw, psf = core(frames[j], xy)
            scores.append(
                dict(visit=v, reference=j, method="single", **sample(raw, psf, xy[5]))
            )
            if j == v:
                continue
            out, psf = models(q, frames[j], xy)
            panels.append(out)
            scores.append(
                dict(visit=v, reference=j, method="subtract", **sample(out, psf, xy[5]))
            )
        for col, d in enumerate(panels):
            ax = axes[row, col]
            cmap = plt.get_cmap("magma").copy()
            cmap.set_bad("#5d697d")
            ax.imshow(
                d, origin="lower", cmap=cmap, vmin=-0.045, vmax=0.2 if col > 1 else 0.35
            )
            ax.add_patch(plt.Circle((x, y), 3, ec="#53f9e7", fill=False, lw=1.25))
            ax.set(xlim=(x - 14, x + 14), ylim=(y - 14, y + 14), xticks=[], yticks=[])
            if col == 0:
                ax.set_ylabel(f"{v}  •  " + ("reported" if row < 2 else "extra"))
            if row == 0:
                ax.set_title(
                    [
                        "Mar 20",
                        "Mar 22 · 25018",
                        "Minus 25018",
                        "Minus 25030",
                        "Minus 25046",
                    ][col]
                )
    save("contrast.csv", scores)
    fig.suptitle(
        "Pinball  |  Can we separate the moving dot from a bright star?", fontsize=16
    )
    fig.supxlabel(
        "Cyan circles follow the four-night orbit. Gray indicates insufficient coverage for the stellar filter.",
        fontsize=10,
    )
    fig.savefig("contrast.png", dpi=135)
