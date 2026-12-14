# Pinball · A fourth night for a possible world among the giant planets

**Brandon Harvey · 14 December 2026 · Proposed linkage, open for independent review**

I propose that three separate reports from Subaru show the same small body orbiting the Sun. The reports cover March 18, 20 and 25, 2015. Their motion led me to **eight earlier photographs from March 16**. A faint dot crosses the field where the three-night orbit predicts it should.

[Observation timeline](TIMELINE.md) · [Positions and orbit](orbit/README.md) · [Replay the timing test](photometry/Replay.ipynb) · [Prior reports and data credits](identity/README.md)

![Eight Subaru views of the moving source above a separate March 22 comparison](photometry/march.png)

*Subaru Telescope / NAOJ, Hyper Suprime-Cam Subaru Strategic Program, Public Data Release 3 Wide. Analysis by Brandon Harvey. The gold circles mark predictions. The lower panels show a possible fifth date with only one usable exposure.*

**Follow-up.** [Four extra measurements](extension/README.md) bring the total to 19 positions on four nights. On March 25 we can follow the dot for 96 minutes. March 22 remains tentative.

[Did anyone already link these sightings?](identity/overlap/README.md) The MPC lookup returns the eight original reports alone. A 2018 study searched the same field. Its published tables leave the identity open.

## Can we tell which picture came first?

I compared the light at eight predicted positions in each of the eight images. There are **40,320 ways** to pair the pictures with those positions. The true time order gave the highest total. Seven of the eight pictures favored their own predicted position individually.

![The diagonal shows the response at each exposure’s own predicted position](photometry/order.png)

That result supports motion. It gives no probability of a discovery. We chose the field using the earlier reports, and the images share a background. In the wider search one of 136 comparison paths beat the target, missing a criterion in the [original plan](photometry/plan.md). A single frame drove that result. At the original forecast, before adjusting the path, none beat it. [Tests, controls and limitations](photometry/README.md)

## How far away?

Seven [new positions](centroids/README.md) and eight [previously reported positions](orbit/original.json) fit one orbit with a typical error of about **0.14 arcseconds**. The dot moved about 21 arcseconds on March 16 alone.

The best fit puts it about 13 times as far from the Sun as Earth, between Saturn and Uranus. Trial distances from 12.25 to 24.25 times Earth’s distance also meet our cutoff. The cutoff describes our search and carries no statistical confidence level. We cannot determine a precise diameter or a long-term orbit. [Explore the distance ambiguity](orbit/README.md)

![Trial distance and fit error, with Saturn, Uranus and Neptune for scale](distance.png)

Planet labels show approximate orbital radii for scale. [Rebuild the graph](distance.py). The orbit predicts the single March 22 point to within 0.31 arcseconds. We saw that feature before the fit and lack a second exposure showing motion that night.

## Which way does it travel?

The [follow-up analysis](direction/README.md) found two very different possibilities. A nearby orbit goes around the Sun with the planets. A more distant orbit can go the other way. [The slight shift caused by Earth’s rotation](daily/README.md) favors the nearer solution, but errors shared across an observing night can weaken that clue. A March 29 image failed to settle the question. A [separate March 20 check](contrast/README.md) found a weak hint near a bright star. The primary position count remains 15.

[Original evidence release](https://github.com/sandover/pinball/releases/tag/v1.0.0) · [Review the March 29 search](direction/march29.csv)

## Credit and status

Subaru took the photographs. Contributors to the COIAS program reported the original eight positions under H376397, H414940 and H414949. My contribution is the proposed link and my analysis of the earlier moving sequence. I used OpenAI Codex to help search, write software, run the tests and prepare this record.

**Pinball is an informal working name.** On December 14, 2026, the [Minor Planet Center lookup](identity/status.json) returned all eight original positions as isolated, with no designation. Another team could already have it. I make no claim to an official designation or discovery credit. Please cite [this release](CITATION.cff) for the analysis and [credit the original sources](identity/README.md).

## Check the evidence

From the repository root, the first command runs offline with Python alone. The orbit calculation needs the scientific packages in requirements.txt.

```sh
python photometry/replay.py
python -m pip install -r requirements.txt
python orbit/fit.py
python verify.py
```

For a fresh measurement, [request the Subaru cutouts](photometry/README.md) and [remeasure the centers](centroids/README.md). The repository contains derived data and figures. Subaru supplies the original images. To report a discrepancy or earlier identification, open a GitHub issue with the exposure IDs and the comparison.
