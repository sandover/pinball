"""Ask which arrangement of eight observation times best fits the predicted positions."""

import csv
import json
import sys
from itertools import permutations

import numpy as np

from measure import HERE, filtered, load, sample

group = [r for r in load(sys.argv[1])["16"] if r["info"]["visit"] != 23170]
z = filtered(group)
xy = np.array([r["xy"][0] for r in group])
matrix = sample(z, np.broadcast_to(xy, (8, 8, 2)))
assert np.isfinite(matrix).all()
labels = [g["info"]["utc"][11:16] for g in group]
with (HERE / "order.csv").open("w") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["frame/predicted", *labels])
    for label, row in zip(labels, matrix):
        out.writerow([label, *row.round(5)])
orders = np.array(list(permutations(range(8))))
scores = matrix[np.arange(8), orders].sum(axis=1)
info = dict(
    actual_sum=float(scores[0]),
    orders=len(orders),
    other_at_least_as_strong=int((scores[1:] >= scores[0]).sum()),
    next_highest=float(max(scores[1:])),
    reverse_sum=float(scores[-1]),
    individual_maxima=int((np.argmax(matrix, axis=1) == np.arange(8)).sum()),
)
print(info)
(HERE / "order.json").write_text(json.dumps(info, indent=2) + "\n")
