"""Render the review figure from the released tables to a supplied PNG path."""

import sys
from pathlib import Path
import csv
from collections import Counter
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
rows = []


def counts(name):
    with (root / "astrometry" / f"{name}.psv").open() as f:
        return Counter(r["obsTime"][:10] for r in csv.DictReader(f, delimiter="|"))


primary = counts("primary")
extended = counts("extended")
for day, n in sorted(extended.items()):
    m = primary[day]
    rows.append(("Mar " + day[-2:], n, f"{m} → {n}", n != m))
fig = plt.figure(figsize=(10, 2.15 + len(rows) * 0.39))
ink = "#18354a"
height = fig.get_figheight()
fig.text(
    0.04,
    1 - 0.40 / height,
    "Four more positions, still the same four nights",
    size=15,
    weight="bold",
    color=ink,
)
fig.text(
    0.04,
    1 - 0.73 / height,
    "The extended fit adds two measurements on March 18 and two on March 25. March 16 remains provisional.",
    size=10,
    color="#385369",
)
ax = fig.add_axes([0.18, 0.78 / height, 0.65, 1 - 1.72 / height])
ax.set_axisbelow(True)
ax.grid(axis="x", color="#e0e8ed")
ax.spines[:].set_visible(False)
ax.tick_params(length=0, colors=ink, pad=7)
ax.axvline(0, color="#8c9ca9", lw=1)
for i, (label, value, display, selected) in enumerate(rows):
    color = "#ab4a15" if selected else "#086e77"
    ax.barh(i, value, height=0.5, color=color)
    ax.text(
        1.045,
        i,
        display,
        transform=ax.get_yaxis_transform(),
        color=color,
        weight="bold",
        va="center",
        size=11,
    )
ax.set(
    yticks=range(len(rows)),
    yticklabels=[r[0] for r in rows],
    ylim=(len(rows) - 0.45, -0.55),
)
ax.set_xlabel(
    "Positions in the extended fit   •   Labels show primary → extended",
    color=ink,
    labelpad=8,
)
ax.set_xlim(0, 8)
fig.savefig(sys.argv[1], dpi=165)
