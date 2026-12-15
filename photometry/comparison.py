"""Compare the two selected paths at the same visit times."""

from pathlib import Path
import csv
import matplotlib.pyplot as plt
import numpy as np

here = Path(__file__).parent
rows = list(csv.DictReader((here / "comparison.csv").open()))
fig, axes = plt.subplots(2, 1, figsize=(10, 5.6), sharex=True, layout="constrained")
for ax, key, title, color in zip(
    axes,
    ("candidate", "highest_control"),
    (
        "Candidate   /   Eight positive contributions",
        "Strongest comparison path   /   One exposure dominates",
    ),
    ("#0a776f", "#aa4925"),
):
    group = [r for r in rows if r["path"] == key]
    scores = [float(r["vote"] or "nan") for r in group]
    bars = ax.bar([r["visit"] for r in group], scores, color=color, width=0.65)
    ax.axhline(0, color="#415063", lw=0.8)
    ax.set_title(title, loc="left", fontsize=13)
    ax.set_ylabel("Frame score")
    ax.set_ylim(-2, 8 if key == "candidate" else 80)
    ax.spines[["right", "top"]].set_visible(False)
    for b, s in zip(bars, scores):
        ax.text(
            b.get_x() + b.get_width() / 2,
            max(0, s if np.isfinite(s) else 0) + (0.25 if key == "candidate" else 3),
            f"{s:.2f}" if np.isfinite(s) else "masked",
            ha="center",
            fontsize=9,
        )
axes[1].set_xlabel("Subaru visit on 16 March 2015  •  Vertical scales differ")
fig.savefig(here / "comparison.png", dpi=150)
