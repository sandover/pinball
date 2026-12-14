# Prograde and retrograde solutions

Both prograde and retrograde orbits fit the observations. Near opposition, Earth's motion dominates the apparent retrograde rate of an outer-Solar-System body, so the assumed distance sets how much intrinsic motion remains and in which direction.

Three examples from the same [four-night distance scan](directions.csv):

| Heliocentric distance | Inclination | Direction | RMS | Residual at tentative 22 March position |
|---|---:|---|---:|---:|
| 13.25 au | 8° | Prograde | 0.138″ | 0.31″ |
| 18 au | 38° | Prograde | 0.145″ | 0.02″ |
| 22 au | 147° | Retrograde | 0.154″ | 0.12″ |

The inclination of the best fit at each trial distance crosses 90° between 19.5 and 19.75 au. These examples show what the data allow and give no odds for either direction. [Diurnal parallax](../daily/README.md) favors the nearer, prograde part of the range under specific assumptions about position errors. Nothing in the data requires a retrograde orbit.

## 29 March search

The 13.25 au and 22 au examples predict positions about 4″ apart in Subaru exposure 27030. I checked all 49 trial positions in this Y-band image. I had looked at this exposure before, so this comparison is exploratory.

- The largest response falls on the 15.25 au trial. Its score drops from 4.15 to 2.93 after subtracting the stationary sky. [All trials](march29.csv) · [Same sky position at other times](stationary.csv)
- Repeating the whole search at nearby offsets, 11 of 167 offsets with usable data at all trial positions match or exceed the original peak, and 2 of 45 do so after subtraction. These comparisons share pixels.
- An independent [Legacy Surveys DR10 check](legacy.csv) gives scores of 2.16, 0.86 and 0.86 at that position in g, r and z. That cannot distinguish noise from a faint stationary source, and the filters differ from Subaru's Y band.

**I count no 29 March detection.** Only one exposure supplies clean measurements across the trials, and the other visits have chip gaps and crosstalk flags. The 29 March data cannot choose between the orbits.

## Reproduce

Run from the repository root with the [Subaru cutout archive](../photometry/README.md#replay-from-the-images). The first command needs no downloads. The last uses [this Legacy Surveys cutout](https://www.legacysurvey.org/viewer/fits-cutout?ra=180.11736977&dec=0.09090419&pixscale=0.262&size=240&layer=ls-dr10&bands=grz). Credit the [DESI Legacy Imaging Surveys](https://www.legacysurvey.org/acknowledgment/).

```sh
python direction/test.py
python direction/march29.py /path/to/archive.tar
python direction/legacy.py /path/to/legacy.fits
```

The orbit code compares the orbital angular momentum vector with the J2000 ecliptic pole. Trial coordinates use Subaru's topocentric position at the listed times, solar gravity and light time. The later columns illustrate how the paths diverge; they are not unique predictions or observations.

The image test rejects flagged pixels except source detections, applies a trailed point-source filter at the reported seeing and subtracts a wider local background. Scores use the median and 1.4826 times the median absolute deviation at displaced positions. The reference uses the median of the other visits wherever two or more contribute. Differences in seeing and sky coverage can create residuals. The approximate limiting magnitudes assume a source centered on a pixel. The Legacy Surveys check compares light after smoothing at 1.7- and 6-pixel widths against 280 displaced positions.
