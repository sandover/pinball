"""Check the published timing and controls offline, or rebuild from Subaru warps."""

import argparse
import csv
from itertools import permutations
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def table(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f))


def rank(matrix):
    totals = [
        sum(row[j] for row, j in zip(matrix, assignment))
        for assignment in permutations(range(len(matrix)))
    ]
    return {
        "orders": len(totals),
        "actual_sum": totals[0],
        "next_highest": max(totals[1:]),
        "reverse_sum": totals[-1],
        "other_at_least_as_strong": sum(t >= totals[0] for t in totals[1:]),
        "individual_maxima": sum(row[i] == max(row) for i, row in enumerate(matrix)),
    }


def verify():
    rows = table("order.csv")
    labels = [r["frame/predicted"] for r in rows]
    assert len(rows) == len(set(labels)) == 8
    matrix = [[float(r[t]) for t in labels] for r in rows]
    expected = json.loads((HERE / "order.json").read_text())
    measured = rank(matrix)
    for field, value in measured.items():
        # Each of eight entries may differ from the native result by 0.000005.
        assert abs(value - expected[field]) <= 0.000041, field
    print(f"Chronological order wins among {measured['orders']:,} assignments.")
    print(f"Sum {measured['actual_sum']:.3f}, runner-up {measured['next_highest']:.3f}, "
          f"reverse {measured['reverse_sum']:.3f}.")
    controls = table("controls16.csv")
    target = next(r for r in controls if r["dx"] == r["dy"] == "0")
    controls.remove(target)
    assert len(controls) == 136
    for column, count in [("nominal", 0), ("peak", 1)]:
        high = sum(float(r[column]) >= float(target[column]) for r in controls)
        assert high == count
        print(f"{column}: {target[column]}, {high} of {len(controls)} controls as high.")


def rebuild(archive):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        scripts = ["measure.py", "validate.py", "order.py", "crossnight.py", "plot.py"]
        for file in scripts + ["tracks.csv", "detectors.csv"]:
            (folder / file).write_bytes((HERE / file).read_bytes())
        for script in scripts:
            subprocess.run([sys.executable, script, str(archive.resolve())], cwd=folder, check=True)
        tables = ["summary.csv", "frames.csv", "validation.csv", "controls16.csv",
                  "order.csv", "order.json", "crossnight.csv", "comparison.csv"]
        for name in tables:
            if (folder / name).read_text() != (HERE / name).read_text():
                raise ValueError(f"{name} differs. Run {scripts} in a scratch copy to inspect.")
        print("All eight image measurement files match.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path)
    args = parser.parse_args()
    verify()
    if args.archive:
        rebuild(args.archive)
