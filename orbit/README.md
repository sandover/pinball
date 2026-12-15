# Primary orbit fit

A single heliocentric orbit fits all 15 primary positions on four nights with 0.138″ RMS, but the nine-day arc leaves distance poorly constrained. The best trial lies 13.33 au from the Sun on 16 March 2015. A trial at 22 au has an RMS only 0.016″ larger. From 12.25 to 23 au the RMS stays between 0.139″ and 0.156″. It rises sharply at both ends, where the bound-orbit requirement takes effect.

![RMS residual across trial heliocentric distances](distance.png)

This figure, from `plot.py`, marks the interval of low-residual trials. The root-level `distance.png`, from `distance.py`, shows the same scan with planetary orbital radii for scale.

## Inputs

The [position table](positions.csv) gives UTC times and equatorial coordinates in degrees. The extra digits support numerical replay and do not indicate accuracy.

- **18, 20 and 25 March.** [Eight MPC positions](original.json) for H376397, H414940 and H414949 at station T09, from the MPC [WAMO service](https://data.minorplanetcenter.net/api/wamo). On 12 December 2026 all eight had status `I` (isolated) and no designation. I keep the original 80-column records and submission identifiers, and I use the reported fractional UTC day without shifting it to exposure midpoints.
- **16 March.** [Eight centroid fits](single.csv) from [Subaru images](../centroids/README.md). The fit for visit 23188 reached the edge of its search box, so I exclude it, which leaves seven positions. Shared sky templates and calibration can correlate errors within the night.
- **22 March.** I exclude [visit 25046](march22.csv) from every fit. The source lies 0.31″ from the four-night prediction. I had seen the feature before this fit and used a related forecast to center the image search, so this is a consistency check on a single exposure, which cannot show motion.

## Withheld-night tests

Each row fits the other three nights and predicts every position on the omitted night. The [table](positions.csv) records each residual. The 16 March positions came from a search near an earlier forecast, so this test checks consistency within that search area and gives no false-match probability.

| Night omitted | Largest residual (″) |
|---|---:|
| 16 March | 0.42 |
| 18 March | 0.27 |
| 20 March | 0.29 |
| 25 March | 1.25 |

Omitting 25 March requires the longest extrapolation: five days beyond a four-day arc.

## Method

The [fit](fit.py) computes Subaru's position from MPC station T09, Earth rotation and the Astropy built-in solar-system ephemeris. It uses TDB for the dynamics, solar gravity only, and three light-time iterations. It minimizes equal-weight angular residuals from seven starting distances. The optimizer uses a cubic expansion for speed, and the final residuals come from numerical integration. The [solution](summary.json) gives the heliocentric equatorial state, position in au and velocity in au per day, at the first observation time in MJD (TDB).

The RMS across the 15 positions is 0.138″, and the largest residual is 0.277″. The [distance scan](profile.csv) refits the two angles and three velocity components every 0.25 au from 10 to 27 au, requiring speeds below local solar escape speed. All 69 trials converged. Trials from 12.25 to 24.25 au meet a working tolerance of 0.25″ RMS. This tolerance defines the search and carries no statistical confidence level. Observations in another season could separate these solutions.

The state describes consistency over nine days. It is not suitable for long-term prediction or as observatory-ready astrometry.

## Reproduce

The first command checks the fit in temporary storage. The second also saves the tables to a new directory. The published inputs stay unchanged. Run from the root with the packages in requirements.txt.

```sh
python orbit/fit.py
python orbit/fit.py --output my-fit
```
