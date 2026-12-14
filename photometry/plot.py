"""Show fixed-star-subtracted HSC stamps and the separately checked March 22 patch."""

import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Circle
from scipy.ndimage import gaussian_filter

from crossnight import images
from measure import HERE, filtered, load, scale

path = sys.argv[1]
groups = load(path)
group = [g for g in groups["16"] if g["info"]["visit"] != 23170]
z = filtered(group)
fig = plt.figure(figsize=(12, 7), facecolor="#071528")
fig.text(
    0.055,
    0.933,
    "Pinball   /   A fourth night in Subaru images",
    size=22,
    color="white",
    weight="bold",
)
fig.text(
    0.055,
    0.882,
    "March 16, 2015     •     Eight 200-second exposures, 10:59–13:31 UTC     •     Stars held fixed",
    color="#a6cadd",
    size=13,
)
for k, s in enumerate([slice(0, 4), slice(4, 8)]):
    ax = fig.add_axes([0.055, 0.661 - k * 0.187, 0.89, 0.157])
    im = np.hstack([arr[138:217, 90:254] for arr in z[s]])
    ax.imshow(im, origin="lower", vmin=-2.7, vmax=4.3, cmap="gray", aspect="auto")
    for i, g in enumerate(group[s]):
        x, y = g["xy"][0]
        xp = x - 90 + 164 * i
        yp = y - 138
        ax.add_patch(Circle((xp, yp), 6, ec="#ffe364", fill=False, lw=1.3))
        ax.text(
            i * 164 + 6,
            67,
            g["info"]["utc"][11:16],
            color="white",
            size=10,
            bbox=dict(facecolor="#071528", edgecolor="none", alpha=0.8, pad=2),
        )
        if i:
            ax.axvline(i * 164 - 0.5, color="#071528", lw=4)
    ax.axis("off")
fig.text(
    0.055,
    0.421,
    "Gold circles follow the original forecast. The dot travels about 21 arcseconds. One more exposure lacked usable pixels.",
    color="#b6ccd9",
    size=11,
)
src, target = images(path)
ref = np.nanmean([q[1] for q in src[:-1]], axis=0)
d = src[-1][1]
x, y = target["xy"][0]
for i, (label, arr) in enumerate(
    [("March 20 sky", ref), ("March 22", d), ("Difference", d - ref)]
):
    ax = fig.add_axes([0.055 + i * 0.17, 0.082, 0.157, 0.246])
    q = scale(gaussian_filter(np.nan_to_num(arr), 1.5))
    ax.imshow(q, origin="lower", vmin=-2.7, vmax=5, cmap="gray")
    ax.add_patch(Circle((x, y), 5, ec="#ffe364", fill=False, lw=1.3))
    ax.set_xlim(x - 30, x + 30)
    ax.set_ylim(y - 30, y + 30)
    ax.axis("off")
    ax.set_title(label, size=11, color="#eff8ff")
fig.text(
    0.588,
    0.317,
    "March 22   /   A possible fifth night",
    color="white",
    size=14,
    weight="bold",
)
fig.text(
    0.588,
    0.267,
    "The same forecast leads to a bright dot in one\nexposure. Three earlier images show no steady\nsource there. Only one image covers this spot\ncleanly, so we cannot check motion.",
    color="#b6ccd9",
    size=11.5,
    va="top",
    linespacing=1.55,
)
fig.text(
    0.055,
    0.028,
    "Subaru Hyper Suprime-Cam  •  HSC-SSP PDR3 Wide  •  Upper panels show filtered brightness after subtracting stationary light.",
    color="#91afbf",
    size=9,
)
fig.savefig(HERE / "march.png", dpi=150)

import csv

with (HERE / "order.csv").open() as f:
    rows = list(csv.reader(f))
labels = rows[0][1:]
matrix = np.array([r[1:] for r in rows[1:]], float)
fig, ax = plt.subplots(figsize=(8.7, 7), facecolor="#071528")
fig.subplots_adjust(left=0.17, right=0.88, top=0.77, bottom=0.17)
fig.text(
    0.075,
    0.91,
    "Which image belongs to which time?",
    size=21,
    color="white",
    weight="bold",
)
fig.text(
    0.075,
    0.854,
    "Each row tests eight forecasts on one Subaru image from March 16, 2015.",
    size=12,
    color="#badbe9",
)
im = ax.imshow(matrix, cmap="RdBu_r", vmin=-4, vmax=4)
for j in range(8):
    for i in range(8):
        value = matrix[j, i]
        ax.text(
            i,
            j,
            f"{value:+.1f}",
            ha="center",
            va="center",
            fontsize=10,
            color="white" if abs(value) > 2.5 else "#071528",
        )
        if i == j:
            ax.add_patch(
                plt.Rectangle(
                    (i - 0.46, j - 0.46),
                    0.92,
                    0.92,
                    fill=False,
                    edgecolor="#ebae16",
                    lw=2,
                )
            )
ax.set_xticks(range(8), labels=labels)
ax.set_yticks(range(8), labels=labels)
ax.tick_params(colors="white", labelsize=9)
ax.set_xlabel("Forecast time, UTC", color="#badbe9", labelpad=8)
ax.set_ylabel("Image time, UTC", color="#badbe9", labelpad=8)
fig.text(
    0.075,
    0.045,
    "Gold outlines show the actual order, which earns the largest sum of all 40,320 orders.\nRed means excess light after subtracting stationary sources. Blue means a deficit.",
    size=11,
    color="#badbe9",
)
fig.savefig(HERE / "order.png", dpi=155)
