# Pinball · A proposed four-night linkage of a faint Centaur candidate

**Brandon Harvey · 14 December 2026 · Proposed linkage, open for independent review**

**Three reported nights predict a possible fourth on March 16, 2015.** Eight Subaru exposures show a faint source moving about 21″ in 152 minutes. One of 136 nearby comparison paths beat the candidate after optimization. This failed the original acceptance rule, so March 16 remains provisional.

[Download fit positions](astrometry/primary.psv) · [Check the evidence](REVIEW.md) · [Plan a follow-up](FOLLOWUP.md)

![Eight Subaru exposures in time order with circles on the predicted path](photometry/prediction.gif)

*The yellow ring follows the prediction from March 18, 20 and 25. The sky stays fixed. Each frame shows a score map after subtraction of the common background, with north up and east left. Exposure spacing varies.* [Watch without rings](photometry/blink.gif) · [Static sequence](photometry/march.png)

## Observations and orbit

COIAS contributors reported eight positions under H376397, H414940 and H414949. Those observations on March 18, 20 and 25 predicted the earlier path.

| Fit | Measurements | RMS error |
|---|---|---:|
| [Primary](astrometry/primary.psv) | Eight reported positions plus seven March 16 centers | 0.138″ |
| [Extended](astrometry/extended.psv) | Four extra centers on March 18 and 25 | 0.131″ |

![Both fits use seven March 16 centers. The extended fit adds two centers on March 18 and two on March 25.](guide/result.png)

[Figure data and code](REPLAY.md#rebuild-the-figure)

[Compare individual exposures](REPLAY.md#which-positions-count). The single [March 22 measurement](astrometry/excluded.psv) stays out of both fits.

## 16 March recovery

Of the 40,320 ways to assign the eight usable exposures to the eight predicted positions, the chronological order gives the highest total score, and seven exposures peak at their own position.

The eight frames test the order of motion. Only seven contribute measured centers. The exposures share a background, and the [competing path](REVIEW.md#which-frame-drives-the-comparison) depends heavily on one bright frame.

[See the ordering test](REPLAY.md#16-march-recovery) · [Inspect the original plan](photometry/plan.md)

## Distance and direction

![Trial distance and fit RMS, with Saturn, Uranus and Neptune for scale](distance.png)

Bound solutions fit about equally well from 12 to 24 astronomical units. The preferred [direction of motion](direction/README.md) changes near 19.6 au. [Diurnal parallax](daily/README.md) weakly favors the nearer solutions, subject to errors shared within each night.

## Independent verification

Run `python verify.py` after [installing the requirements](REPLAY.md#check-the-saved-evidence).

The check reproduces the time-order comparison and checks saved residuals. For a fresh orbit fit, use [the full procedure](REPLAY.md#reproduce).

## Status and credit

On 14 December 2026 the Minor Planet Center (MPC) listed all eight original positions as isolated, with no designation ([snapshot](identity/status.json)), though another team may already have linked them. COIAS contributors measured and reported those positions from Subaru images. My contribution is the proposed linkage, the 16 March recovery and this analysis, with help from OpenAI Codex on archive searches, software, tests and drafting. I have not submitted the new positions to the MPC and claim no designation or discovery credit. Please cite [this release](CITATION.cff) and [credit the original sources](identity/README.md). [Timeline](TIMELINE.md)

The [independent fit files and artificial-source tests](REVIEW.md) include estimates of random position errors. Shared calibration errors remain open.

## Folders

[Guide to all eight analysis folders](REPLAY.md#folders) · [Timeline](TIMELINE.md)

## Reproduce

[Refit the positions or remeasure the images](REPLAY.md#reproduce).

## Credit and reuse

Please [cite Brandon Harvey](CITATION.cff) for the proposed three-tracklet linkage and fourth-night recovery. Credit the original observers, reporting teams and data providers separately.

© 2026 Brandon Harvey. I license my code under [MIT](LICENSE) and my original text, figures and tables under [CC BY 4.0](LICENSE-CC-BY-4.0.txt). When sharing that content, credit me, link to [this repository](https://github.com/sandover/pinball) and the [license](https://creativecommons.org/licenses/by/4.0/), and indicate any changes. Third-party images, catalog records and other source materials retain their own terms.
