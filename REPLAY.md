# Pinball · Check the proposed fourth night

[Return to the evidence](README.md)

## Check the saved evidence

From the repository root, use Python 3.13. Installing the [requirements](requirements.txt) needs network access. The verification runs offline.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
```

Expect 15 positions on four nights and 0.1381″ RMS. The check verifies [file hashes](SHA256SUMS), recomputes the exposure ordering and checks the saved residuals.

## Which positions count

I propose that three isolated Subaru/COIAS tracklets (short sequences of positions), H376397 (18 March 2015), H414940 (20 March) and H414949 (25 March), belong to one outer-Solar-System object. A heliocentric orbit fitted to those eight positions predicted a path on 16 March 2015, and eight Hyper Suprime-Cam z-band exposures show a faint source moving along it for 152 minutes.

- **Primary fit:** 15 positions on four nights, the eight MPC positions plus seven centroids I measured on 16 March. The root mean square (RMS) position error is 0.138″ and the largest residual is 0.277″.
- **Extended fit:** 19 positions, adding my centroids from extra visits 23754 and 23854 (18 March) and 25950 and 25974 (25 March). The RMS residual is 0.131″.
- **Distance:** heliocentric distances of about 12–24 au fit equally well. From 12.25 to 23 au the RMS changes by less than 0.02″, and both limits come from requiring a bound orbit. Diurnal parallax weakly favors the near end, about 13 au.
- **22 March:** one exposure (visit 25046) shows a source 0.31″ from the four-night prediction, which I keep out of every fit.

![Eight Subaru views of the moving source above a separate 22 March comparison](photometry/march.png)

*Subaru Telescope / NAOJ, HSC-SSP PDR3 Wide. Gold circles mark predictions; the lower panels show the 22 March exposure.*

## 16 March recovery

Of the 40,320 ways to assign the eight usable exposures to the eight predicted positions, the chronological order gives the highest total score, and seven exposures peak at their own position.

![The diagonal shows the response at each exposure's own predicted position](photometry/order.png)

The test shows motion but gives no false-alarm probability, because I chose the field from the earlier reports and the exposures share a background. None of 136 control paths matches the target at the original forecast. In the wider search over trial orbits, one control, driven by a single bright frame, matches or exceeds it, which fails a criterion in my [test plan](photometry/plan.md). [Tests and controls](photometry/README.md)

When I let each of the 40,319 wrong time orders search 81 paths and 13 shifts, 13 reached the chronological score at the original forecast. None reached the optimized chronological score. [How the test works](REVIEW.md)

## Distance tests

In the [distance plot](distance.png), planet labels mark approximate orbital radii ([figure script](distance.py)). Best fits below about 19.6 au are prograde, and best fits beyond it are retrograde ([direction tests](direction/README.md)). [Diurnal parallax](daily/README.md) gives 0.0844 ± 0.0189 au⁻¹ in inverse geocentric distance, which favors the prograde solutions, but errors shared within a night can weaken that result. A 29 March exposure and two extra 20 March visits add no secure positions.

## Folders

| Folder | Contents |
|---|---|
| [orbit/](orbit/README.md) | The 15-position primary fit, distance scan and withheld-night tests |
| [photometry/](photometry/README.md) | The 16 March detection: forecast, image scores, controls and ordering test |
| [centroids/](centroids/README.md) | 16 March and 22 March centroid measurements |
| [extension/](extension/README.md) | The four extra positions, the 19-position fit and the 22 March search |
| [daily/](daily/README.md) | Diurnal parallax constraint on distance |
| [direction/](direction/README.md) | Prograde and retrograde solutions, and the 29 March search |
| [contrast/](contrast/README.md) | The two extra 20 March visits |
| [identity/](identity/README.md) | MPC records, known-object screens, credits and the earlier-linkage search |

## Reproduce

After setup, run `python orbit/fit.py` to refit the orbit. Add `--output my-fit` to save the results separately. Run `python photometry/replay.py` to repeat just the ordering test.

To remeasure from the images, [request the Subaru cutouts](photometry/README.md#replay-from-the-images). Please report discrepancies or earlier identifications as GitHub issues, citing exposure IDs.

## Rebuild the figure

The [figure script](guide/plot.py) reads [primary](astrometry/primary.psv) and [extended](astrometry/extended.psv) rows grouped by UTC date..

```sh
python -I guide/plot.py /tmp/review.png
```
