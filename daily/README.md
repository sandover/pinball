# Pinball · What can Earth's spin tell us?

**The daily shift favors a distance near 13 au from the Sun. Keep the full 12–24 au search range.** This check uses the same 15 measurements as the four-night orbit, so it supplies no new observations. A smaller shift at the far end of the range remains plausible. We excluded the March 22 point throughout.

Subaru rides east as Earth turns. Against distant stars this makes a nearby body appear to slide west a little faster. The effect repeats each night. The closer the object, the bigger the shift. On March 16, Subaru measured a westward speed of 7.68 arcseconds per hour. Earth’s rotation would account for 0.165 of that at 12 au from Earth, or 0.086 at 23 au. [Rates by night](rates.csv)

![Daily motion and sensitivity to leaving out one night](rotation.png)

The left panel shows eastward offsets. The fit uses both east and north. The right panel shows one formal standard error on either side. The dotted green and dashed gray lines represent synthetic orbits at 13.33 and 24.25 au from the Sun. The horizontal axis on the right uses distance from Earth, in inverse au. Greater values mean a closer object.

## Two checks

1. **Speed alone.** At each possible range, subtract the daily shift and estimate the smooth angular velocity at the middle of the arc. Multiply by range, then add Earth's orbital velocity projected across the line of sight. If this component alone exceeds local escape speed, no choice of radial motion can bind the body to the Sun. This approximate [speed test](bound.json) admits 12.1–24.6 au from the Sun. We neglect the small perspective and light-time corrections to velocity in this diagnostic.
2. **Daily shift.** Fit a smooth cubic in time to each sky coordinate and subtract that same kind of smooth curve from Subaru's projected position. Fit one shared scale to the remaining offsets. That scale estimates inverse distance from Earth's center. We find 0.0844 ± 0.0189 per au, or roughly 11.85 au from Earth. In March 2015 Earth lay almost between the Sun and the candidate, so add about 1 au for solar distance. [Sensitivity to polynomial order and omitted nights](sensitivity.csv)

## How much weight to give it

- Four [synthetic orbits](controls.csv) at the actual times give the correct inverse distances to within 0.00004 per au with the cubic fit. Replacing Subaru with Earth's center leaves less than 0.00003 per au. A quadratic fails these controls because it does not capture enough curvature over nine days.
- Omit any one night and the cubic result stays between 0.0813 and 0.0863 per au. Swapping in the [paired measurements](endpoints.json) on March 16, 18 and 25 gives 0.0805 per au. Letting every night have an arbitrary position offset leaves almost no information. [Alternate reductions](reductions.csv)
- A 24.25 au orbit differs from the observed slope by about 2.2 formal errors when we estimate common per-coordinate scatter from the fit. If each position has 0.15 arcseconds of independent error plus 0.10 shared by its night, that difference falls to 1.6. [Illustrative noise models](calibration.csv) cannot replace an independent calibration. Image selection near the old forecast and shared sky templates can correlate errors.

## Reproduce

Run `python reflex.py` in this directory. The script reads its orbit/positions.csv and imports orbit/fit.py for simulated tracks. Use NumPy, SciPy, Astropy and Matplotlib. It performs no archive calls. The geometric fit uses a first-order constant inverse range, a fixed tangent plane and MPC station T09. The synthetic checks include light travel time and two-body gravity.
