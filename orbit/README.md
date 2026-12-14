# What nine days of motion tell us

**One path fits all 15 positions across four nights. Many different distances still work.** Our best trial puts the body 13.33 astronomical units (au) from the Sun on March 16, 2015. One au is the average Earth–Sun distance. A trial at 22 au misses the measurements by just 0.016 arcseconds more on average.

![Typical angular error across the range of solar distances that fit the observations](distance.png)

A dot crossing the sky gives us a direction. We need its distance and how rapidly that distance changes to work out its orbit. On a short stretch of sky, a change in the trial distance can compensate for a change in speed. The sharp rise at each end here also depends on our assumption that the Sun holds the object in orbit.

## Check the measurements

The [position table](positions.csv) gives times in UTC and equatorial coordinates in degrees. We retain extra digits to support numerical replay. They do not measure accuracy.

- **March 18, 20 and 25.** [Eight original reports](original.json) come from the Minor Planet Center’s [WAMO service](https://data.minorplanetcenter.net/api/wamo) for H376397, H414940 and H414949 at station T09. The December 12, 2026 check returned status I (isolated) and no designation. We preserve the original 80-column observations and submission identifiers. Catalog status can change. We use the recorded fractional UTC day, without shifting the reports to camera times.
- **March 16.** [Eight center fits](single.csv) come from [Subaru images](../centroids/README.md). Seven yield separate positions. The fit for visit 23188 reached the edge of its search box, so we exclude it. This leaves 15 positions in the primary fit. Shared sky templates and calibration can correlate errors within a night.
- **March 22.** We exclude [visit 25046](march22.csv) from every orbit fit. The point lies 0.31 arcseconds from the four-night prediction. The team had already seen the feature before this fit, and used a related forecast to center the image search. This is a consistency check. A single image cannot show motion.

## Withhold a night

Each row below uses only the other three nights to predict every position on the omitted night. The [table](positions.csv) records each discrepancy. March 16 positions came from a search near an earlier forecast, so the test checks the linkage within that search area. It cannot establish a false-match probability.

| Night omitted | Largest miss in arcseconds |
|---|---:|
| March 16 | 0.42 |
| March 18 | 0.27 |
| March 20 | 0.29 |
| March 25 | 1.25 |

The March 25 test makes the longest extrapolation. It projects five days beyond the last training night from a span of only four days.

## Reproduce offline

From the repository root, with the packages in requirements.txt, run

```sh
python orbit/fit.py
python orbit/plot.py
```

The [fit](fit.py) calculates Subaru's position from MPC station T09, the rotating Earth and Astropy’s built-in solar ephemeris. It uses TDB for orbital dynamics, models the Sun’s gravity alone and iterates light travel time three times. It minimizes equal-weight angular discrepancies over seven starting distances. The optimizer uses a cubic expansion for speed. We recompute the final errors by integrating the equations of motion. The [solution](summary.json) gives the Sun-relative equatorial state at the first reception time in modified Julian days (TDB). The first three numbers give position in au and the final three give velocity in au per day.

The root-mean-square angular error across 15 positions is 0.138 arcseconds. The largest miss is 0.277. The [distance scan](profile.csv) refits the two starting angles and three velocity components every 0.25 au from 10 to 27 au. We require speeds below local solar escape speed. All 69 grid trials converged. Trials from 12.25 through 24.25 au meet our working cutoff of 0.25 arcseconds RMS. This cutoff serves as a search tolerance and carries no statistical confidence level. A new observing season could distinguish these paths.

The calculations test consistency over nine days. Avoid using this state as a long-term prediction or as observatory-ready astrometry.
