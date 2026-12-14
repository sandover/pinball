"""Plot eight fixed-sky score maps with and without forecast marks."""

import csv, sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from PIL import Image
from measure import load, filtered, HERE

expected = {r["visit"]: r["sha256"] for r in csv.DictReader(open(HERE / "frames.csv"))}
group = [g for g in load(sys.argv[1])["16"] if g["info"]["visit"] != 23170]
assert len(group) == 8
maps = filtered(group)
for guide in (False, True):
    frames = []
    for g, z in zip(group, maps):
        info = g["info"]
        assert info["sha256"] == expected[str(info["visit"])]
        fig = plt.figure(figsize=(9, 4.9), facecolor="#102538")
        ax = fig.add_axes([0.04, 0.13, 0.92, 0.71])
        ax.imshow(z, origin="lower", cmap="gray", vmin=-2.7, vmax=4.3)
        ax.set(xlim=(77, 267), ylim=(136, 216))
        ax.axis("off")
        if guide:
            ax.add_patch(Circle(g["xy"][0], 6, fill=False, edgecolor="#ffdb52", lw=1.6))
        fig.text(
            0.04,
            0.90,
            "16 Mar 2015  ·  Subaru HSC z",
            color="white",
            size=17,
            weight="bold",
        )
        fig.text(
            0.59,
            0.90,
            f"{info['utc'][11:19]} UTC   ·   {info['visit']}",
            color="#aaddff",
            size=14,
        )
        fig.text(
            0.04,
            0.048,
            "North up   ·   East left   ·   31.9″ wide     /     NAOJ & HSC Collaboration",
            color="white",
            size=11,
        )
        fig.canvas.draw()
        frames.append(
            Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
        )
        plt.close(fig)
    frames[0].save(
        HERE / ("prediction.gif" if guide else "blink.gif"),
        save_all=True,
        append_images=frames[1:],
        duration=[620] * 7 + [1300],
        loop=0,
    )
