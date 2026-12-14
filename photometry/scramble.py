"""Reassign exposure times, then search all 81 paths and 13 shifts again."""

import sys
from itertools import permutations
import numpy as np
from measure import load, filtered, search, sample, combine, HERE


def build(path):
    group = [g for g in load(path)["16"] if g["info"]["visit"] != 23170]
    z = filtered(group)
    xy = np.array([g["xy"] for g in group])
    positions = xy[:, :, None, :] + search
    cube = sample(z, np.broadcast_to(positions, (8, *positions.shape)))
    np.save(HERE / "votes.npy", cube.astype("f4"), allow_pickle=False)


if len(sys.argv) > 1:
    build(sys.argv[1])
cube = np.load(HERE / "votes.npy")
assert cube.shape == (8, 8, 81, 13)
order = np.arange(8)
perms = np.array(list(permutations(order)))[1:]


def scores(indices):
    values = cube[order[:, None], indices.T]
    z = combine(values)
    return z[:, 0, 6], np.nanmax(z, axis=(1, 2))


nominal, peak = scores(order[None, :])
runs = [scores(chunk) for chunk in np.array_split(perms, 400)]
a, b = np.hstack(runs)
print("target fixed and optimized", nominal[0], peak[0])
print(
    "permutations",
    len(a),
    "fixed >= fixed",
    sum(a >= nominal[0]),
    "optimized >= fixed",
    sum(b >= nominal[0]),
    "optimized >= optimized",
    sum(b >= peak[0]),
)
assert (sum(a >= nominal[0]), sum(b >= nominal[0]), sum(b >= peak[0])) == (0, 13, 0)
