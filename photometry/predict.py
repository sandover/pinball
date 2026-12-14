"""Check the frozen positions against the pre-recovery heliocentric states."""

import numpy as np
from astropy.coordinates import EarthLocation, get_body_barycentric
from astropy.time import Time
from astropy.utils import iers
from scipy.integrate import solve_ivp

from replay import table

iers.conf.auto_download = False
MU = 0.0002959122082855911  # AU^3/day^2
LIGHT_SPEED = 173.14463267  # AU/day


def observer(t):
    # MPC T09 observatory constants, longitude east and parallax constants.
    lon = np.deg2rad(204.52396)
    xyz = 6378.137 * np.array([0.941711 * np.cos(lon), 0.941711 * np.sin(lon), 0.337239])
    site = EarthLocation.from_geocentric(*xyz, unit="km")
    earth = get_body_barycentric("earth", t) - get_body_barycentric("sun", t)
    return (earth.xyz + site.get_gcrs_posvel(t)[0].xyz).to_value("au").T


def project(state, dt, site):
    def derivative(_, x):
        p = x[:3]
        return np.r_[x[3:], -MU * p / np.linalg.norm(p) ** 3]

    def path(stop):
        solution = solve_ivp(derivative, (0, stop), state, dense_output=True,
                             rtol=2e-10, atol=2e-12)
        if not solution.success:
            raise RuntimeError(solution.message)
        return solution.sol

    before = path(dt.min() - 0.5)
    after = path(dt.max())
    emitted = dt.copy()
    position = np.empty_like(site)
    for _ in range(3):
        early = emitted < 0
        position[early] = before(emitted[early])[:3].T
        position[~early] = after(emitted[~early])[:3].T
        ray = position - site
        distance = np.linalg.norm(ray, axis=1)
        emitted = dt - distance / LIGHT_SPEED
    x, y, z = (ray / distance[:, None]).T
    return np.c_[np.degrees(np.arctan2(y, x)) % 360, np.degrees(np.arcsin(z))]


def check():
    detectors = table("detectors.csv")
    times = Time([r["utc"] for r in detectors], scale="utc")
    site = observer(times)
    trials = table("trials.csv")
    positions = table("tracks.csv")
    assert len(positions) == len(trials) * len(detectors) == 2835
    expected = {(r["visit"], r["radius_au"]): [float(r["ra"]), float(r["dec"])]
                for r in positions}
    worst = 0
    for trial in trials:
        state = np.array([float(trial[k]) for k in ("x", "y", "z", "vx", "vy", "vz")])
        coords = project(state, times.tdb.mjd - float(trial["epoch_tdb_mjd"]), site)
        target = [expected[r["visit"], trial["radius_au"]] for r in detectors]
        worst = max(worst, np.linalg.norm(coords - target, axis=1).max() * 3600)
    print(f"{len(positions):,} positions, largest discrepancy {worst:.6f} arcsec.")
    assert worst < 0.001


if __name__ == "__main__":
    check()
