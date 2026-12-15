"""Cross-check the saved observations, archive measurements and orbit offline."""

import hashlib


import csv
import json
import math
from pathlib import Path

here = Path(__file__).resolve().parent


def rows(file):
    with (here / file).open() as source:
        return list(csv.DictReader(source))


def record(file):
    return json.loads((here / file).read_text())


def verify():
    raw = rows("centroids/measured.csv")
    assert raw == rows("orbit/single.csv")
    kept = {r["visit"]: r for r in raw if r["edge_of_fit"] == "False"}
    assert len(raw) == 8 and len(kept) == 7
    positions = rows("orbit/positions.csv")
    fit = [r for r in positions if r["use"] == "fit"]
    assert len(fit) == 15
    for visit, row in kept.items():
        (match,) = [r for r in fit if r["report_or_visit"] == visit]
        assert match["utc"] == row["utc"]
        for key in ("ra", "dec"):
            assert abs(float(match[key + "_deg"]) - float(row[key])) < 1e-8
    (check,) = [r for r in positions if r["use"] == "check"]
    late = record("centroids/check22.json")
    assert check["utc"] == late["utc"]
    for key, angle in zip(("ra_deg", "dec_deg"), late["observations"][0][1:]):
        assert abs(float(check[key]) - angle) < 1e-8
    rms = math.sqrt(
        sum(float(r["four_night_error_arcsec"]) ** 2 for r in fit) / len(fit)
    )
    summary = record("orbit/summary.json")
    assert summary["converged"] and abs(rms - summary["rms_arcsec"]) < 1e-5
    assert all(
        r["status"] == "I" and r["iau_desig"] is None
        for r in record("orbit/original.json")
    )
    print(
        f"{len(fit)} positions on four nights, RMS {rms:.4f} arcseconds. March 22 excluded."
    )


if __name__ == "__main__":
    import subprocess, sys

    for line in Path("SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed input: {name}")
    verify()
    subprocess.run([sys.executable, "photometry/replay.py"], check=True)

    from check_tables import check as check_exports
    check_exports()
