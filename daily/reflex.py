"""Fit a daily parallax template to Pinball, leaving the smooth sky motion free."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from astropy.time import Time
from astropy.coordinates import EarthLocation, get_body_barycentric_posvel

public = Path(__file__).resolve().parents[1] / "orbit"
sys.path.insert(0, str(public))
import fit

with (public / "positions.csv").open() as f:
    data = [r for r in csv.DictReader(f) if r["use"] == "fit"]
day = np.array([int(r["utc"][8:10]) for r in data])
times = Time([r["utc"] for r in data], scale="utc")
t = times.tdb.mjd
dt = t - (t.max() + t.min()) / 2
ra, dec = np.deg2rad([[float(r[k]) for r in data] for k in ["ra_deg", "dec_deg"]])
lon = np.deg2rad(204.52396)
loc = EarthLocation.from_geocentric(
    *(6378.137 * np.array([0.941711 * np.cos(lon), 0.941711 * np.sin(lon), 0.337239])),
    unit="km",
)
offset = loc.get_gcrs_posvel(times)[0].xyz.to_value("au").T
a, d = np.mean(ra), np.mean(dec)
center = np.array([np.cos(a) * np.cos(d), np.sin(a) * np.cos(d), np.sin(d)])
basis = np.array(
    [
        [-np.sin(a), np.cos(a), 0],
        [-np.cos(a) * np.sin(d), -np.sin(a) * np.sin(d), np.cos(d)],
    ]
)
rays = np.c_[np.cos(ra) * np.cos(dec), np.sin(ra) * np.cos(dec), np.sin(dec)]


def project(rays):
    return (rays @ basis.T) / (rays @ center)[:, None] * fit.ARCSEC


xy = project(rays)
# First-order tangent-plane shift for a target one au from the geocenter.
template = -(offset @ basis.T) * fit.ARCSEC + (offset @ center)[:, None] * xy


def regress(pos, degree, mask):
    design = np.polynomial.polynomial.polyvander(dt[mask], degree)

    def remove(v):
        return v[mask] - design @ np.linalg.lstsq(design, v[mask], rcond=None)[0]

    x = remove(template)
    y = remove(pos)
    q = np.sum(x * y) / np.sum(x * x)
    resid = y - q * x
    df = len(y) * 2 - 2 * (degree + 1) - 1
    se = np.sqrt(np.sum(resid**2) / df / np.sum(x * x))
    return (
        q,
        se,
        np.linalg.norm(x),
        np.sqrt((y * y).sum() / len(y)),
        np.sqrt((resid * resid).sum() / len(y)),
    )


all_rows = np.ones(len(t), bool)
with open("sensitivity.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "omit_day",
            "degree",
            "inverse_geocentric_au",
            "formal_se",
            "template_norm",
            "zero_rms",
            "free_rms",
        ]
    )
    for omit in [0, 16, 18, 20, 25]:
        for degree in (2, 3, 4, 5):
            if degree == 5 and omit:
                continue
            w.writerow([omit, degree, *regress(xy, degree, day != omit)])

with open("rates.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "march_day",
            "n",
            "hours",
            "east_arcsec_hr",
            "north_arcsec_hr",
            "east_rotation_at_12au",
            "east_rotation_at_23au",
        ]
    )
    for date in np.unique(day):
        use = day == date
        hours = dt[use] * 24

        def rate(v):
            return np.polyfit(hours, v[use], 1)[0]

        w.writerow(
            [
                date,
                sum(use),
                np.ptp(hours),
                *rate(xy),
                rate(template)[0] / 12,
                rate(template)[0] / 23,
            ]
        )

# At mid-arc the transverse heliocentric velocity cannot exceed escape speed.
mid = Time(t.mean() - dt.mean(), format="mjd", scale="tdb")
earth, ev = get_body_barycentric_posvel("earth", mid)
sun, sv = get_body_barycentric_posvel("sun", mid)
observer = (earth - sun).xyz.to_value("au")
speed = (ev - sv).xyz.to_value("au/day")
rho = np.arange(5.0, 35.0, 0.001)
design = np.polynomial.polynomial.polyvander(dt, 3)
coef = np.linalg.lstsq(design, xy, rcond=None)[0]
rot = np.linalg.lstsq(design, template, rcond=None)[0]
motion = (coef[1] - rot[1] / rho[:, None]) / fit.ARCSEC
v = speed @ basis.T + motion * rho[:, None]
r = np.linalg.norm(observer + rho[:, None] * center, axis=1)
allowed = np.sum(v * v, axis=1) < 2 * fit.MU / r
print("speed limits", min(r[allowed]), max(r[allowed]), coef[1] / 24)
Path("bound.json").write_text(
    json.dumps(
        dict(
            rate_arcsec_hr=(coef[1] / 24).tolist(),
            heliocentric_min=min(r[allowed]),
            heliocentric_max=max(r[allowed]),
        ),
        indent=2,
    )
    + "\n"
)

# Recovery of exact simulated tracks with and without observer rotation.
obs, sky, axes = fit.geometry(times, ra, dec)
with open("controls.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "heliocentric_au",
            "inverse_range",
            "degree",
            "rotating_q",
            "geocenter_q",
            "se_noiseless",
            "expected_rotating_rms_delta_arcsec",
        ]
    )
    for radius in [12.25, 13.33, 18.0, 24.25]:
        sol, _, pred = fit.fit(t, obs, sky, axes, all_rows, fixed=radius)
        q0 = 1 / np.linalg.norm(np.array(sol["state"][:3]) - obs[0] + offset[0])
        geo = fit.predict(np.array(sol["state"]), t - t[0], obs - offset, True)
        for deg in [2, 3, 4, 5]:
            q, se, norm, *_ = regress(project(pred), deg, all_rows)
            g = regress(project(geo), deg, all_rows)[0]
            w.writerow([radius, q0, deg, q, g, se, norm * q0 / np.sqrt(len(t))])

# Vary the choice of grouped or individual positions, and allow a constant nightly catalog offset.
endpoints = json.loads(Path("endpoints.json").read_text())
with open("reductions.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "replace_by_paired_endpoints",
            "n",
            "night_offsets",
            "inverse_au",
            "formal_se",
            "template_norm",
            "formal_se_at_0.10_arcsec",
            "control_13.33au",
        ]
    )
    for replace in [[], [16], [18], [25], [16, 18, 25]]:
        records = [
            (r["utc"], float(r["ra_deg"]), float(r["dec_deg"]))
            for r in data
            if int(r["utc"][8:10]) not in replace
        ]
        for date in replace:
            records.extend(
                (r["utc"], *r["radec"]) for r in endpoints[str(date)]["positions"]
            )
        records.sort()
        utc, alpha, delta = zip(*records)
        tt = Time(utc, scale="utc")
        station = loc.get_gcrs_posvel(tt)[0].xyz.to_value("au").T
        observer, directions, tangent = fit.geometry(tt, *np.deg2rad([alpha, delta]))
        truth = fit.fit(
            tt.tdb.mjd,
            observer,
            directions,
            tangent,
            np.ones(len(tt), bool),
            fixed=13.33,
        )[2]
        actual = project(directions)
        basis_shift = (
            -(station @ basis.T) * fit.ARCSEC + (station @ center)[:, None] * actual
        )
        for offsets in (False, True):
            design = np.polynomial.polynomial.polyvander(tt.tdb.mjd - mid.mjd, 3)
            if offsets:
                night = np.array([int(u[8:10]) for u in utc])
                design = np.c_[design, night == 18, night == 20, night == 25]

            def detrend(v):
                return v - design @ np.linalg.lstsq(design, v, rcond=None)[0]

            shift = detrend(basis_shift)
            n = np.linalg.norm(shift)
            q = np.sum(shift * detrend(actual)) / n**2
            resid = detrend(actual) - q * shift
            dof = 2 * (len(tt) - design.shape[1]) - 1
            control = np.sum(shift * detrend(project(truth))) / n**2
            w.writerow(
                [
                    "+".join(map(str, replace)) or "none",
                    len(tt),
                    offsets,
                    q,
                    np.linalg.norm(resid) / n / np.sqrt(dof),
                    n,
                    0.1 / n,
                    control,
                ]
            )

# Illustrative independent 0.10 arcsec measurement errors and common per-night offsets.
with open("calibration.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "per_coordinate_arcsec",
            "per_night_arcsec",
            "inverse_au",
            "formal_se",
            "far_model_z",
        ]
    )
    design = np.polynomial.polynomial.polyvander(dt, 3)
    for noise in (0.10, 0.15):
        for shared in (0, 0.05, 0.10, 0.2, 0.5, 1.0, 5.0):
            cov = noise**2 * np.eye(len(day)) + shared**2 * (day[:, None] == day)
            weight = np.linalg.inv(np.linalg.cholesky(cov))

            def whiten(v):
                mat = weight @ design
                return (
                    weight @ v - mat @ np.linalg.lstsq(mat, weight @ v, rcond=None)[0]
                )

            x = whiten(template)
            q = np.sum(x * whiten(xy)) / np.sum(x * x)
            se = 1 / np.linalg.norm(x)
            w.writerow([noise, shared, q, se, (q - 0.04301) / se])

# Plot only the component left after fitting a smooth geocentric path.
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt


def residual(v):
    return v - design @ np.linalg.lstsq(design, v, rcond=None)[0]


x = residual(template)
y = residual(xy)
q = np.sum(x * y) / np.sum(x * x)
fig, (left, right) = plt.subplots(
    1, 2, figsize=(11, 4.5), layout="constrained", width_ratios=[1.5, 1]
)
for date, color in zip(np.unique(day), ["#067d76", "#bf6753", "#7160ac", "#3a6385"]):
    use = day == date
    left.scatter(x[use, 0], y[use, 0], s=50, color=color, label=f"March {date}")
u = np.linspace(-2.75, 2.75, 100)
left.plot(u, u * q, color="#1c2f46", lw=2, label="Best joint slope")
left.plot(u, u * 0.04301, color="#808080", ls="--", label="24.25 au trial")
left.set(
    xlabel="Expected eastward shift at 1 au (arcseconds)",
    ylabel="Measured eastward shift (arcseconds)",
    title="Daily motion after removing the smooth path",
)
left.legend(ncol=2, fontsize=8, frameon=False)
table = np.genfromtxt("sensitivity.csv", delimiter=",", names=True)
rows = table[table["degree"] == 3]
right.errorbar(
    rows["inverse_geocentric_au"],
    np.arange(5),
    xerr=rows["formal_se"],
    marker="o",
    ls="",
    color="#1c2f46",
    capsize=4,
)
right.axvline(0.04301, ls="--", color="#808080")
right.axvline(0.08108, color="#067d76", ls=":")
right.set(
    yticks=np.arange(5),
    yticklabels=["All nights", "Omit 16", "Omit 18", "Omit 20", "Omit 25"],
    xlabel="Inverse distance from Earth (1/au)",
    title="How stable is the slope?",
    ylim=(4.6, -0.6),
)
for ax in (left, right):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.13)
fig.savefig("rotation.png", dpi=155)
