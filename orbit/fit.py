"""Replay Pinball's short-arc fit offline. The last row tests March 22 separately."""

import csv
import json
from pathlib import Path

import numpy as np
from astropy.coordinates import EarthLocation, get_body_barycentric_posvel
from astropy.time import Time
from astropy.utils import iers
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent
ARCSEC = 206264.806247
MU = 0.0002959122082855911  # Solar GM in au^3/day^2
C = 173.14463267  # au/day
iers.conf.auto_download = False


def catalog_position(line):
    """Decode an 80-column MPC optical observation, retaining the declination sign."""
    assert len(line) == 80 and line[-3:] == "T09"
    year, month, day = line[15:32].split()
    date = Time(f"{year}-{month}-{int(float(day)):02d}", scale="utc")
    h, m, s = map(float, line[32:44].split())
    ra = 15 * (h + m / 60 + s / 3600)
    d, m, s = map(float, line[45:56].split())
    dec = (d + m / 60 + s / 3600) * (-1 if line[44] == "-" else 1)
    return line[:12].strip(), date.mjd + float(day) % 1, ra, dec


def image_positions(file):
    with (ROOT / file).open() as f:
        return [
            (
                r["visit"],
                Time(r["utc"], scale="utc").mjd,
                float(r["ra"]),
                float(r["dec"]),
            )
            for r in csv.DictReader(f)
            if r.get("edge_of_fit", "False") == "False"
        ]


def geometry(times, ra, dec):
    """Sun-relative observatory coordinates and sightlines in equatorial axes."""
    lon = np.deg2rad(204.52396)  # MPC station T09
    site = EarthLocation.from_geocentric(
        *(
            6378.137
            * np.array([0.941711 * np.cos(lon), 0.941711 * np.sin(lon), 0.337239])
        ),
        unit="km",
    )
    earth, _ = get_body_barycentric_posvel("earth", times)
    sun, _ = get_body_barycentric_posvel("sun", times)
    obs = (earth - sun).xyz.to_value("au").T + site.get_gcrs_posvel(times)[
        0
    ].xyz.to_value("au").T
    x, y = np.cos(ra), np.sin(ra)
    a, b = np.cos(dec), np.sin(dec)
    sky = np.c_[x * a, y * a, b]
    axes = np.stack([np.c_[-y, x, np.zeros_like(y)], np.c_[-x * b, -y * b, a]], axis=1)
    return obs, sky, axes


def position(site, ray, radius):
    dot = site @ ray
    return site + (np.sqrt(radius**2 - site @ site + dot**2) - dot) * ray


def predict(state, dt, obs, exact):
    """Iterate light time, using a fast cubic during fitting and integration for scoring."""
    r, v = state[:3], state[3:]
    if exact:

        def derivative(_, y):
            return np.r_[y[3:], -MU * y[:3] / np.linalg.norm(y[:3]) ** 3]

        back = solve_ivp(
            derivative,
            (0, dt.min() - 2),
            state,
            dense_output=True,
            rtol=2e-10,
            atol=2e-12,
        )
        forward = solve_ivp(
            derivative,
            (0, dt.max() + 0.1),
            state,
            dense_output=True,
            rtol=2e-10,
            atol=2e-12,
        )
        assert back.success and forward.success
    else:
        radius = np.linalg.norm(r)
        acceleration = -MU * r / radius**3
        jerk = -MU * (v - 3 * r * (r @ v) / radius**2) / radius**3
    tau = dt
    for _ in range(3):
        if exact:
            pos = np.empty_like(obs)
            for use, trajectory in ((tau < 0, back), (tau >= 0, forward)):
                if use.any():
                    pos[use] = trajectory.sol(tau[use])[:3].T
        else:
            t = tau[:, None]
            pos = r + v * t + 0.5 * acceleration * t**2 + jerk * t**3 / 6
        line = pos - obs
        distance = np.linalg.norm(line, axis=1)
        tau = dt - distance / C
    return line / distance[:, None]


def fit(times, obs, sky, axes, use, fixed=None):
    start, last = np.flatnonzero(use)[[0, -1]]
    dt = times - times[start]
    ref = sky[start]

    def initial(radius):
        first = position(obs[start], ref, radius)
        final = position(obs[last], sky[last], radius)
        speed = (final - first) / dt[last] / np.sqrt(2 * MU / radius)
        speed /= max(1, np.linalg.norm(speed) / 0.97)
        if fixed is not None:
            azimuth = np.arctan2(speed[1], speed[0])
            elevation = np.arctan2(speed[2], np.hypot(*speed[:2]))
            return np.r_[0.0, 0.0, azimuth, elevation, np.linalg.norm(speed)]
        return np.r_[0.0, 0.0, speed / np.sqrt(1 - speed @ speed)]

    def state(q):
        radius = q[5] if fixed is None else fixed
        ray = ref + q[:2] @ axes[start] / ARCSEC
        r = position(obs[start], ray / np.linalg.norm(ray), radius)
        v = q[2:5]
        if fixed is None:
            return np.r_[r, v * np.sqrt(2 * MU / radius) / np.sqrt(1 + v @ v)]
        else:
            az, el, fraction = v
            frac = fraction * np.array(
                [np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)]
            )
        return np.r_[r, frac * np.sqrt(2 * MU / radius)]

    def residual(q):
        return (
            (predict(state(q), dt[use], obs[use], False) - sky[use]) * ARCSEC
        ).ravel()

    if fixed is None:
        guesses = [np.r_[initial(r), r] for r in (12.25, 14, 16, 18, 20, 22, 24)]
        bounds = ([-180, -180, -8, -8, -8, 7], [180, 180, 8, 8, 8, 200])
    else:
        guesses = [initial(fixed)]
        bounds = (
            [-180, -180, -np.inf, -np.inf, 0],
            [180, 180, np.inf, np.inf, 1 - 1e-8],
        )
    trials = [
        least_squares(
            residual,
            g,
            bounds=bounds,
            x_scale=[5, 5, 1, 1, 1, 15][: len(g)],
            max_nfev=1200,
            ftol=1e-7,
            xtol=1e-7,
        )
        for g in guesses
    ]
    trial = min(trials, key=lambda q: q.cost)
    result = state(trial.x)
    rays = predict(result, dt, obs, True)
    errors = np.linalg.norm(rays - sky, axis=1) * ARCSEC
    return (
        dict(
            epoch_mjd_tdb=times[start],
            state=result.tolist(),
            radius_au=np.linalg.norm(result[:3]),
            rms_arcsec=np.sqrt(np.mean(errors[use] ** 2)),
            max_arcsec=max(errors[use]),
            converged=bool(trial.success),
        ),
        errors,
        rays,
    )


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        help="New directory for fit tables. By default only check and print.",
    )
    options = parser.parse_args()
    from tempfile import TemporaryDirectory

    scratch = TemporaryDirectory()
    output = options.output or Path(scratch.name)
    if options.output:
        output.mkdir(parents=True, exist_ok=False)
    old = [
        catalog_position(r["obs80"])
        for r in json.loads((ROOT / "original.json").read_text())
    ]
    fresh = image_positions("single.csv")
    extra = image_positions("march22.csv")
    assert (len(old), len(fresh), len(extra)) == (8, 7, 1)
    ids, mjd, ra, dec = zip(*sorted(old + fresh + extra, key=lambda r: r[1]))
    times = Time(mjd, format="mjd", scale="utc")
    obs, sky, axes = geometry(times, *np.deg2rad([ra, dec]))
    args = times.tdb.mjd, obs, sky, axes
    days = np.array([int(t[8:10]) for t in times.isot])
    primary = days != 22
    summary, err, rays = fit(*args, primary)
    a, b, c = rays[~primary][0]
    summary["march22"] = dict(
        predicted_ra_deg=np.degrees(np.arctan2(b, a)) % 360,
        predicted_dec_deg=np.degrees(np.arcsin(c)),
        error_arcsec=err[~primary][0],
    )
    summary["leave_out"] = {}
    misses = np.full_like(err, np.nan)
    for day in np.unique(days[primary]):
        subset = primary & (days != day)
        hold, errors, _ = fit(*args, subset)
        misses[days == day] = errors[days == day]
        summary["leave_out"][str(day)] = dict(
            trained_rms_arcsec=hold["rms_arcsec"],
            radius_au=hold["radius_au"],
            max_prediction_error_arcsec=max(errors[days == day]),
        )
    with (output / "positions.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "report_or_visit",
                "utc",
                "ra_deg",
                "dec_deg",
                "use",
                "four_night_error_arcsec",
                "omit_night_error_arcsec",
            ]
        )
        for i in range(len(ids)):
            w.writerow(
                [
                    ids[i],
                    times.isot[i],
                    ra[i],
                    dec[i],
                    "fit" if primary[i] else "check",
                    round(err[i], 5),
                    round(misses[i], 5) if primary[i] else "",
                ]
            )
    grid = []
    with (output / "profile.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["radius_au", "rms_arcsec", "optimizer_converged"])
        for radius in np.arange(10.0, 27.01, 0.25):
            row, _, _ = fit(*args, primary, fixed=radius)
            w.writerow([radius, round(row["rms_arcsec"], 6), row["converged"]])
            if row["rms_arcsec"] <= 0.25:
                grid.append(radius)
    summary["sampled_interval_au_at_0_25_arcsec"] = [min(grid), max(grid)]
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    expected = json.loads((ROOT / "summary.json").read_text())
    assert summary["converged"]
    np.testing.assert_allclose(
        summary["rms_arcsec"], expected["rms_arcsec"], atol=1e-4, rtol=0
    )
    assert (
        summary["sampled_interval_au_at_0_25_arcsec"]
        == expected["sampled_interval_au_at_0_25_arcsec"]
    )
    with (ROOT / "positions.csv").open() as f, (output / "positions.csv").open() as g:
        for a, b in zip(csv.DictReader(f), csv.DictReader(g), strict=True):
            assert (a["report_or_visit"], a["utc"], a["use"]) == (
                b["report_or_visit"],
                b["utc"],
                b["use"],
            )
            np.testing.assert_allclose(
                [float(a[k]) for k in ("ra_deg", "dec_deg")],
                [float(b[k]) for k in ("ra_deg", "dec_deg")],
                atol=1e-8,
                rtol=0,
            )
    print(json.dumps(summary, indent=2))
    scratch.cleanup()


if __name__ == "__main__":
    main()
