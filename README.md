# Pinball · A proposed four-night linkage of a faint Centaur candidate

**Brandon Harvey · 14 December 2026 · Proposed linkage, open for independent review**

Three short sequences of Subaru measurements predicted where to look two days earlier. Eight exposures on March 16 show a faint source moving about 21″ in 152 minutes. The four nights constrain its path across the sky much better than its distance from the Sun.

**Why the fourth night remains provisional.** One of 136 nearby comparison paths beat the candidate when I optimized the orbit and position. That fails my original acceptance rule. [Compare the exposures](REVIEW.md#which-frame-drives-the-comparison). Eight frames support the timing test. Seven centers enter the 15-position fit. Four extra measurements on existing nights bring the extended fit to 19.

![Eight Subaru exposures in time order with circles on the predicted path](photometry/prediction.gif)

*The yellow ring follows the prediction from March 18, 20 and 25. The sky stays fixed. Each frame shows a score map after subtraction of the common background, with north up and east left. Exposure spacing varies.* [Watch without rings](photometry/blink.gif) · [Static sequence](photometry/march.png)

[Download fit positions](astrometry/primary.psv) · [Check the evidence](REVIEW.md) · [Plan a follow-up](FOLLOWUP.md)

## Independent verification

Use Python 3.13 from the repository root. After installation the check runs offline.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
```

Under a second. Expect 15 positions on four nights, RMS 0.1381″. The check recomputes the ordering and checks saved residuals. Run `python orbit/fit.py` for a fresh fit and numerical comparison. Add `--output my-fit` to save the tables in a new directory. Timings come from one local run. The check verifies [input hashes](SHA256SUMS) and leaves the original detector measurements untouched.

## Observations and orbit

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

## Distance and direction

![Trial distance and fit RMS, with Saturn, Uranus and Neptune for scale](distance.png)

Planet labels mark approximate orbital radii ([figure script](distance.py)). Best fits below about 19.6 au are prograde, and best fits beyond it are retrograde ([direction tests](direction/README.md)). [Diurnal parallax](daily/README.md) gives 0.0844 ± 0.0189 au⁻¹ in inverse geocentric distance, which favors the prograde solutions, but errors shared within a night can weaken that result. A 29 March exposure and two extra 20 March visits add no secure positions.

## Status and credit

On 14 December 2026 the Minor Planet Center (MPC) listed all eight original positions as isolated, with no designation ([snapshot](identity/status.json)), though another team may already have linked them. COIAS contributors measured and reported those positions from Subaru images. My contribution is the proposed linkage, the 16 March recovery and this analysis, with help from OpenAI Codex on archive searches, software, tests and drafting. I have not submitted the new positions to the MPC and claim no designation or discovery credit. Please cite [this release](CITATION.cff) and [credit the original sources](identity/README.md). [Timeline](TIMELINE.md)

The [independent fit files and artificial-source tests](REVIEW.md) include estimates of random position errors. Shared calibration errors remain open.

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

From the repository root, with Python 3.13. The first two commands need only the standard library.

```sh
python photometry/replay.py
python verify.py
python -m pip install -r requirements.txt
python orbit/fit.py
```

To remeasure from the images, [request the Subaru cutouts](photometry/README.md#replay-from-the-images). Please report discrepancies or earlier identifications as GitHub issues, citing exposure IDs.

## Credit and reuse

Please [cite Brandon Harvey](CITATION.cff) for the proposed three-tracklet linkage and fourth-night recovery. Credit the original observers, reporting teams and data providers separately.

© 2026 Brandon Harvey. I license my code under [MIT](LICENSE) and my original text, figures and tables under [CC BY 4.0](LICENSE-CC-BY-4.0.txt). When sharing that content, credit me, link to [this repository](https://github.com/sandover/pinball) and the [license](https://creativecommons.org/licenses/by/4.0/), and indicate any changes. Third-party images, catalog records and other source materials retain their own terms.
