"""Plot the interval containing the low-residual trial orbits."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
r, error = np.loadtxt(root / "profile.csv", delimiter=",", skiprows=1, usecols=(0, 1)).T
fig, ax = plt.subplots(figsize=(9, 4.3), layout="constrained")
ax.axhspan(0.115, 0.25, color="#e8f5f3")
ax.axhline(0.25, color="#277970", linestyle="--")
ax.plot(r, error, "o-", color="#142e4f", ms=3, lw=2)
ax.text(15.2, 0.258, "Search cutoff, 0.25″", color="#15635e")
ax.text(14.2, 0.173, "RMS changes by less than 0.02″ from 12.25 to 23 au", color="#142e4f")
ax.set(
    xlim=(11.6, 25),
    ylim=(0.115, 0.30),
    xticks=np.arange(12, 25, 2),
    xlabel="Heliocentric distance on 16 March 2015 (au)",
    ylabel="RMS residual (″)",
)
ax.set_title(
    "Fit RMS versus heliocentric distance, 15 positions",
    loc="left",
    fontweight="bold",
    pad=14,
)
ax.spines[["right", "top"]].set_visible(False)
fig.savefig(root / "distance.png", dpi=160)
