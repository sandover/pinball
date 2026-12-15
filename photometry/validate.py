"""Inspect the March 16 candidate in independent halves and using controls."""

import sys
import warnings

import numpy as np

from measure import (
    combine,
    controls,
    filtered,
    load,
    sample,
    search,
    tracks,
    write,
)

warnings.filterwarnings("ignore", category=RuntimeWarning)


def test(label, group, cap=None):
    z = filtered(group)
    xy = np.array([g["xy"] for g in group])
    offset = np.vstack([[0, 0], controls])
    positions = (
        xy[:, None, :, None, :]
        + offset[None, :, None, None, :]
        + search[None, None, None, :, :]
    )
    v = sample(z, positions)
    raw = combine(np.clip(v, -cap, cap) if cap else v)
    q = raw[1:, 0, len(search) // 2]
    base = np.nanmedian(q)
    sd = 1.4826 * np.nanmedian(abs(q - base))
    score = (raw - base) / sd
    peaks = np.nanmax(score, axis=(1, 2))
    nominal = score[:, 0, len(search) // 2]
    k, l = np.unravel_index(np.nanargmax(score[0]), score[0].shape)
    if label == "all":
        rows = []
        for j in np.where(np.isfinite(peaks))[0]:
            a, b = np.unravel_index(np.nanargmax(score[j]), score[j].shape)
            vals = v[:, j, a, b]
            rows.append(
                dict(
                    dx=offset[j, 0],
                    dy=offset[j, 1],
                    nominal=round(nominal[j], 3),
                    peak=round(peaks[j], 3),
                    n_positive=np.sum(vals > 0),
                    largest_vote=round(np.nanmax(vals), 3),
                    lowest_vote=round(np.nanmin(vals), 3),
                )
            )
        write("controls16.csv", rows)
        comparison = []
        for label2, j in (
            ("candidate", 0),
            ("highest_control", 1 + np.nanargmax(peaks[1:])),
        ):
            a, b = np.unravel_index(np.nanargmax(score[j]), score[j].shape)
            for frame, vote in zip(group, v[:, j, a, b]):
                comparison.append(
                    dict(
                        path=label2,
                        visit=frame["info"]["visit"],
                        dx=offset[j, 0],
                        dy=offset[j, 1],
                        trial=a,
                        shift_x=search[b, 0],
                        shift_y=search[b, 1],
                        vote=round(vote, 3) if np.isfinite(vote) else "",
                    )
                )
        write("comparison.csv", comparison)
    return dict(
        test=label,
        visits=" ".join(str(g["info"]["visit"]) for g in group),
        center=round(nominal[0], 3),
        center_controls_as_high=np.sum(nominal[1:] >= nominal[0]),
        center_controls=np.sum(np.isfinite(nominal[1:])),
        peak=round(peaks[0], 3),
        peak_controls_as_high=np.sum(peaks[1:] >= peaks[0]),
        peak_controls=np.sum(np.isfinite(peaks[1:])),
        au=tracks[group[0]["info"]["visit"]][k][0],
        dx=search[l, 0],
        dy=search[l, 1],
    )


if __name__ == "__main__":
    days = load(sys.argv[1])
    group = days["16"]
    keep = [g for g in group if g["info"]["visit"] != 23170]
    outputs = [
        test("all", group),
        test("cap4", group, 4),
        test("first_half", keep[:4]),
        test("second_half", keep[4:]),
        test("odd", keep[::2]),
        test("even", keep[1::2]),
    ]
    for day in ("18", "25"):
        subset = [g for g in days[day] if not g["info"]["known"]]
        outputs.append(test("extra" + day, subset))
    write("validation.csv", outputs)
