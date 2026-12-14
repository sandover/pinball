# Could Pinball orbit the Sun backwards?

**Both directions can explain the observations.** Earth overtakes slower objects in the outer Solar System. From Earth even a body traveling in the same direction as the planets can appear to move backwards. The distance matters because it sets how much of the motion comes from Earth's changing viewpoint.

Here are three examples from the same [four-night distance scan](directions.csv). Inclination describes the tilt of the orbit relative to Earth's orbital plane. Above 90° the object goes the other way around the Sun.

| Trial distance from Sun | Tilt | Direction | Typical error | Miss on the tentative March 22 point |
|---|---:|---|---:|---:|
| 13.25 au | 8° | With the planets | 0.138″ | 0.31″ |
| 18 au | 38° | With the planets | 0.145″ | 0.02″ |
| 22 au | 147° | Against the planets | 0.154″ | 0.12″ |

The best-fitting path at each trial distance crosses 90° between 19.5 and 19.75 au. These examples tell us what is possible. They give no odds for either direction. [Earth's rotation](../daily/README.md) favors the nearer part of the range under specific assumptions about position errors. We have no evidence that specifically requires a backwards orbit.

## Could March 29 decide?

The first and last examples predict positions about four arcseconds apart in Subaru exposure 27030. We checked all 49 trial locations in this Y-band image. We had previously looked at this exposure, so this is an exploratory comparison.

- The largest response occurs on the 15.25 au trial. Its score drops from 4.15 to 2.93 after subtracting the stationary sky. [All trials](march29.csv) · [Same sky position at other times](stationary.csv)
- We repeated the entire search at nearby offsets. Of the offsets with usable data at all trial positions, 11 of 167 matched or exceeded the original peak. After subtraction, 2 of 45 matched or exceeded it. These comparisons share pixels.
- An independent [Legacy Surveys DR10 check](legacy.csv) gives scores of 2.16, 0.86 and 0.86 at that location in g, r and z. This cannot distinguish noise from a faint stationary contributor. The filters differ from Subaru's Y band.

**We count no March 29 sighting.** Only one exposure supplies clean measurements across these trials. Other visits have gaps and electronic crosstalk flags. The March 29 data give us no reliable way to choose between the orbits.

## Reproduce

Run from the repository root with the [original warp bundle](../photometry/README.md). The first command needs no downloads. The last uses [this Legacy Surveys cutout](https://www.legacysurvey.org/viewer/fits-cutout?ra=180.11736977&dec=0.09090419&pixscale=0.262&size=240&layer=ls-dr10&bands=grz). Credit the [DESI Legacy Imaging Surveys](https://www.legacysurvey.org/acknowledgment/).

```sh
python direction/test.py
python direction/march29.py /path/to/archive.tar
python direction/legacy.py /path/to/legacy.fits
```

The orbit code compares the angular momentum vector with the J2000 ecliptic north pole. Trial coordinates use Subaru's viewpoint at the listed test times, solar gravity and light travel time. The later columns illustrate how the paths diverge. They do not predict a unique position or represent observations.

The image test rejects flagged pixels except source detections. It filters for a moving dot at the reported seeing and subtracts a wider local background. Scores use the median and 1.4826 times the median absolute deviation at displaced positions. The reference uses the median of the other visits wherever two or more contribute. Differences in image blur and sky coverage can create residuals. The approximate limiting magnitudes assume a source centered on a pixel. The external image check compares light after smoothing at 1.7 and 6 pixel widths against 280 displaced locations.
